import streamlit as st
from utils import db_functions

def show_login_form():
    """
    Displays the login and registration forms.
    Manages user authentication and session state.
    """
    st.header("Login / Register")
    
    login_tab, register_tab = st.tabs(["Login", "Register"])

    # --- Login Tab ---
    with login_tab:
        with st.form("login_form"):
            email_input = st.text_input("Email")
            name_input = st.text_input("Name")
            login_button = st.form_submit_button("Login")

            if login_button:
                if not email_input or not name_input:
                    st.error("Please enter both email and name.")
                else:
                    user_data = db_functions.check_user_credentials(email_input)
                    if user_data and user_data['name'] == name_input:
                        st.session_state['logged_in'] = True
                        st.session_state['user_id'] = user_data['id']
                        st.session_state['user_name'] = user_data['name']
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please check your email and name or register.")

    # --- Register Tab ---
    with register_tab:
        with st.form("register_form"):
            name_input_reg = st.text_input("Enter Your Full Name")
            email_input_reg = st.text_input("Enter Your Email")
            register_button = st.form_submit_button("Register")

            if register_button:
                if not name_input_reg or not email_input_reg:
                    st.error("Please fill out all fields.")
                else:
                    existing_user = db_functions.check_user_credentials(email_input_reg)
                    if existing_user:
                        st.error("This email is already registered. Please log in.")
                    else:
                        success = db_functions.add_user(name_input_reg, email_input_reg)
                        if success:
                            st.success("Registration successful! Please proceed to the Login tab.")
                        else:
                            st.error("Registration failed. Please try again.")
