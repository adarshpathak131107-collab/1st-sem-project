
import streamlit as st
from logic import ParkingLot

st.set_page_config(page_title="Smart Parking", page_icon="🅿️")
st.title("🅿️ Smart Parking Management System")
st.caption("Manage car and bike parking slots.")

# Cached resource keeps one shared parking-lot object during the app session.
@st.cache_resource
def get_lot():
    return ParkingLot()

lot = get_lot()
action = st.sidebar.selectbox(
    "Choose an action",
    ["Dashboard", "Park vehicle", "Exit vehicle", "View slots"]
)

if action == "Dashboard":

    slots = lot.all_slots()
    occupied = sum(slot.is_occupied for slot in slots)
    free = len(slots) - occupied
    col1, col2, col3 = st.columns(3)
    col1.metric("Total slots", len(slots))
    col2.metric("Occupied", occupied)
    col3.metric("Free", free)
    st.subheader("Current parking status")
    st.dataframe([
        {
            "Slot": slot.slot_number,
            "Type": getattr(slot, "vehicle_type", "Car"),
            "Vehicle": slot.vehicle_number or "Free",
            "Status": "Occupied" if slot.is_occupied else "Free",
        }
        for slot in slots
    ], use_container_width=True)

elif action == "Park vehicle":
    with st.form("park_form"):
        number = st.text_input("Vehicle number")
        kind = st.selectbox("Vehicle type", ["Car", "Bike"])
        submitted = st.form_submit_button("Park vehicle")
    if submitted:
        try:
            slot_number = lot.park_vehicle(number, kind)
            st.success(f"Vehicle parked in slot {slot_number}.")
        except ValueError as error:
            st.error(str(error))

elif action == "Exit vehicle":
    with st.form("exit_form"):
        number = st.text_input("Vehicle number")
        submitted = st.form_submit_button("Exit and calculate fee")
    if submitted:
        try:
            result = lot.exit_vehicle(number)
            st.success(f"Vehicle exited. Parking fee: Rs. {result['fee']:.2f}")
            st.write(f"Released slot: {result['slot_number']}")
        except ValueError as error:
            st.error(str(error))

elif action == "View slots":
    st.dataframe([
        {
            "Slot": slot.slot_number,
            "Type": getattr(slot, "vehicle_type", "Car"),
            "Vehicle": slot.vehicle_number or "Free",
            "Status": "Occupied" if slot.is_occupied else "Free",
        }
        for slot in lot.all_slots()
    ], use_container_width=True)
