import can

CHANNEL = "239.74.163.2"

with can.Bus(interface="udp_multicast", channel=CHANNEL) as bus:
    print("Odbiornik CAN nasłuchuje (Ctrl+C aby zatrzymać)...")
    try:
        while True:
            msg = bus.recv(timeout=5.0)
            if msg is not None:
                print(
                    f"Odebrano: t={msg.timestamp:.3f}  "
                    f"ID=0x{msg.arbitration_id:03X}  "
                    f"DATA={msg.data.hex(' ').upper()}"
                )
            else:
                print("No Data")
    except KeyboardInterrupt:
        print("\nZatrzymano odbiornik.")