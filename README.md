# HR Portal - Streamlit App

A comprehensive HR management system built with Streamlit featuring authentication, employee management, and AI-powered offer letter generation.

## Project Structure

```
AI_demo_copy/
├── backend/                    # Backend Python modules
│   ├── generate_offer_letter.py    # AI-powered offer letter generator
│   ├── send_email_agent.py         # Gmail SMTP email sending agent
│   ├── manage_employees.py         # Add/delete employee management functions
│   ├── populate_db.py               # Database population script
│   ├── query_offers_agent.py       # AI agent for querying offers database
│   ├── app_guide_agent.py          # AI agent for app guidance
│   ├── convert_to_docx.py          # Document conversion utilities
│   └── view_offers.py               # Command-line tool to view offers
│
├── frontend/                   # Frontend Streamlit UI
│   ├── app.py                      # Main Streamlit HR Portal application
│   ├── app_guide_ui.py             # App guide UI component
│   └── query_offers_ui.py          # Query offers UI component
│
├── data/                       # Data files and databases
│   ├── employees.db                # SQLite database with employee data
│   ├── offered_employees.db        # SQLite database tracking sent offers
│   ├── employees.xlsx              # Source employee data
│   ├── hr_credentials.xlsx         # HR user credentials (created automatically)
│   └── offer_letters/              # Generated PDFs (created automatically)
│
├── docs/                       # Documentation
│   ├── README.md                   # Detailed project documentation
│   ├── PROJECT_DOCUMENTATION.md    # Complete technical documentation
│   └── OFFER_LETTER_GUIDE.md      # Detailed offer letter guide
│
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
└── .env                        # Environment variables (OPENAI_API_KEY, GMAIL_APP_PASSWORD)
```

## Features

### 🔐 Authentication
- **Login**: HR personnel can login using email ID and password
- **Sign Up**: New HR users can register with Name, Email, and Password
- **Secure Storage**: Credentials are stored in an Excel file (`data/hr_credentials.xlsx`)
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
- **Centralized Database**: All sent offers are stored in `data/offered_employees.db`
- **Status Management**: Track offers as Sent, Accepted, Declined, or Expired
- **View History**: Complete history of all offer letters sent
- **Update Status**: Easily update offer status from the UI
- **Statistics Dashboard**: Quick overview of total, pending, and accepted offers

## Installation

1. Create a virtual environment (optional but recommended):
```bash
python -m venv demo
demo\Scripts\activate  # On Windows
source demo/bin/activate  # On Linux/Mac
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit app:
```bash
streamlit run frontend/app.py
```

The app will open in your browser at `http://localhost:8501`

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

### 3. Populate Database (First Time Setup)
```bash
python backend/populate_db.py
```

### 4. Run the Application
```bash
streamlit run frontend/app.py
```

The app will open in your browser at `http://localhost:8501`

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
python backend/view_offers.py view

# Update offer status
python backend/view_offers.py update EMP001 Accepted
```

## Additional Documentation

- **[docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md)** - **Complete technical documentation** covering architecture, modules, API integrations, workflows, and data flow
- **[docs/OFFER_LETTER_GUIDE.md](docs/OFFER_LETTER_GUIDE.md)** - Comprehensive guide for the AI-powered offer letter generation system

