"""Simple desktop GUI using Tkinter and the shared project logic."""
import tkinter as tk
from tkinter import messagebox
from logic import ParkingLot


class ParkingApp:
    def __init__(self, root):
        self.lot = ParkingLot()
        self.root = root
        root.title("Smart Parking Management")
        root.geometry("560x500")

        tk.Label(root, text="SMART PARKING MANAGEMENT",
                 font=("Arial", 17, "bold")).pack(pady=12)

        form = tk.Frame(root)
        form.pack(pady=8)
        tk.Label(form, text="Vehicle number:").grid(row=0, column=0, padx=5, pady=5)
        self.number = tk.Entry(form, width=22)
        self.number.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Vehicle type:").grid(row=1, column=0, padx=5, pady=5)
        self.kind = tk.StringVar(value="Car")
        tk.OptionMenu(form, self.kind, "Car", "Bike").grid(row=1, column=1, sticky="ew")

        tk.Button(root, text="Park vehicle", command=self.park).pack(pady=5)
        tk.Button(root, text="Exit vehicle / Calculate fee",
                  command=self.exit_vehicle).pack(pady=5)
        tk.Button(root, text="Show free slots", command=self.show_free).pack(pady=5)
        tk.Button(root, text="Refresh all slots", command=self.refresh).pack(pady=5)

        self.output = tk.Text(root, height=13, width=62)
        self.output.pack(padx=12, pady=12)
        self.refresh()

    def show_message(self, message):
        self.output.insert("end", message + "\n")
        self.output.see("end")

    def park(self):
        try:
            slot = self.lot.park_vehicle(self.number.get(), self.kind.get())
            self.show_message(f"Parked in slot {slot}.")
            self.number.delete(0, "end")
            self.refresh()
        except ValueError as error:
            messagebox.showerror("Parking error", str(error))

    def exit_vehicle(self):
        try:
            result = self.lot.exit_vehicle(self.number.get())
            self.show_message(
                f"{result['vehicle_number']} exited. Fee: Rs. {result['fee']:.2f}"
            )
            self.number.delete(0, "end")
            self.refresh()
        except ValueError as error:
            messagebox.showerror("Exit error", str(error))

    def show_free(self):
        free = self.lot.free_slots()
        self.show_message("Free slots: " + (", ".join(str(s.slot_number) for s in free) or "None"))

    def refresh(self):
        self.output.delete("1.0", "end")
        for slot in self.lot.all_slots():
            kind = getattr(slot, "vehicle_type", "Car")
            status = slot.vehicle_number or "Free"
            self.output.insert("end", f"Slot {slot.slot_number} | {kind} | {status}\n")


if __name__ == "__main__":
    window = tk.Tk()
    ParkingApp(window)
    window.mainloop()
