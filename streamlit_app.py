import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Karate Check-In", page_icon="🥋")

st.title("🥋 Tournament Check-In")
st.markdown("Please select your ring and name to check in.")

# 1. Connect to Google Sheets
# We will set the URL in the Streamlit Dashboard later
conn = st.connection("gsheets", type=GSheetsConnection)

# 2. Read 'Master' sheet for the dropdowns
try:
    master_df = conn.read(worksheet="master")
    
    # 3. Step 1: Select Ring
    rings = sorted(master_df["Ring"].unique())
    selected_ring = st.selectbox("1. Which Ring are you at?", ["-- Select Ring --"] + list(rings))

    if selected_ring != "-- Select Ring --":
        # 4. Step 2: Select Name (Filtered by Ring)
        names_in_ring = master_df[master_df["Ring"] == selected_ring]["Judge Name"]
        selected_name = st.selectbox("2. Select Your Name", ["-- Select Name --"] + list(names_in_ring))

        if selected_name != "-- Select Name --":
            # 5. Check-In Button
            if st.button("CONFIRM CHECK-IN"):
                # Prepare the row for 'Checkins' sheet
                new_entry = pd.DataFrame([
                    {
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Judge Name": selected_name,
                        "Ring": selected_ring
                    }
                ])
                
                # Append to the 'Checkins' worksheet
                existing_checkins = conn.read(worksheet="checkins")
                updated_checkins = pd.concat([existing_checkins, new_entry], ignore_index=True)
                conn.update(worksheet="checkins", data=updated_checkins)
                
                st.success(f"Oss! {selected_name} has been checked in for Ring {selected_ring}.")
                st.balloons()
except Exception as e:
    st.error("Connection Error: Please ensure your Google Sheet is shared and the URL is correct in Secrets.")
