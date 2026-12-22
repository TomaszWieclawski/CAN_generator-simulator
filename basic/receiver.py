import can
import cantools

CHANNEL = "239.74.163.2"

db = cantools.database.load_file("auto.dbc")

# filtrowanie
FILTRY = [
    {"can_id": 100, "can_mask": 0x7FF, "extended": False},
    {"can_id": 256, "can_mask": 0x7FF, "extended": False},
]

with can.Bus(interface="udp_multicast", channel=CHANNEL, can_filters=FILTRY) as bus:
    print("Odbiornik z filtracją nasłuchuje (Ctrl+C aby zatrzymać)...")
    try:
        while True:
            msg = bus.recv(timeout=5.0)
            if msg is not None:
                sygnaly = db.decode_message(msg.arbitration_id, msg.data)
                print(
                    f"t={msg.timestamp:.2f} | "
                    f"ID=0x{msg.arbitration_id:03X} | "
                    f"SUROWE={msg.data.hex(' ').upper()} | "
                    f"ZDEKODOWANE={sygnaly}"
                )
            else:
                print("No Data")
    except KeyboardInterrupt:
        print("\nZatrzymano odbiornik.")