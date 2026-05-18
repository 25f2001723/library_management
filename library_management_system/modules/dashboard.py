import streamlit as st
import pandas as pd
import plotly.express as px
from database.db import execute_query, fetch_dataframe

def render_dashboard():
    st.markdown("<h1 style='font-weight: 700; border-bottom: 2px solid #ddd; padding-bottom: 10px;'>📊 Advanced Analytics Command Center</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #888; font-size: 0.95rem;'>Comprehensive overview of system telemetry, inventory state, and transaction velocities.</p>", unsafe_allow_html=True)
    
    role = st.session_state['role']
    user_id = st.session_state['user_id']
    
    if role in ['Admin', 'Librarian']:
        st.markdown("### Top-Level Telemetry")
        # Fetch Admin Metrics
        total_books_res = execute_query("SELECT SUM(quantity) as count, SUM(available_copies) as avail FROM books", fetch_one=True)
        total_books = total_books_res['count'] if total_books_res and total_books_res['count'] else 0
        total_avail = total_books_res['avail'] if total_books_res and total_books_res['avail'] else 0
        
        total_users_res = execute_query("SELECT COUNT(*) as count FROM users WHERE role = 'Member'", fetch_one=True)
        total_members = total_users_res['count'] if total_users_res else 0
        
        active_issues_res = execute_query("SELECT COUNT(*) as count FROM transactions WHERE status = 'Issued'", fetch_one=True)
        active_issues = active_issues_res['count'] if active_issues_res else 0
        
        overdue_res = execute_query("SELECT COUNT(*) as count FROM transactions WHERE status = 'Issued' AND date('now') > date(due_date)", fetch_one=True)
        overdue_books = overdue_res['count'] if overdue_res else 0
        
        total_fines_res = execute_query("SELECT SUM(amount) as total FROM fines WHERE status = 'Paid'", fetch_one=True)
        total_fines = total_fines_res['total'] if total_fines_res and total_fines_res['total'] else 0.0

        unpaid_fines_res = execute_query("SELECT SUM(amount) as total FROM fines WHERE status = 'Unpaid'", fetch_one=True)
        unpaid_fines = unpaid_fines_res['total'] if unpaid_fines_res and unpaid_fines_res['total'] else 0.0

        # Render Metrics
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1:
            st.metric(label="Total Stock", value=total_books, delta=f"{total_avail} Available", delta_color="normal")
        with col2:
            st.metric(label="Active Members", value=total_members)
        with col3:
            st.metric(label="Active Issues", value=active_issues)
        with col4:
            st.metric(label="Overdue Volumes", value=overdue_books, delta="-Action Required", delta_color="inverse" if overdue_books > 0 else "off")
        with col5:
            st.metric(label="Capital Collected", value=f"${total_fines:.2f}")
        with col6:
            st.metric(label="Outstanding Fines", value=f"${unpaid_fines:.2f}", delta="-Deficit", delta_color="inverse" if unpaid_fines > 0 else "off")
            
        st.markdown("---")
        
        # Charts and Dense Grids
        col_chart1, col_chart2 = st.columns([1, 1.5])
        
        with col_chart1:
            st.subheader("Inventory Distribution matrix")
            st.markdown("<p style='font-size: 0.8rem; color: #888;'>Categorical breakdown of catalog mass relative to topological sectors.</p>", unsafe_allow_html=True)
            df_cats = fetch_dataframe("""
                SELECT c.name as Category, SUM(b.quantity) as Stock, SUM(b.available_copies) as Available 
                FROM categories c 
                LEFT JOIN books b ON c.id = b.category_id 
                GROUP BY c.id
                ORDER BY Stock DESC
            """)
            if not df_cats.empty:
                fig = px.pie(df_cats, names='Category', values='Stock', hole=0.4, color_discrete_sequence=px.colors.sequential.Plasma)
                fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=300)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("**Dense Data View:**")
                st.dataframe(df_cats, use_container_width=True, hide_index=True)
            else:
                st.info("No category data available.")
                
        with col_chart2:
            st.subheader("Transaction Velocity & Temporal Dynamics")
            st.markdown("<p style='font-size: 0.8rem; color: #888;'>Time-series analysis of borrowing frequency overlaid with predictive load parameters.</p>", unsafe_allow_html=True)
            df_trans = fetch_dataframe("""
                SELECT t.issue_date as Date, COUNT(t.id) as Issues 
                FROM transactions t 
                GROUP BY t.issue_date 
                ORDER BY t.issue_date DESC LIMIT 14
            """)
            if not df_trans.empty:
                df_trans = df_trans.sort_values(by="Date")
                fig = px.area(df_trans, x='Date', y='Issues', markers=True, color_discrete_sequence=['#4a90e2'])
                fig.update_layout(margin=dict(t=10, b=0, l=0, r=0), height=300)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No transaction data available.")
                
            st.markdown("### Critical Operations Log")
            st.markdown("<p style='font-size: 0.8rem; color: #888;'>Recent system events requiring administrative oversight or auditing.</p>", unsafe_allow_html=True)
            df_overdue = fetch_dataframe("""
                SELECT t.id as Transaction_ID, u.email as User, b.isbn as ISBN, t.due_date as Deadline
                FROM transactions t
                JOIN users u ON t.user_id = u.id
                JOIN books b ON t.book_id = b.id
                WHERE t.status = 'Issued' AND date('now') > date(t.due_date)
                ORDER BY t.due_date ASC LIMIT 5
            """)
            if not df_overdue.empty:
                st.error("⚠️ Overdue Triggers Active:")
                st.dataframe(df_overdue, use_container_width=True, hide_index=True)
            else:
                st.success("✅ Operational Parameters Normal: No critical overdue anomalies detected.")

    else:
        # Member Dashboard
        st.markdown("### Member Telemetry & Profile Dynamics")
        st.markdown("Welcome to your personal knowledge access portal. Below is a comprehensive breakdown of your cryptographic and physical footprint within the repository.")
        
        active_issues_res = execute_query("SELECT COUNT(*) as count FROM transactions WHERE user_id = ? AND status = 'Issued'", (user_id,), fetch_one=True)
        active_issues = active_issues_res['count'] if active_issues_res else 0
        
        overdue_res = execute_query("SELECT COUNT(*) as count FROM transactions WHERE user_id = ? AND status = 'Issued' AND date('now') > date(due_date)", (user_id,), fetch_one=True)
        overdue_books = overdue_res['count'] if overdue_res else 0
        
        unpaid_fines_res = execute_query("SELECT SUM(amount) as total FROM fines WHERE user_id = ? AND status = 'Unpaid'", (user_id,), fetch_one=True)
        unpaid_fines = unpaid_fines_res['total'] if unpaid_fines_res and unpaid_fines_res['total'] else 0.0

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Current Assets Borrowed", value=active_issues)
        with col2:
            st.metric(label="Delinquent Assets", value=overdue_books, delta="Action Required" if overdue_books > 0 else "", delta_color="inverse")
        with col3:
            st.metric(label="Financial Liability", value=f"${unpaid_fines:.2f}", delta="Due Immediately" if unpaid_fines > 0 else "", delta_color="inverse")
            
        st.markdown("---")
        st.subheader("Asset Status Matrix")
        df_my_books = fetch_dataframe("""
            SELECT b.title as Resource_Title, b.author as Author, t.issue_date as Acquisition_Date, t.due_date as Deadline
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            WHERE t.user_id = ? AND t.status = 'Issued'
        """, (user_id,))
        
        if not df_my_books.empty:
            st.dataframe(df_my_books, use_container_width=True, hide_index=True)
        else:
            st.info("No active resource acquisitions detected under your profile.")
