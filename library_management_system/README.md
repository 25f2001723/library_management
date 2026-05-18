# Library Management System

A fully functional, production-grade digital library platform built with Python, Streamlit, and SQLite.

## Features
- **Authentication:** Secure login with role-based access control (Admin, Librarian, Member).
- **Dashboard:** Real-time metrics and visual analytics for inventory and transactions.
- **Book Management:** Add, update, search, and manage books and categories.
- **User Management:** Admins can manage library staff and members.
- **Transactions:** Issue and return books with automatic inventory updates and due date tracking.
- **Fines:** Automatic overdue fine calculation and payment tracking.
- **Modern UI:** Responsive design with Streamlit Option Menu and custom CSS.

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- pip

### 2. Installation
Navigate to the project directory and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Initialize Database and Dummy Data
Run the dummy data script to initialize the SQLite database (`library.db`) and populate it with sample users, categories, and books:
```bash
python dummy_data.py
```

### 4. Run the Application
Start the Streamlit server:
```bash
streamlit run app.py
```

### Default Login Credentials
- **Admin:** `admin@library.com` | Password: `admin123`
- **Member:** `member@library.com` | Password: `member123`

## Directory Structure
- `app.py`: Main application entry point.
- `database/`: Contains SQLite schema and connection utilities.
- `modules/`: Core feature modules (auth, books, users, transactions, fines, dashboard).
- `utils/`: Helper functions and validators.

## Deployment
This app can be deployed to **Streamlit Community Cloud**:
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/).
3. Connect your GitHub account, select the repository, and set the main file path to `app.py`.
4. Deploy!
