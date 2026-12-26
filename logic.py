"""Core logic for the Smart Parking Management System."""
import json
import math
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("parking_data.json")
RATE_PER_HOUR = 20.0


class ParkingSlot:
    """A general parking slot."""

    def __init__(self, slot_number, vehicle_number=None, parked_at=None):
        self.slot_number = int(slot_number)
        self.vehicle_number = vehicle_number
        self.parked_at = parked_at
        self.is_occupied = vehicle_number is not None

    def park(self, vehicle_number):
        if self.is_occupied:
            raise ValueError("This slot is already occupied.")
        if not vehicle_number or not vehicle_number.strip():
            raise ValueError("Vehicle number cannot be empty.")
        self.vehicle_number = vehicle_number.strip().upper()
        self.parked_at = datetime.now().isoformat(timespec="seconds")
        self.is_occupied = True

    def release(self):
        if not self.is_occupied:
            raise ValueError("This slot is already free.")
        vehicle_number = self.vehicle_number
        parked_at = self.parked_at
        self.vehicle_number = None
        self.parked_at = None
        self.is_occupied = False
        return vehicle_number, parked_at

    def to_dict(self):
        return {
            "slot_number": self.slot_number,
            "vehicle_number": self.vehicle_number,
            "parked_at": self.parked_at,
            "is_occupied": self.is_occupied,
            "vehicle_type": getattr(self, "vehicle_type", "Car"),
        }


class BikeSlot(ParkingSlot):
    """A bike-specific slot; demonstrates inheritance."""

    def __init__(self, slot_number, vehicle_number=None, parked_at=None):
        super().__init__(slot_number, vehicle_number, parked_at)
        self.vehicle_type = "Bike"


class ParkingLot:
    """Controls parking, vehicle exit, fees and JSON persistence."""

    def __init__(self, car_slots=5, bike_slots=5, data_file=DATA_FILE):
        self.data_file = Path(data_file)
        self.slots = []
        self._create_default_slots(car_slots, bike_slots)
        self.load_data()

    def _create_default_slots(self, car_slots, bike_slots):
        self.slots = [ParkingSlot(i) for i in range(1, car_slots + 1)]
        start = car_slots + 1
        self.slots.extend(BikeSlot(i) for i in range(start, start + bike_slots))

    def find_slot(self, vehicle_type):
        wanted = vehicle_type.strip().lower()
        if wanted not in ("car", "bike"):
            raise ValueError("Vehicle type must be Car or Bike.")
        for slot in self.slots:
            slot_type = getattr(slot, "vehicle_type", "Car").lower()
            if slot_type == wanted and not slot.is_occupied:
                return slot
        return None

    def park_vehicle(self, vehicle_number, vehicle_type):
        vehicle_number = vehicle_number.strip().upper()
        if not vehicle_number:
            raise ValueError("Vehicle number cannot be empty.")
        if any(s.vehicle_number == vehicle_number for s in self.slots):
            raise ValueError("This vehicle is already parked.")
        slot = self.find_slot(vehicle_type)
        if slot is None:
            raise ValueError(f"No free {vehicle_type} slot is available.")
        slot.park(vehicle_number)
        self.save_data()
        return slot.slot_number

    def calculate_fee(self, parked_at, exit_time=None):
        start = datetime.fromisoformat(parked_at)
        end = exit_time or datetime.now()
        seconds = max(0, (end - start).total_seconds())
        hours = max(1, math.ceil(seconds / 3600))
        return hours * RATE_PER_HOUR

    def exit_vehicle(self, vehicle_number):
        vehicle_number = vehicle_number.strip().upper()
        for slot in self.slots:
            if slot.vehicle_number == vehicle_number:
                number, parked_at = slot.release()
                fee = self.calculate_fee(parked_at)
                self.save_data()
                return {"vehicle_number": number, "slot_number": slot.slot_number, "fee": fee}
        raise ValueError("Vehicle was not found in the parking lot.")

    def free_slots(self, vehicle_type=None):
        result = []
        for slot in self.slots:
            kind = getattr(slot, "vehicle_type", "Car")
            if not slot.is_occupied and (vehicle_type is None or kind.lower() == vehicle_type.lower()):
                result.append(slot)
        return result

    def all_slots(self):
        return self.slots

    def save_data(self):
        data = [slot.to_dict() for slot in self.slots]
        self.data_file.write_text(json.dumps(data, indent=4), encoding="utf-8")

    def load_data(self):
        if not self.data_file.exists():
            self.save_data()
            return
        try:
            data = json.loads(self.data_file.read_text(encoding="utf-8"))
            by_number = {int(item["slot_number"]): item for item in data}
            for slot in self.slots:
                item = by_number.get(slot.slot_number)
                if item:
                    slot.vehicle_number = item.get("vehicle_number")
                    slot.parked_at = item.get("parked_at")
                    slot.is_occupied = bool(slot.vehicle_number)
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError):
            # Keep a clean in-memory parking lot if the data file is damaged.
            self.save_data()
