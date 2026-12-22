import csv
import struct
import cantools
import matplotlib.pyplot as plt

PLIK_BINARNY = "fram_emulation.bin"
PLIK_RAPORTU_CSV = "raport_edr.csv"
FORMAT_REKORDU = "<IHB8sB"
ROZMIAR_REKORDU = struct.calcsize(FORMAT_REKORDU)

db = cantools.database.load_file("auto.dbc")

czas_silnik, predkosc, obroty = [], [], []
czas_hamulce, cisnienie_hamulca = [], []
wiersze_raportu = []

# read binary
with open(PLIK_BINARNY, "rb") as plik:
    while True:
        surowy_rekord = plik.read(ROZMIAR_REKORDU)
        if len(surowy_rekord) < ROZMIAR_REKORDU:
            break

        timestamp_ms, can_id, dlc, data, flags = struct.unpack(FORMAT_REKORDU, surowy_rekord)
        czas_s = timestamp_ms / 1000.0

        sygnaly = db.decode_message(can_id, data[:dlc])
        print(f"t={czas_s:6.3f}s | ID=0x{can_id:03X} | DLC={dlc} | {sygnaly}")

        # dane do raportu CSV
        wiersze_raportu.append({
            "czas_s": f"{czas_s:.3f}",
            "can_id": f"0x{can_id:03X}",
            "Predkosc_kmh": sygnaly.get("Predkosc", ""),
            "Obroty_rpm": sygnaly.get("Obroty", ""),
            "Gaz_proc": sygnaly.get("Gaz", ""),
            "Hamulec": sygnaly.get("Hamulec_wcisniety", ""),
            "Cisnienie_bar": sygnaly.get("Cisnienie_hamulca", ""),
        })

        # dane do wykresów
        if "Predkosc" in sygnaly:
            czas_silnik.append(czas_s)
            predkosc.append(sygnaly["Predkosc"])
            obroty.append(sygnaly["Obroty"])
        elif "Cisnienie_hamulca" in sygnaly:
            czas_hamulce.append(czas_s)
            cisnienie_hamulca.append(sygnaly["Cisnienie_hamulca"])

# CSV
kolumny = ["czas_s", "can_id", "Predkosc_kmh", "Obroty_rpm", "Gaz_proc", "Hamulec", "Cisnienie_bar"]
with open(PLIK_RAPORTU_CSV, "w", newline="") as plik_csv:
    writer = csv.DictWriter(plik_csv, fieldnames=kolumny)
    writer.writeheader()
    writer.writerows(wiersze_raportu)

print(f"\nZapisano raport: {PLIK_RAPORTU_CSV}")

# matplotlib
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True, figsize=(9, 7))
fig.suptitle("Analiza EDR")

ax1.plot(czas_silnik, predkosc, marker="o", color="tab:blue")
ax1.set_ylabel("Prędkość [km/h]")
ax1.grid(True)

ax2.plot(czas_silnik, obroty, marker="o", color="tab:orange")
ax2.set_ylabel("Obroty [rpm]")
ax2.grid(True)

ax3.step(czas_hamulce, cisnienie_hamulca, where="post", marker="o", color="tab:red")
ax3.set_ylabel("Hamulec [bar]")
ax3.set_xlabel("Czas [s]")
ax3.grid(True)

plt.tight_layout()
plt.show()