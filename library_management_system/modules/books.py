import streamlit as st
import pandas as pd
from database.db import execute_query, fetch_dataframe
from utils.helpers import generate_id
from utils.validators import is_valid_isbn

def render_books():
    role = st.session_state['role']
    st.title("📚 Book Management")
    
    if role in ['Admin', 'Librarian']:
        tab1, tab2, tab3 = st.tabs(["Search Books", "Add Book", "Manage Categories"])
    else:
        tab1 = st.tabs(["Search Books"])[0]
        tab2 = None
        
    with tab1:
        st.subheader("Search Catalog")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("Search by Title, Author, or ISBN")
        with col2:
            # Fetch categories for filter
            cat_df = fetch_dataframe("SELECT id, name FROM categories")
            cat_options = ["All"] + cat_df['name'].tolist() if not cat_df.empty else ["All"]
            cat_filter = st.selectbox("Category", cat_options)
            
        base_query = """
            SELECT b.id, b.title, b.author, b.isbn, c.name as category, 
                   b.quantity, b.available_copies, b.shelf_number 
            FROM books b
            LEFT JOIN categories c ON b.category_id = c.id
            WHERE 1=1
        """
        params = []
        
        if search_query:
            base_query += " AND (b.title LIKE ? OR b.author LIKE ? OR b.isbn LIKE ?)"
            params.extend([f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"])
            
        if cat_filter != "All":
            base_query += " AND c.name = ?"
            params.append(cat_filter)
            
        df = fetch_dataframe(base_query, tuple(params))
        
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No books found matching your criteria.")

    if role in ['Admin', 'Librarian']:
        with tab2:
            st.subheader("Add New Book")
            with st.form("add_book_form"):
                c1, c2 = st.columns(2)
                with c1:
                    title = st.text_input("Title*")
                    author = st.text_input("Author*")
                    publisher = st.text_input("Publisher")
                    isbn = st.text_input("ISBN")
                with c2:
                    cat_map = {row['name']: row['id'] for _, row in cat_df.iterrows()} if not cat_df.empty else {}
                    category = st.selectbox("Category", list(cat_map.keys())) if cat_map else st.selectbox("Category", ["None"])
                    
                    c2_1, c2_2 = st.columns(2)
                    with c2_1:
                        quantity = st.number_input("Quantity*", min_value=1, value=1)
                    with c2_2:
                        pub_year = st.number_input("Published Year", min_value=1000, max_value=3000, value=2023)
                        
                    shelf_num = st.text_input("Shelf Number")
                    
                submit_book = st.form_submit_button("Add Book")
                
                if submit_book:
                    if not title or not author:
                        st.error("Title and Author are required fields.")
                    elif isbn and not is_valid_isbn(isbn):
                        st.error("Invalid ISBN format.")
                    else:
                        book_id = generate_id()
                        cat_id = cat_map.get(category)
                        
                        insert_query = """
                            INSERT INTO books (id, title, author, publisher, isbn, category_id, quantity, available_copies, shelf_number, published_year)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """
                        res = execute_query(insert_query, (book_id, title, author, publisher, isbn, cat_id, quantity, quantity, shelf_num, pub_year), commit=True)
                        if res is not None:
                            st.success(f"Book '{title}' added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add book. ISBN might already exist.")

        with tab3:
            st.subheader("Categories")
            col1, col2 = st.columns([2, 1])
            with col1:
                st.dataframe(cat_df, use_container_width=True, hide_index=True)
            with col2:
                with st.form("add_cat_form"):
                    new_cat_name = st.text_input("New Category Name")
                    submit_cat = st.form_submit_button("Add")
                    if submit_cat and new_cat_name:
                        cat_id = generate_id()
                        res = execute_query("INSERT INTO categories (id, name) VALUES (?, ?)", (cat_id, new_cat_name), commit=True)
                        if res is not None:
                            st.success("Category added!")
                            st.rerun()
                        else:
                            st.error("Failed. Category may exist.")
