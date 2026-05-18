import streamlit as st
from streamlit_option_menu import option_menu
import os
import sys

# Ensure modules can be imported
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database.db import init_db
from modules.auth import init_session_state, login_page, logout_user

# Importing page renderers (we will create these next)
from modules.dashboard import render_dashboard
from modules.books import render_books
from modules.users import render_users
from modules.transactions import render_transactions
from modules.fines import render_fines

st.set_page_config(page_title="Library Management System", page_icon="📚", layout="wide")

# Custom CSS for high-density advanced aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    
    /* Reduce padding to increase data density */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 1.5rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 96% !important;
    }
    
    /* Dense metrics styling */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02));
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 10px 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.1);
    }
    
    /* Sidebar text */
    [data-testid="stSidebar"] {
        background-color: #0e1117;
        border-right: 1px solid #2d3139;
    }
    
    .instruction-text {
        font-size: 0.8rem;
        color: #9aa0a6;
        line-height: 1.5;
        margin-top: 20px;
        padding: 12px;
        background-color: rgba(255,255,255,0.03);
        border-radius: 6px;
        border-left: 3px solid #4a90e2;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #1f4037 0%, #99f2c8 100%);
        color: #111;
        border: none;
        font-weight: 700;
        transition: all 0.3s ease;
    }
    [data-theme="dark"] .stButton > button {
        background: linear-gradient(90deg, #2b5876 0%, #4e4376 100%);
        color: white;
    }
    .stButton > button:hover {
        opacity: 0.9;
        transform: scale(1.02);
        box-shadow: 0 0 15px rgba(74, 144, 226, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
init_db()

# Initialize session state
init_session_state()

if not st.session_state['logged_in']:
    login_page()
else:
    role = st.session_state['role']
    name = st.session_state['name']
    
    # Define menu options based on role
    if role in ['Admin', 'Librarian']:
        menu_options = ["Dashboard", "Books", "Users", "Transactions", "Fines", "Logout"]
        icons = ["house", "book", "people", "arrow-left-right", "cash", "box-arrow-right"]
    else: # Member
        menu_options = ["Dashboard", "Books", "My Transactions", "My Fines", "Logout"]
        icons = ["house", "book", "card-list", "cash", "box-arrow-right"]

    with st.sidebar:
        st.markdown(f"### Welcome, {name}!")
        st.markdown(f"**Role:** {role}")
        st.markdown("---")
        
        selected = option_menu(
            "Main Menu", 
            menu_options,
            icons=icons,
            menu_icon="cast",
            default_index=0
        )

    if selected == "Dashboard":
        render_dashboard()
    elif selected == "Books":
        render_books()
    elif selected == "Users":
        render_users()
    elif selected in ["Transactions", "My Transactions"]:
        render_transactions()
    elif selected in ["Fines", "My Fines"]:
        render_fines()
    elif selected == "Logout":
        logout_user()
        st.rerun()
