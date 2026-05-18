import streamlit as st
from database.db import execute_query, fetch_dataframe
from utils.helpers import generate_id, get_current_date, calculate_due_date, calculate_fine

def render_transactions():
    role = st.session_state['role']
    user_id = st.session_state['user_id']
    
    st.title("🔄 Transactions")
    
    if role in ['Admin', 'Librarian']:
        tab1, tab2, tab3 = st.tabs(["Issue Book", "Return Book", "All Transactions"])
        
        with tab1:
            st.subheader("Issue Book")
            with st.form("issue_form"):
                # Ideally, we would have searchable dropdowns, but Streamlit native doesn't support it well without external components.
                # We'll use text inputs for User Email and Book ISBN/ID for quick lookup.
                c1, c2 = st.columns(2)
                with c1:
                    u_email = st.text_input("User Email")
                with c2:
                    b_isbn_or_id = st.text_input("Book ISBN or ID")
                    
                days = st.number_input("Days to return", min_value=1, value=14)
                
                submit_issue = st.form_submit_button("Issue Book")
                
                if submit_issue:
                    user = execute_query("SELECT id, status FROM users WHERE email = ?", (u_email,), fetch_one=True)
                    book = execute_query("SELECT id, available_copies, title FROM books WHERE isbn = ? OR id = ?", (b_isbn_or_id, b_isbn_or_id), fetch_one=True)
                    
                    if not user:
                        st.error("User not found.")
                    elif user['status'] != 'Active':
                        st.error("User account is not active.")
                    elif not book:
                        st.error("Book not found.")
                    elif book['available_copies'] <= 0:
                        st.error(f"'{book['title']}' is currently out of stock.")
                    else:
                        # Check if user already has this book issued
                        existing = execute_query("SELECT id FROM transactions WHERE user_id = ? AND book_id = ? AND status = 'Issued'", (user['id'], book['id']), fetch_one=True)
                        if existing:
                            st.error("User already has this book issued.")
                        else:
                            t_id = generate_id()
                            issue_dt = get_current_date()
                            due_dt = calculate_due_date(issue_dt, days)
                            
                            execute_query("INSERT INTO transactions (id, user_id, book_id, issue_date, due_date) VALUES (?, ?, ?, ?, ?)",
                                         (t_id, user['id'], book['id'], issue_dt, due_dt), commit=True)
                            
                            execute_query("UPDATE books SET available_copies = available_copies - 1 WHERE id = ?", (book['id'],), commit=True)
                            
                            st.success(f"Successfully issued '{book['title']}' to {u_email}. Due date: {due_dt}")
                            
        with tab2:
            st.subheader("Return Book")
            with st.form("return_form"):
                trans_id = st.text_input("Transaction ID")
                submit_return = st.form_submit_button("Process Return")
                
                if submit_return:
                    trans = execute_query("SELECT * FROM transactions WHERE id = ?", (trans_id,), fetch_one=True)
                    if not trans:
                        st.error("Transaction not found.")
                    elif trans['status'] == 'Returned':
                        st.info("This book has already been returned.")
                    else:
                        return_dt = get_current_date()
                        fine_amt = calculate_fine(trans['due_date'], return_dt)
                        
                        # Update transaction
                        execute_query("UPDATE transactions SET return_date = ?, fine_amount = ?, status = 'Returned' WHERE id = ?",
                                     (return_dt, fine_amt, trans_id), commit=True)
                        
                        # Update book inventory
                        execute_query("UPDATE books SET available_copies = available_copies + 1 WHERE id = ?", (trans['book_id'],), commit=True)
                        
                        # Create fine record if fine_amt > 0
                        if fine_amt > 0:
                            f_id = generate_id()
                            execute_query("INSERT INTO fines (id, transaction_id, user_id, amount) VALUES (?, ?, ?, ?)",
                                         (f_id, trans_id, trans['user_id'], fine_amt), commit=True)
                            st.warning(f"Book returned. A fine of ${fine_amt:.2f} was generated due to late return.")
                        else:
                            st.success("Book returned successfully on time.")
                            
        with tab3:
            st.subheader("Transaction History")
            df = fetch_dataframe("""
                SELECT t.id, u.email as user, b.title as book, t.issue_date, t.due_date, t.return_date, t.status 
                FROM transactions t
                JOIN users u ON t.user_id = u.id
                JOIN books b ON t.book_id = b.id
                ORDER BY t.issue_date DESC LIMIT 100
            """)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
    else: # Member View
        st.subheader("My Transactions")
        df = fetch_dataframe("""
            SELECT b.title, t.issue_date, t.due_date, t.return_date, t.status, t.fine_amount
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            WHERE t.user_id = ?
            ORDER BY t.issue_date DESC
        """, (user_id,))
        
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("You have no transaction history.")
