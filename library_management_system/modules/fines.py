import streamlit as st
from database.db import execute_query, fetch_dataframe
from utils.helpers import get_current_date

def render_fines():
    role = st.session_state['role']
    user_id = st.session_state['user_id']
    
    st.title("💰 Fine Management")
    
    if role in ['Admin', 'Librarian']:
        tab1, tab2 = st.tabs(["Unpaid Fines", "Fine History"])
        
        with tab1:
            st.subheader("Collect Fines")
            unpaid_df = fetch_dataframe("""
                SELECT f.id, u.email as user, f.amount, f.transaction_id
                FROM fines f
                JOIN users u ON f.user_id = u.id
                WHERE f.status = 'Unpaid'
            """)
            
            if not unpaid_df.empty:
                st.dataframe(unpaid_df, use_container_width=True, hide_index=True)
                
                with st.form("pay_fine_form"):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        fine_id = st.selectbox("Select Fine ID to Mark as Paid", unpaid_df['id'].tolist())
                    with c2:
                        submit_pay = st.form_submit_button("Mark as Paid", use_container_width=True)
                        
                    if submit_pay:
                        execute_query("UPDATE fines SET status = 'Paid', payment_date = ? WHERE id = ?", (get_current_date(), fine_id), commit=True)
                        st.success(f"Fine {fine_id} marked as paid.")
                        st.rerun()
            else:
                st.success("No unpaid fines.")
                
        with tab2:
            st.subheader("Paid Fines History")
            paid_df = fetch_dataframe("""
                SELECT f.id, u.email as user, f.amount, f.payment_date 
                FROM fines f
                JOIN users u ON f.user_id = u.id
                WHERE f.status = 'Paid'
                ORDER BY f.payment_date DESC LIMIT 100
            """)
            if not paid_df.empty:
                st.dataframe(paid_df, use_container_width=True, hide_index=True)
            else:
                st.info("No paid fines history.")
                
    else: # Member View
        st.subheader("My Fines")
        my_fines_df = fetch_dataframe("""
            SELECT amount, status, payment_date
            FROM fines
            WHERE user_id = ?
            ORDER BY status DESC
        """, (user_id,))
        
        if not my_fines_df.empty:
            st.dataframe(my_fines_df, use_container_width=True, hide_index=True)
        else:
            st.success("You have no fines. Great job!")
