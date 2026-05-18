import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db import execute_query
from utils.helpers import verify_password, hash_password

def login_user(email, password):
    query = "SELECT * FROM users WHERE email = ?"
    user = execute_query(query, (email,), fetch_one=True)
    if user and verify_password(user['password_hash'], password):
        if user['status'] != 'Active':
            st.error("Your account is not active. Please contact the administrator.")
            return False
        st.session_state['logged_in'] = True
        st.session_state['user_id'] = user['id']
        st.session_state['name'] = user['name']
        st.session_state['role'] = user['role']
        return True
    return False

def init_session_state():
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
        st.session_state['user_id'] = None
        st.session_state['name'] = None
        st.session_state['role'] = None

def logout_user():
    st.session_state['logged_in'] = False
    st.session_state['user_id'] = None
    st.session_state['name'] = None
    st.session_state['role'] = None

from utils.helpers import generate_id, get_current_date
from utils.validators import is_valid_email, is_strong_password

def login_page():
    st.markdown("<h1 style='text-align: center; font-weight: 800; letter-spacing: -1px;'>📚 Central Knowledge Repository</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #888;'>Secure Authentication Gateway</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2, tab3 = st.tabs(["🔐 Secure Login", "📝 New Member Registration", "📖 System Guidelines"])
        
        with tab1:
            st.markdown("### Authentication Required")
            st.markdown("Please enter your registered credentials to access the system.")
            with st.form("login_form"):
                email = st.text_input("Email Address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Authenticate", use_container_width=True)
                
                if submitted:
                    if not email or not password:
                        st.warning("Please provide both email and password")
                    elif login_user(email, password):
                        st.rerun()
                    else:
                        st.error("Authentication Failed: Invalid email or password. Please verify your credentials and try again.")
        
        with tab2:
            st.markdown("### Member Registration")
            st.markdown("Registering grants you `Member` access to search and borrow physical/digital materials. All fields are mandatory.")
            with st.form("register_form"):
                reg_name = st.text_input("Full Legal Name")
                reg_email = st.text_input("Institutional Email Address")
                reg_phone = st.text_input("Contact Number")
                reg_password = st.text_input("Secure Password", type="password", help="Must be at least 6 characters.")
                reg_confirm = st.text_input("Confirm Password", type="password")
                
                st.markdown("---")
                tos_agree = st.checkbox("I agree to the Library Terms of Service, Acceptable Use Policy, and Data Privacy Agreement.")
                
                register_submitted = st.form_submit_button("Register Account", use_container_width=True)
                
                if register_submitted:
                    if not all([reg_name, reg_email, reg_phone, reg_password, reg_confirm]):
                        st.error("All fields must be completed.")
                    elif not is_valid_email(reg_email):
                        st.error("The provided email does not conform to standard RFC 5322 formatting.")
                    elif not is_strong_password(reg_password):
                        st.error("Password entropy is too low. Must be at least 6 characters long.")
                    elif reg_password != reg_confirm:
                        st.error("Cryptographic mismatch: The passwords entered do not match.")
                    elif not tos_agree:
                        st.error("You must explicitly agree to the Terms of Service to proceed.")
                    else:
                        # Check if user exists
                        existing = execute_query("SELECT id FROM users WHERE email = ?", (reg_email,), fetch_one=True)
                        if existing:
                            st.error("An account with this email address already exists in our registry.")
                        else:
                            new_id = generate_id()
                            pwd_hash = hash_password(reg_password)
                            mem_date = get_current_date()
                            try:
                                execute_query("""
                                    INSERT INTO users (id, name, email, phone, role, membership_date, status, password_hash)
                                    VALUES (?, ?, ?, ?, 'Member', ?, 'Active', ?)
                                """, (new_id, reg_name, reg_email, reg_phone, mem_date, pwd_hash), commit=True)
                                st.success("Registration successful! Your demographic and cryptographic profile has been securely recorded. You may now authenticate.")
                                st.balloons()
                            except Exception as e:
                                st.error(f"Database Integrity Error: {str(e)}")

        with tab3:
            st.markdown("### System Operational Guidelines")
            st.info("""
            **1. Authentication Protocol**
            - The system utilizes SHA-256 cryptographic hashing for all credentials.
            - Accounts are subject to strict role-based access control (RBAC).
            
            **2. Member Privileges**
            - Authorized Members may browse the full catalog via Advanced Search.
            - Members can view active transactions, historical borrowing logs, and automated fine calculations.
            
            **3. Administrative Operations**
            - Librarians & Administrators control inventory management via backend operations.
            - Due date calculations and fine accretions are fully automated based on server time.
            
            *If you encounter technical anomalies, please consult the IT Service Desk.*
            """)
