import streamlit as st
import pandas as pd
import hashlib
import os
import sys
import sqlite3
from datetime import datetime, timedelta

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from generate_offer_letter import fetch_employee_data, generate_offer_letter_with_agent, save_to_pdf
from send_email_agent import send_offer_letter_email
from manage_employees import add_employee, delete_employee
from query_offers_ui import render_query_offers_page
from app_guide_ui import render_floating_guide

from dotenv import load_dotenv
load_dotenv()

nda_months = [ f"{i} months" for i in range(1, 13)]

# Set page config
st.set_page_config(
    page_title="HR Portal",
    page_icon="👥",
    layout="centered"
)

# File to store credentials
CREDENTIALS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "hr_credentials.xlsx")

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_credentials():
    """Load credentials from Excel file"""
    if os.path.exists(CREDENTIALS_FILE):
        try:
            df = pd.read_excel(CREDENTIALS_FILE)
            return df
        except Exception as e:
            st.error(f"Error loading credentials: {e}")
            return pd.DataFrame(columns=['Name', 'Email', 'Password'])
    else:
        return pd.DataFrame(columns=['Name', 'Email', 'Password'])

def save_credentials(df):
    """Save credentials to Excel file"""
    try:
        df.to_excel(CREDENTIALS_FILE, index=False)
        return True
    except Exception as e:
        st.error(f"Error saving credentials: {e}")
        return False

def authenticate(email, password):
    """Authenticate user with email and password"""
    df = load_credentials()
    hashed_password = hash_password(password)
    
    # Check if user exists and password matches
    matching_users = df[(df['Email'] == email) & (df['Password'] == hashed_password)]
    
    if not matching_users.empty:
        return matching_users.iloc[0]['Name'], True
    return None, False

def signup(name, email, password):
    """Register new user"""
    df = load_credentials()
    
    # Check if email already exists
    if email in df['Email'].values:
        return False, "Email already registered!"
    
    # Add new user
    hashed_password = hash_password(password)
    new_user = pd.DataFrame({
        'Name': [name],
        'Email': [email],
        'Password': [hashed_password]
    })
    
    df = pd.concat([df, new_user], ignore_index=True)
    
    if save_credentials(df):
        return True, "Sign up successful! Please login."
    else:
        return False, "Sign up failed. Please try again."

def load_all_employees():
    """Load all employees from database"""
    DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")
    if not os.path.exists(DB_FILE):
        return pd.DataFrame()
    
    try:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql_query('''
            SELECT employee_id, name, email, position, department, experience_years
            FROM employees
            ORDER BY name
        ''', conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error loading employees: {e}")
        return pd.DataFrame()

def search_employees(search_term):
    """Search employees by name, ID, department, or position"""
    DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")
    if not os.path.exists(DB_FILE):
        return pd.DataFrame()
    
    try:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql_query('''
            SELECT employee_id, name, email, position, department, experience_years
            FROM employees
            WHERE name LIKE ? OR employee_id LIKE ? OR department LIKE ? OR position LIKE ?
            ORDER BY name
        ''', conn, params=[f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'])
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error searching employees: {e}")
        return pd.DataFrame()

def main():
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_name' not in st.session_state:
        st.session_state.user_name = ""
    if 'hr_email' not in st.session_state:
        st.session_state.hr_email = ""
    
    # Check if user is authenticated
    if st.session_state.authenticated:
        st.success(f"Welcome, {st.session_state.user_name}! You are logged in.")
        
        # Navigation
        page = st.radio("Navigation", ["Generate Offer Letters", "View Sent Offers", "Manage Employees", "Ask About Offers"], horizontal=True)
        st.markdown("---")
        
        # Sidebar with logout and guide
        with st.sidebar:
            if st.button("Logout"):
                st.session_state.authenticated = False
                st.session_state.user_name = ""
                st.session_state.hr_email = ""
                st.rerun()
            
            # Render floating guide on all pages with current page context
            render_floating_guide(current_page=page)
        
        # Main HR Portal Dashboard
        if page == "Generate Offer Letters":
            # Initialize session state for offer letter generation
            if 'selected_employee_id' not in st.session_state:
                st.session_state.selected_employee_id = None
            if 'offer_letter_generated' not in st.session_state:
                st.session_state.offer_letter_generated = False
            if 'pdf_file_path' not in st.session_state:
                st.session_state.pdf_file_path = None
            if 'offer_letter_text' not in st.session_state:
                st.session_state.offer_letter_text = ""
            if 'selected_employee' not in st.session_state:
                st.session_state.selected_employee = None
            if 'deadline' not in st.session_state:
                st.session_state.deadline = ""
            
            st.title("📝 Offer Letter Generator")
            st.markdown("---")
            
            # Two columns for employee selection
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("🔍 Search Employee")
                search_term = st.text_input("Search by name, ID, department, or position", 
                                           placeholder="e.g., Marketing, Manager, EMP0001",
                                           key="search_input")
                
                # Load and filter employees
                all_employees = load_all_employees()
                
                if search_term:
                    filtered_employees = search_employees(search_term)
                else:
                    filtered_employees = all_employees
                
                if not filtered_employees.empty:
                    st.info(f"Showing {len(filtered_employees)} employee(s)")
                    
                    # Create a selectbox for employee selection
                    employee_list = filtered_employees.apply(
                        lambda row: f"{row['name']} ({row['employee_id']}) - {row['position']}, {row['department']}", 
                        axis=1
                    ).tolist()
                    
                    selected_index = st.selectbox(
                        "Select an employee:",
                        range(len(employee_list)),
                        format_func=lambda i: employee_list[i],
                        key="employee_selectbox"
                    )
                    
                    if selected_index is not None:
                        selected_employee = filtered_employees.iloc[selected_index]
                        st.session_state.selected_employee_id = selected_employee['employee_id']
                        st.session_state.selected_employee = selected_employee
                else:
                    st.warning("No employees found matching your search.")
                    st.session_state.selected_employee_id = None
            
            with col2:
                st.subheader("👤 Selected Employee")
                if st.session_state.selected_employee_id:
                    employee = st.session_state.selected_employee
                    st.success("✓ Employee Selected")
                    st.markdown(f"**Name:** {employee['name']}")
                    st.markdown(f"**ID:** {employee['employee_id']}")
                    st.markdown(f"**Email:** {employee['email']}")
                    st.markdown(f"**Position:** {employee['position']}")
                    st.markdown(f"**Department:** {employee['department']}")
                    st.markdown(f"**Experience:** {employee['experience_years']} years")
                else:
                    st.info("👆 Select an employee from the list")
            
            # Offer letter generation section
            if st.session_state.selected_employee_id:
                st.markdown("---")
                st.subheader("📄 Offer Letter Details")
                
                col3, col4 = st.columns(2)
                
                with col3:
                    # Use date picker for start date
                    selected_start_date = st.date_input("Start Date", 
                                                        value=datetime.now().date() + timedelta(days=30) if not st.session_state.offer_letter_generated else datetime.now().date(),
                                                        min_value=datetime.now().date())
                    start_date = selected_start_date.strftime("%B %d, %Y")

                    # NDA duration dropdown
                    nda_duration = st.selectbox(
                                        "NDA Duration",
                                        nda_months,
                                    )
                    st.session_state.nda_duration = nda_duration
                    try:
                        st.session_state.nda_duration_months = int(nda_duration.split()[0])
                    except Exception:
                        st.session_state.nda_duration_months = None
                    
                    reporting_manager = st.text_input("Reporting Manager", placeholder="Manager's name", 
                                                      value="Sarah Johnson" if not st.session_state.offer_letter_generated else "")
                
                with col4:
                    # Calculate deadline based on the selected start date
                    deadline_date = selected_start_date + timedelta(days=30)
                    deadline = deadline_date.strftime("%B %d, %Y")
                    st.info(f"**Response Deadline:** {deadline}")
                    
                    # Display selected start date
                    st.info(f"**Selected Start Date:** {start_date}")
                    
                    # Show OpenAI API key status
                    if os.getenv("OPENAI_API_KEY"):
                        st.success("✅ OpenAI API configured")
                    else:
                        st.warning("⚠️ OpenAI API key not set")
                        st.caption("Set OPENAI_API_KEY environment variable")
                
                # Generate Offer Letter button
                if st.button("🚀 Generate Offer Letter", type="primary", use_container_width=True):
                    if not os.getenv("OPENAI_API_KEY"):
                        st.error("❌ OpenAI API key not set. Please configure it in your environment.")
                    else:
                        with st.spinner("🤖 AI Agent is generating your offer letter. This may take a moment..."):
                            try:
                                # Fetch full employee data
                                employee_data = fetch_employee_data(st.session_state.selected_employee_id)
                                
                                if employee_data:
                                    # Get today's date for the letter
                                    today_date = datetime.now().strftime("%B %d, %Y")
                                    
                                    # Prepare additional info
                                    additional_info = {
                                        'letter_date': today_date,
                                        'start_date': start_date or 'TBD',
                                        'reporting_manager': reporting_manager or 'TBD',
                                        'deadline': deadline,   
                                        'nda_duration': st.session_state.get('nda_duration', '12 months')
                                    }
                                    
                                    # Generate offer letter
                                    generated_letter = generate_offer_letter_with_agent(employee_data, additional_info)
                                    
                                    # Save to PDF
                                    pdf_path = save_to_pdf(generated_letter, employee_data['employee_id'], employee_data['name'])
                                    
                                    st.session_state.offer_letter_generated = True
                                    st.session_state.pdf_file_path = pdf_path
                                    st.session_state.offer_letter_text = generated_letter  # Store letter text
                                    st.session_state.deadline = deadline  # Store deadline
                                    st.success("✅ Offer letter generated successfully!")
                                    
                                    # Display the generated letter
                                    st.markdown("---")
                                    st.subheader("📋 Generated Offer Letter Preview")
                                    st.text_area("Letter Content", value=generated_letter, height=400)
                                    
                                else:
                                    st.error("❌ Failed to fetch employee data")
                                    
                            except Exception as e:
                                st.error(f"❌ Error generating offer letter: {str(e)}")
                                st.exception(e)
                
                # Download and Send buttons (appears after generation)
                if st.session_state.offer_letter_generated and st.session_state.pdf_file_path:
                    st.markdown("---")
                    col_download, col_send = st.columns(2)
                    
                    with col_download:
                        if os.path.exists(st.session_state.pdf_file_path):
                            with open(st.session_state.pdf_file_path, "rb") as pdf_file:
                                st.download_button(
                                    label="📥 Download Offer Letter PDF",
                                    data=pdf_file.read(),
                                    file_name=os.path.basename(st.session_state.pdf_file_path),
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                        else:
                            st.error("PDF file not found. Please regenerate the offer letter.")
                    
                    with col_send:
                        if st.session_state.selected_employee_id and os.path.exists(st.session_state.pdf_file_path):
                            if st.button("📧 Send Offer Letter via Email", type="primary", use_container_width=True):
                                with st.spinner("🤖 AI agent is composing and sending your email..."):
                                    try:
                                        # Get employee data
                                        employee_data = fetch_employee_data(st.session_state.selected_employee_id)
                                        employee_email = st.session_state.selected_employee['email']
                                        
                                        # Get HR email
                                        hr_email = st.session_state.hr_email
                                        
                                        # Use stored offer letter text
                                        offer_letter_text = st.session_state.offer_letter_text
                                        
                                        # Send email
                                        success, message = send_offer_letter_email(
                                            hr_email=hr_email,
                                            employee_email=employee_email,
                                            employee_data=employee_data,
                                            pdf_file_path=st.session_state.pdf_file_path,
                                            offer_letter_text=offer_letter_text,
                                            deadline=st.session_state.deadline
                                        )
                                        
                                        if success:
                                            st.success(f"✅ {message}")
                                        else:
                                            st.error(f"❌ {message}")
                                            
                                    except Exception as e:
                                        st.error(f"❌ Error sending email: {str(e)}")
                                        st.exception(e)
            
            else:
                st.info("👆 Please select an employee to generate an offer letter.")
        
        elif page == "View Sent Offers":
            st.title("📊 Sent Offers Database")
            st.markdown("---")
            
            try:
                # Load offers from database
                offer_db_path = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")
                conn = sqlite3.connect(offer_db_path)
                df = pd.read_sql_query('''
                    SELECT 
                        employee_id,
                        name,
                        email,
                        position,
                        department,
                        offer_sent_date,
                        offer_deadline,
                        status
                    FROM offered_employees
                    ORDER BY offer_sent_date DESC
                ''', conn)
                conn.close()
                
                if df.empty:
                    st.info("📭 No offer letters have been sent yet.")
                else:
                    # Display statistics
                    col_stat1, col_stat2, col_stat3 = st.columns(3)
                    with col_stat1:
                        st.metric("Total Offers", len(df))
                    with col_stat2:
                        st.metric("Pending", len(df[df['status'] == 'Sent']))
                    with col_stat3:
                        st.metric("Accepted", len(df[df['status'] == 'Accepted']))
                    
                    st.markdown("---")
                    
                    # Display table
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    
                    # Allow updating status
                    st.markdown("---")
                    st.subheader("Update Offer Status")
                    
                    col_update1, col_update2 = st.columns(2)
                    with col_update1:
                        employee_ids = df['employee_id'].tolist()
                        if employee_ids:
                            selected_id = st.selectbox("Select Employee ID", employee_ids)
                        else:
                            selected_id = None
                    
                    with col_update2:
                        new_status = st.selectbox("New Status", ['Sent', 'Accepted', 'Declined', 'Expired'])
                    
                    if st.button("Update Status", type="primary"):
                        try:
                            offer_db_path = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")
                            conn = sqlite3.connect(offer_db_path)
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE offered_employees 
                                SET status = ?
                                WHERE employee_id = ?
                            ''', (new_status, selected_id))
                            conn.commit()
                            conn.close()
                            st.success(f"✅ Updated status for {selected_id} to '{new_status}'")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error updating status: {str(e)}")
                    
            except sqlite3.OperationalError as e:
                if "no such table" in str(e):
                    st.info("📭 No offer letters have been sent yet. The database will be created when you send your first offer.")
                else:
                    st.error(f"❌ Database error: {str(e)}")
        
        elif page == "Manage Employees":
            st.title("👥 Employee Management")
            st.markdown("---")
            
            # Tab for Add and Delete
            tab_add, tab_delete = st.tabs(["➕ Add Employee", "🗑️ Delete Employee"])
            
            with tab_add:
                st.subheader("Add New Employee")
                st.markdown("---")
                
                with st.form("add_employee_form", clear_on_submit=True):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        name = st.text_input("Full Name *", placeholder="John Doe")
                        employee_id = st.text_input("Employee ID *", placeholder="EMP0001")
                        email = st.text_input("Email *", placeholder="john.doe@company.com")
                        phone = st.text_input("Phone", placeholder="+1-234-567-8900")
                    
                    with col2:
                        position = st.text_input("Position", placeholder="Software Engineer")
                        department = st.text_input("Department", placeholder="Engineering")
                        experience_years = st.number_input("Years of Experience", min_value=0, max_value=50, value=0, step=1)
                        skills = st.text_area("Skills", placeholder="Python, SQL, JavaScript")
                    
                    submit_button = st.form_submit_button("➕ Add Employee", type="primary", use_container_width=True)
                    
                    if submit_button:
                        # Validate required fields
                        if not name or not employee_id or not email:
                            st.error("❌ Please fill in all required fields (marked with *)")
                        else:
                            with st.spinner("Adding employee..."):
                                success, message = add_employee(
                                    name=name,
                                    employee_id=employee_id,
                                    email=email,
                                    phone=phone if phone else None,
                                    position=position if position else None,
                                    department=department if department else None,
                                    experience_years=int(experience_years) if experience_years else None,
                                    skills=skills if skills else None
                                )
                                
                                if success:
                                    st.success(f"✅ {message}")
                                else:
                                    st.error(f"❌ {message}")
            
            with tab_delete:
                st.subheader("Delete Employee")
                st.markdown("---")
                
                # Load all employees for selection
                all_employees = load_all_employees()
                
                if not all_employees.empty:
                    st.info("Select an employee to delete:")
                    
                    # Create selectbox for employee selection
                    employee_list = all_employees.apply(
                        lambda row: f"{row['name']} ({row['employee_id']}) - {row['position']}", 
                        axis=1
                    ).tolist()
                    
                    selected_index = st.selectbox(
                        "Select Employee",
                        range(len(employee_list)),
                        format_func=lambda i: employee_list[i]
                    )
                    
                    if selected_index is not None:
                        selected_employee = all_employees.iloc[selected_index]
                        
                        # Display selected employee details
                        st.markdown("---")
                        st.warning("⚠️ You are about to delete the following employee:")
                        st.markdown(f"**Name:** {selected_employee['name']}")
                        st.markdown(f"**ID:** {selected_employee['employee_id']}")
                        st.markdown(f"**Email:** {selected_employee['email']}")
                        st.markdown(f"**Position:** {selected_employee['position']}")
                        st.markdown(f"**Department:** {selected_employee['department']}")
                        
                        # Confirmation button
                        if st.button("🗑️ Delete Employee", type="primary", use_container_width=True):
                            with st.spinner("Deleting employee..."):
                                success, message = delete_employee(selected_employee['employee_id'])
                                
                                if success:
                                    st.success(f"✅ {message}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ {message}")
                else:
                    st.info("📭 No employees in the database.")
        
        elif page == "Ask About Offers":
            render_query_offers_page()
        
    else:
        # Create tabs for Login and Sign Up
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            st.header("HR Login")
            st.markdown("---")
            
            with st.form("login_form"):
                email = st.text_input("Email ID", placeholder="Enter your email")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit_button = st.form_submit_button("Login")
                
                if submit_button:
                    if email and password:
                        name, authenticated = authenticate(email, password)
                        if authenticated:
                            st.session_state.authenticated = True
                            st.session_state.user_name = name
                            st.session_state.hr_email = email  # Store HR email
                            st.success(f"Login successful! Welcome, {name}!")
                            st.rerun()
                        else:
                            st.error("Invalid email or password!")
                    else:
                        st.warning("Please fill in all fields!")
        
        with tab2:
            st.header("HR Sign Up")
            st.markdown("---")
            
            with st.form("signup_form"):
                name = st.text_input("Full Name", placeholder="Enter your full name")
                email = st.text_input("Email ID", placeholder="Enter your email")
                password = st.text_input("Password", type="password", placeholder="Create a password")
                submit_button = st.form_submit_button("Sign Up")
                
                if submit_button:
                    if name and email and password:
                        success, message = signup(name, email, password)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)
                    else:
                        st.warning("Please fill in all fields!")

if __name__ == "__main__":
    main()

