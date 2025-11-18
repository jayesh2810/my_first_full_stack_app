# HR Portal - Streamlit App

A comprehensive HR management system built with Streamlit featuring authentication, employee management, and AI-powered offer letter generation.

## Features

### 🔐 Authentication
- **Login**: HR personnel can login using email ID and password
- **Sign Up**: New HR users can register with Name, Email, and Password
- **Secure Storage**: Credentials are stored in an Excel file (`hr_credentials.xlsx`)
- **Password Hashing**: Passwords are hashed using SHA256 for security
- **Session Management**: Maintains user session after login

### 👥 Employee Management
- **Search Employees**: Search by name, ID, department, or position
- **View All Employees**: Browse complete employee database
- **Employee Details**: View comprehensive employee information
- **Add Employees**: Add new employees with full details to the database
- **Delete Employees**: Remove employees from the database with confirmation

### 🤖 AI-Powered Offer Letter Generation
- **CrewAI Integration**: Uses gpt-4o-mini model for intelligent letter generation
- **Smart Personalization**: AI agent considers employee background, skills, and experience
- **PDF Export**: Automatically generates professional PDF offer letters
- **Customizable**: Add start date, reporting manager, and other details

### 📧 Automated Email Sending
- **Gmail SMTP Integration**: Send offer letters directly via Gmail SMTP
- **AI Email Composition**: CrewAI agent creates personalized email content
- **Professional Attachments**: Automatically attach PDF offer letters
- **One-Click Send**: Send with a single button click
- **Secure Authentication**: Uses Gmail App Passwords (no OAuth required)

### 📊 Offer Tracking
- **Centralized Database**: All sent offers are stored in `offered_employees.db`
- **Status Management**: Track offers as Sent, Accepted, Declined, or Expired
- **View History**: Complete history of all offer letters sent
- **Update Status**: Easily update offer status from the UI
- **Statistics Dashboard**: Quick overview of total, pending, and accepted offers

## Installation

1. Create a virtual environment (optional but recommended):
```bash
python -m venv demo
demo\Scripts\activate  # On Windows
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## How it Works

### Authentication
1. **Sign Up**: Click on the "Sign Up" tab, enter your Name, Email, and Password, then click "Sign Up"
2. **Login**: Click on the "Login" tab, enter your Email and Password, then click "Login"
3. **Credentials Storage**: All credentials are stored in `hr_credentials.xlsx` file
4. **Logout**: Click the "Logout" button in the sidebar to log out

### Generating Offer Letters
1. **Search/Browse**: Use the search bar to find employees or browse all employees
2. **Select Employee**: Click on an employee from the list to view their details
3. **Enter Details**: Choose start date from calendar and provide reporting manager
4. **Generate**: Click "Generate Offer Letter" button - AI agent creates personalized letter
5. **Review**: Preview the generated letter
6. **Download**: Click "Download Offer Letter PDF" button
7. **Send**: Click "Send Offer Letter via Email" - AI agent composes and sends email

### Viewing Sent Offers
1. **Navigate**: Click on "View Sent Offers" in the navigation
2. **View Statistics**: See total offers, pending, and accepted counts
3. **Browse History**: View all sent offers in a comprehensive table
4. **Update Status**: Select an employee and update their offer status
5. **Track Progress**: Monitor which offers have been accepted or declined

### Managing Employees
1. **Navigate**: Click on "Manage Employees" in the navigation
2. **Add Employee**: Fill in employee details and click "Add Employee"
   - Required fields: Name, Employee ID, Email
   - Optional fields: Phone, Position, Department, Experience, Skills
3. **Delete Employee**: Select employee from dropdown and confirm deletion
   - View employee details before confirming
   - Permanent action with confirmation warning

## Security Notes

- Passwords are hashed using SHA256 before storage
- The Excel file should be kept secure in production environments
- Consider using a proper database (SQLite, PostgreSQL, etc.) for production use

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file in your project root with:

```bash
OPENAI_API_KEY=your_openai_api_key_here
GMAIL_APP_PASSWORD=your_gmail_app_password_here
```

**Or set manually:**

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
$env:GMAIL_APP_PASSWORD="your_app_password_here"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=your_api_key_here
set GMAIL_APP_PASSWORD=your_app_password_here
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your_api_key_here"
export GMAIL_APP_PASSWORD="your_app_password_here"
```

**Note**: To get Gmail App Password, see [GMAIL_SETUP_GUIDE.md](GMAIL_SETUP_GUIDE.md)

### 3. Populate Database (First Time Setup)
```bash
python populate_db.py
```

### 4. Run the Application
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## File Structure

```
AI_demo/
├── app.py                          # Main Streamlit HR Portal application
├── generate_offer_letter.py        # AI-powered offer letter generator
├── send_email_agent.py             # Gmail SMTP email sending agent
├── populate_db.py                  # Database population script
├── manage_employees.py             # Add/delete employee management functions
├── view_offers.py                  # Command-line tool to view offers
├── requirements.txt                # Python dependencies
├── template.docx                   # Offer letter template
├── employees.db                    # SQLite database with employee data
├── offered_employees.db            # SQLite database tracking sent offers
├── employees.xlsx                  # Source employee data
├── hr_credentials.xlsx             # HR user credentials (created automatically)
├── offer_letters/                  # Generated PDFs (created automatically)
├── .env                            # Environment variables (OPENAI_API_KEY, GMAIL_APP_PASSWORD)
├── README.md                       # This file
├── PROJECT_DOCUMENTATION.md        # Complete technical documentation
├── OFFER_LETTER_GUIDE.md          # Detailed offer letter guide
└── GMAIL_SETUP_GUIDE.md           # Gmail SMTP setup guide
```

## Requirements

- Python 3.7+
- Streamlit >= 1.31.0
- Pandas >= 2.2.0
- OpenPyXL >= 3.1.2
- CrewAI >= 0.1.0
- python-docx >= 0.8.11
- ReportLab >= 4.0.0
- OpenAI >= 1.0.0
- OpenAI API Key
- Gmail App Password (for email functionality)

## Viewing Offers (Command Line)

You can also view sent offers from the command line:

```bash
# View all offers
python view_offers.py view

# Update offer status
python view_offers.py update EMP001 Accepted
```

## Additional Documentation

- **[PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)** - **Complete technical documentation** covering architecture, modules, API integrations, workflows, and data flow
- **[OFFER_LETTER_GUIDE.md](OFFER_LETTER_GUIDE.md)** - Comprehensive guide for the AI-powered offer letter generation system
- **[GMAIL_SETUP_GUIDE.md](GMAIL_SETUP_GUIDE.md)** - Step-by-step guide for setting up Gmail SMTP with App Passwords

