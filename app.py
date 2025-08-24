import streamlit as st
from modules import authentication, dashboard, questionnaire_handler, data_export
from utils import db_functions
import os

# --- Page Configuration and Initial Setup ---
st.set_page_config(
    page_title="EconModel",
    page_icon="🇧🇩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Run the database setup function at the start of the app
# This call is what caused the error. We are ensuring the function exists now.
db_functions.setup_database()

# --- Initialize Session State ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_name = None

# --- Main Application Logic ---
if not st.session_state.logged_in:
    st.title("Welcome to the Bangladesh Economic Model Research App")
    st.write("Please log in or register to continue.")
    authentication.show_login_form()
else:
    # --- Logged-in View with Sidebar Navigation ---
    with st.sidebar:
        st.subheader(f"Welcome, {st.session_state.user_name}!")
        
        # Navigation Radio Buttons
        page = st.radio(
            "Main Menu",
            ["Dashboard", "Create Questionnaire", "Take Questionnaire"],
            captions=[
                "View data insights.",
                "For researchers.",
                "For respondents."
            ]
        )
        
        st.markdown("---")
        if st.button("Logout"):
            # Clear all session data on logout
            for key in st.session_state.keys():
                del st.session_state[key]
            st.session_state.logged_in = False
            st.rerun()

    # --- Page Routing ---
    if page == "Dashboard":
        dashboard.show_dashboard_page()
        
        # Add a button to download the master Excel file
        st.markdown("---")
        st.subheader("Export All Data")
        if st.button("Generate and Download Master Excel File"):
            with st.spinner("Generating master file..."):
                filename = data_export.export_all_data_to_excel()
                if filename and os.path.exists(filename):
                    with open(filename, "rb") as file:
                        st.download_button(
                            label="Click to Download",
                            data=file,
                            file_name="master_dataset.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                else:
                    st.error("No data available to export.")

    elif page == "Create Questionnaire":
        questionnaire_handler.show_create_questionnaire_page()

    elif page == "Take Questionnaire":
        questionnaire_handler.show_take_questionnaire_page()
