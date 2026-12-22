import random
import time
import can
import cantools

CHANNEL = "239.74.163.2"

# czytanie z .dbc przez cantools
db = cantools.database.load_file("auto.dbc")
ramka_silnik = db.get_message_by_name("Silnik")
ramka_hamulce = db.get_message_by_name("Hamulce")

predkosc = 0
gear = 2
hamowanie = False

with can.Bus(interface="udp_multicast", channel=CHANNEL) as bus:
    print("Symulator auta uruchomiony (Ctrl+C = stop)...")
    try:
        while True:
            # symulacja danych z CANA
            if not hamowanie:
                predkosc = predkosc + 5
                gaz = 70
                hamulec = 0
                cisnienie = 0
                if predkosc >= 140:
                    hamowanie = True
            else:
                predkosc = predkosc - 20
                if predkosc < 0:
                    predkosc = 0
                gaz = 0
                hamulec = 1
                cisnienie = 120
                if predkosc == 0:
                    hamowanie = False

            obroty = int((800 + predkosc * 10) * gear)
            if (obroty > 4000):
                gear = gear - 0.4
            elif (obroty < 2000):
                gear = gear + 0.4

            # ramki
            dane_silnik = ramka_silnik.encode({
                "Obroty": obroty,
                "Predkosc": predkosc,
                "Gaz": gaz,
            })
            dane_hamulce = ramka_hamulce.encode({
                "Hamulec_wcisniety": hamulec,
                "Cisnienie_hamulca": cisnienie,
            })

            # wysyłanie
            bus.send(can.Message(arbitration_id=ramka_silnik.frame_id, data=dane_silnik, is_extended_id=False))
            bus.send(can.Message(arbitration_id=ramka_hamulce.frame_id, data=dane_hamulce, is_extended_id=False))

            # losowy szum
            szum_id = random.choice([0x300, 0x455])
            szum_dane = [random.randint(0, 255) for _ in range(8)]
            bus.send(can.Message(arbitration_id=szum_id, data=szum_dane, is_extended_id=False))

            print(f"Wysłano: {predkosc} km/h, {obroty} rpm, hamulec={hamulec} (+ szum 0x{szum_id:03X})")
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nZatrzymano symulator.")