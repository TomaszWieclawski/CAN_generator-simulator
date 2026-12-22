from collections import deque
import struct
import can

CHANNEL = "239.74.163.2"
PLIK_BINARNY = "fram_emulation.bin"
FORMAT_REKORDU = "<IHB8sB"  # 4 + 2 + 1 + 8 + 1 = 16 bajtów 
ROZMIAR_BUFORA = 300

FILTRY = [
    {"can_id": 100, "can_mask": 0x7FF, "extended": False},
    {"can_id": 256, "can_mask": 0x7FF, "extended": False},
]

# Limity zapisu dla poszczególnych węzłów
LIMIT_MS = {
    100: 0,
    256: 50,
}

bufor_fram = deque(maxlen=ROZMIAR_BUFORA)
ostatni_zapis_ms = {}
czas_startu = None

with can.Bus(interface="udp_multicast", channel=CHANNEL, can_filters=FILTRY) as bus:
    print("EDR działa (Ctrl+C = zrzut do FRAMU)...")
    try:
        while True:
            msg = bus.recv(timeout=1.0)
            if msg is None:
                continue

            if czas_startu is None:
                czas_startu = msg.timestamp

            timestamp_ms = max(0, int((msg.timestamp - czas_startu) * 1000))
            can_id = msg.arbitration_id

            min_odstep = LIMIT_MS.get(can_id, 0)
            if can_id in ostatni_zapis_ms and (timestamp_ms - ostatni_zapis_ms[can_id]) < min_odstep:
                continue

            ostatni_zapis_ms[can_id] = timestamp_ms

            rekord_bin = struct.pack(
                FORMAT_REKORDU,
                timestamp_ms,
                can_id,
                msg.dlc,
                bytes(msg.data),
                0 # flagi (to do)
            )

            bufor_fram.append(rekord_bin)
            print(
                f"Zapisano ({len(bufor_fram)}/{ROZMIAR_BUFORA}): "
                f"t={timestamp_ms:5d}ms  ID=0x{can_id:03X}  ({len(rekord_bin)} B)"
            )
    except KeyboardInterrupt:
        print(f"\nWyzwalacz! Zrzucam {len(bufor_fram)} ramek do {PLIK_BINARNY}...")

# write binary
with open(PLIK_BINARNY, "wb") as plik:
    for rekord in bufor_fram:
        plik.write(rekord)

print(f"Gotowe. Zapisano dokładnie {len(bufor_fram) * 16} bajtów.")