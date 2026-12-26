"""Console interface for Smart Parking Management System."""
from logic import ParkingLot


def main():
    lot = ParkingLot()
    while True:
        print("\n===== SMART PARKING MANAGEMENT =====")
        print("1. Park vehicle")
        print("2. Exit vehicle")
        print("3. Calculate fee (during exit)")
        print("4. Show free slots")
        print("5. Show all slots")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                number = input("Vehicle number: ")
                kind = input("Vehicle type (Car/Bike): ").strip().title()
                slot = lot.park_vehicle(number, kind)
                print(f"Vehicle parked successfully in slot {slot}.")
            elif choice in ("2", "3"):
                number = input("Vehicle number to exit: ")
                result = lot.exit_vehicle(number)
                print(f"Vehicle: {result['vehicle_number']}")
                print(f"Slot released: {result['slot_number']}")
                print(f"Parking fee: Rs. {result['fee']:.2f}")
            elif choice == "4":
                free = lot.free_slots()
                print("Free slots:", [s.slot_number for s in free] or "None")
            elif choice == "5":
                for slot in lot.all_slots():
                    kind = getattr(slot, "vehicle_type", "Car")
                    status = slot.vehicle_number or "Free"
                    print(f"Slot {slot.slot_number} ({kind}): {status}")
            elif choice == "0":
                print("Thank you for using Smart Parking.")
                break
            else:
                print("Invalid choice. Enter a number from the menu.")
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
