"""Five basic automated test cases for the parking system."""
import tempfile
import unittest
from pathlib import Path
from logic import ParkingLot, ParkingSlot, BikeSlot


class ParkingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "test_data.json"
        self.lot = ParkingLot(car_slots=1, bike_slots=1, data_file=self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_1_park_car(self):
        slot = self.lot.park_vehicle("RJ14AB1234", "Car")
        self.assertEqual(slot, 1)

    def test_2_park_bike_uses_bike_slot(self):
        slot = self.lot.park_vehicle("RJ14XY5678", "Bike")
        self.assertEqual(slot, 2)

    def test_3_full_car_parking_rejects_second_car(self):
        self.lot.park_vehicle("RJ14AB1234", "Car")
        with self.assertRaises(ValueError):
            self.lot.park_vehicle("RJ14CD9999", "Car")

    def test_4_exit_vehicle_frees_slot(self):
        self.lot.park_vehicle("RJ14AB1234", "Car")
        result = self.lot.exit_vehicle("RJ14AB1234")
        self.assertEqual(result["vehicle_number"], "RJ14AB1234")
        self.assertEqual(len(self.lot.free_slots("Car")), 1)

    def test_5_inheritance(self):
        self.assertTrue(issubclass(BikeSlot, ParkingSlot))


if __name__ == "__main__":
    unittest.main()
