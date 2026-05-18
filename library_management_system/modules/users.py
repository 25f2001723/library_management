import streamlit as st
import pandas as pd
from database.db import execute_query, fetch_dataframe
from utils.helpers import generate_id, get_current_date, hash_password
from utils.validators import is_valid_email, is_valid_phone, is_strong_password

def render_users():
    role = st.session_state['role']
    user_id = st.session_state['user_id']
    
    if role in ['Admin', 'Librarian']:
        st.title("👥 User Management")
        
        tab1, tab2 = st.tabs(["User List", "Add New User"])
        
        with tab1:
            st.subheader("Search and View Users")
            search_term = st.text_input("Search by Name or Email", "")
            
            query = "SELECT id, name, email, phone, role, membership_date, status FROM users"
            params = ()
            if search_term:
                query += " WHERE name LIKE ? OR email LIKE ?"
                params = (f"%{search_term}%", f"%{search_term}%")
                
            df = fetch_dataframe(query, params)
            if not df.empty:
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No users found.")
                
        with tab2:
            st.subheader("Add New User")
            with st.form("add_user_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_name = st.text_input("Full Name")
                    new_email = st.text_input("Email")
                    new_phone = st.text_input("Phone Number")
                with col2:
                    new_role = st.selectbox("Role", ["Member", "Librarian", "Admin"]) if role == 'Admin' else st.selectbox("Role", ["Member"])
                    new_status = st.selectbox("Status", ["Active", "Inactive"])
                    new_password = st.text_input("Default Password", type="password")
                    
                submit_user = st.form_submit_button("Add User")
                
                if submit_user:
                    if not new_name or not new_email or not new_password:
                        st.error("Name, Email, and Password are required.")
                    elif not is_valid_email(new_email):
                        st.error("Invalid email format.")
                    elif not is_strong_password(new_password):
                        st.error("Password must be at least 6 characters long.")
                    else:
                        new_id = generate_id()
                        mem_date = get_current_date()
                        pwd_hash = hash_password(new_password)
                        
                        insert_query = """
                            INSERT INTO users (id, name, email, phone, role, membership_date, status, password_hash)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """
                        res = execute_query(insert_query, (new_id, new_name, new_email, new_phone, new_role, mem_date, new_status, pwd_hash), commit=True)
                        if res is not None:
                            st.success(f"User {new_name} added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add user. Email might already exist.")
                            
    else:
        st.title("👤 My Profile")
        user_info = execute_query("SELECT name, email, phone, membership_date, status FROM users WHERE id = ?", (user_id,), fetch_one=True)
        
        if user_info:
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Name:** {user_info['name']}")
                st.write(f"**Email:** {user_info['email']}")
                st.write(f"**Phone:** {user_info['phone']}")
            with col2:
                st.write(f"**Member Since:** {user_info['membership_date']}")
                st.write(f"**Status:** {user_info['status']}")
                
            st.markdown("---")
            st.subheader("Update Password")
            with st.form("update_pwd_form"):
                new_pwd = st.text_input("New Password", type="password")
                confirm_pwd = st.text_input("Confirm New Password", type="password")
                submit_pwd = st.form_submit_button("Update Password")
                
                if submit_pwd:
                    if not is_strong_password(new_pwd):
                        st.error("Password must be at least 6 characters.")
                    elif new_pwd != confirm_pwd:
                        st.error("Passwords do not match.")
                    else:
                        pwd_hash = hash_password(new_pwd)
                        execute_query("UPDATE users SET password_hash = ? WHERE id = ?", (pwd_hash, user_id), commit=True)
                        st.success("Password updated successfully!")
