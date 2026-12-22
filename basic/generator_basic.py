import random
import time
import can

CHANNEL = "239.74.163.2"

with can.Bus(interface="udp_multicast", channel=CHANNEL) as bus:
    print("Generator CAN uruchomiony (Ctrl+C aby zatrzymać)...")
    try:
        while True:
            msg = can.Message(
                arbitration_id=random.choice([0x100, 0x101, 0x200]),
                data=[random.randint(0, 255) for _ in range(8)],
                is_extended_id=False,
            )
            bus.send(msg)
            print(f"Wysłano:  ID=0x{msg.arbitration_id:03X}  DATA={msg.data.hex(' ').upper()}")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nZatrzymano generator.")