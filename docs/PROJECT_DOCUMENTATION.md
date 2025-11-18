# HR Portal - Complete Project Documentation

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture & System Design](#architecture--system-design)
3. [Technology Stack](#technology-stack)
4. [Database Schema](#database-schema)
5. [Core Modules & Scripts](#core-modules--scripts)
6. [API Integrations](#api-integrations)
7. [Workflow Diagrams](#workflow-diagrams)
8. [Request Handling](#request-handling)
9. [Data Flow](#data-flow)
10. [Setup & Deployment](#setup--deployment)

---

## Project Overview

The **HR Portal** is a comprehensive Human Resources Management System built with Streamlit that automates the process of managing employees, generating personalized offer letters using AI, and tracking offer letter submissions. The system combines multiple technologies including Streamlit for the web interface, SQLite for data storage, CrewAI for AI-powered content generation, and Gmail SMTP for automated email distribution.

### Key Features

- **User Authentication**: Secure HR login/signup with SHA256 password hashing
- **Employee Management**: Add, delete, search, and browse employee records
- **AI-Powered Offer Letters**: Generate personalized offer letters using OpenAI's GPT-4o-mini
- **Automated Email Sending**: Compose and send professional emails with PDF attachments
- **Offer Tracking**: Track all sent offers with status management (Sent/Accepted/Declined/Expired)
- **Database Management**: Dual-database architecture for employees and offer tracking
- **AI-Powered Offer Queries**: Natural language queries to get insights from offer letters database
- **Interactive App Guide**: AI assistant to help users navigate and use the application features

---

## Architecture & System Design

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          HR Portal App                           │
│                       (Streamlit Interface)                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ├──────────────────────────────────┐
                              │                                  │
                    ┌─────────▼──────────┐           ┌──────────▼────────┐
                    │   app.py (Main)    │           │  Authentication   │
                    │                    │           │  (Credentials)    │
                    │  - Login/Signup    │           │  (Excel Storage)  │
                    │  - Navigation      │           └───────────────────┘
                    │  - UI Components   │
                    └────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼────────┐   ┌────────▼────────┐  ┌────────▼────────┐
│ generate_offer │   │ manage_employees│  │ send_email_     │
│ _letter.py     │   │ .py             │  │ agent.py        │
│                │   │                 │  │                 │
│ - AI Agent     │   │ - Add Employee  │  │ - Email Agent   │
│ - PDF Export   │   │ - Delete Emp.   │  │ - SMTP Send     │
│ - Template     │   │ - DB Functions  │  │ - Track Offers  │
└────────────────┘   └─────────────────┘  └─────────────────┘
        │                     │                     │
┌───────▼────────┐   ┌────────▼────────┐
│ query_offers_  │   │ app_guide_      │
│ agent.py       │   │ agent.py        │
│                │   │                 │
│ - Query Agent  │   │ - Guide Agent   │
│ - DB Analysis  │   │ - Help System   │
└────────────────┘   └─────────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                  ┌───────────▼───────────┐
                  │   SQLite Databases    │
                  │                       │
                  │  - employees.db       │
                  │  - offered_employees  │
                  │    .db                │
                  └───────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼────────┐   ┌────────▼────────┐  ┌────────▼────────┐
│   OpenAI API   │   │  Gmail SMTP     │  │  populate_db.py │
│  (GPT-4o-mini) │   │  Server         │  │  (Setup)        │
└────────────────┘   └─────────────────┘  └─────────────────┘
```

### Component Interaction

1. **User Interface Layer**: Streamlit app provides web-based UI
2. **Application Logic Layer**: Python modules handle business logic
3. **Data Access Layer**: SQLite databases store persistent data
4. **External Services Layer**: OpenAI API and Gmail SMTP for AI and email

---

## Technology Stack

### Frontend & Framework
- **Streamlit** (v1.31.0+): Web application framework for Python
  - UI components: Forms, buttons, tables, date pickers
  - Session state management for user context
  - Multi-page navigation with radio buttons

### Data Management
- **SQLite3**: Embedded relational database
  - Lightweight, file-based, no server required
  - ACID-compliant for data integrity
- **Pandas** (v2.2.0+): Data manipulation and analysis
  - DataFrame operations for Excel and database interactions
- **OpenPyXL** (v3.1.2+): Excel file handling
  - Read/write `.xlsx` files for HR credentials

### AI & Automation
- **CrewAI** (v0.1.0+): AI agent orchestration framework
  - Agent-based AI workflow management
  - Task delegation and execution
- **OpenAI** (v1.0.0+): Language model API
  - GPT-4o-mini model for content generation
  - Natural language understanding and generation

### Email & Communication
- **smtplib**: Python's built-in SMTP library
  - Gmail SMTP server integration (smtp.gmail.com:587)
  - TLS encryption for secure email transmission
- **email.mime**: MIME message construction
  - Text and multipart email formatting
  - PDF attachment handling with base64 encoding

### Document Processing
- **ReportLab** (v4.0.0+): PDF generation
  - Professional document layout and styling
  - Page formatting and content placement
- **python-docx** (v0.8.11+): Word document handling
  - Template reading and processing

### Security & Configuration
- **hashlib**: SHA256 password hashing
- **python-dotenv** (v1.0.0+): Environment variable management
  - Secure API key storage in `.env` files

---

## Database Schema

### Database 1: employees.db

**Table: employees**

| Column            | Type          | Constraints           | Description                      |
|-------------------|---------------|-----------------------|----------------------------------|
| id                | INTEGER       | PRIMARY KEY, AUTO     | Auto-incrementing unique ID      |
| name              | TEXT          | NOT NULL              | Full name of employee            |
| employee_id       | TEXT          | NOT NULL, UNIQUE      | Employee unique identifier       |
| email             | TEXT          | NOT NULL              | Employee email address           |
| phone             | TEXT          | NULL                  | Phone number                     |
| position          | TEXT          | NULL                  | Job position/title               |
| department        | TEXT          | NULL                  | Department name                  |
| experience_years  | INTEGER       | NULL                  | Years of professional experience |
| skills            | TEXT          | NULL                  | Skills and competencies          |
| created_at        | TIMESTAMP     | DEFAULT CURRENT_TIME  | Record creation timestamp        |

**Use Cases:**
- Store all employee information
- Employee search and selection
- Reference data for offer letter generation
- Employee management (add/delete)

### Database 2: offered_employees.db

**Table: offered_employees**

| Column            | Type          | Constraints           | Description                           |
|-------------------|---------------|-----------------------|---------------------------------------|
| id                | INTEGER       | PRIMARY KEY, AUTO     | Auto-incrementing unique ID           |
| employee_id       | TEXT          | NOT NULL, UNIQUE      | Employee identifier (FK reference)    |
| name              | TEXT          | NOT NULL              | Employee name                         |
| email             | TEXT          | NOT NULL              | Employee email                        |
| position          | TEXT          | NOT NULL              | Job position                          |
| department        | TEXT          | NOT NULL              | Department                            |
| offer_sent_date   | TIMESTAMP     | NOT NULL              | When offer was sent                   |
| offer_deadline    | TEXT          | NOT NULL              | Response deadline                     |
| status            | TEXT          | NOT NULL, DEFAULT 'Sent' | Offer status (Sent/Accepted/Declined/Expired) |
| created_at        | TIMESTAMP     | DEFAULT CURRENT_TIME  | Record creation timestamp             |

**Use Cases:**
- Track all sent offer letters
- Monitor offer acceptance rates
- Status management and updates
- Historical offer data analysis

### Database 3: hr_credentials.xlsx

**Excel File: hr_credentials**

| Column    | Type    | Description                    |
|-----------|---------|--------------------------------|
| Name      | Text    | HR person's full name          |
| Email     | Text    | HR login email                 |
| Password  | Text    | SHA256 hashed password         |

**Use Cases:**
- User authentication
- Login validation
- User registration

---

## Core Modules & Scripts

### 1. app.py - Main Application

**Purpose**: Central Streamlit application orchestrating all features

**Key Functions**:

#### Authentication Functions

**`hash_password(password: str) -> str`**
- Input: Plain text password
- Process: SHA256 hashing via hashlib
- Output: Hashed password string
- Purpose: Secure password storage

**`load_credentials() -> pd.DataFrame`**
- Reads `hr_credentials.xlsx` using pandas
- Returns DataFrame with HR credentials
- Creates empty DataFrame if file doesn't exist
- Purpose: Retrieve stored user credentials

**`save_credentials(df: pd.DataFrame) -> bool`**
- Writes DataFrame to Excel file
- Returns success/failure status
- Purpose: Persist new user registrations

**`authenticate(email: str, password: str) -> tuple`**
- Validates user credentials
- Returns (username, True) on success, (None, False) on failure
- Purpose: User login verification

**`signup(name: str, email: str, password: str) -> tuple`**
- Registers new HR user
- Checks for duplicate emails
- Returns (success, message)
- Purpose: New user registration

#### Employee Management Functions

**`load_all_employees() -> pd.DataFrame`**
- Queries all employees from `employees.db`
- Returns pandas DataFrame
- Handles database errors gracefully
- Purpose: Display employee list

**`search_employees(search_term: str) -> pd.DataFrame`**
- SQL LIKE queries across name, ID, department, position
- Returns filtered results
- Purpose: Employee search functionality

#### Main Application Logic

**`main()` - Streamlit Entry Point**
- Initializes session state variables
- Manages authentication flow
- Handles navigation between pages:
  - Generate Offer Letters
  - View Sent Offers
  - Manage Employees
  - Ask About Offers
- Renders login/signup forms for unauthenticated users
- Renders floating help guide on all authenticated pages

**Key Session State Variables**:
- `authenticated`: Login status
- `user_name`: HR person's name
- `hr_email`: HR email for sending offers
- `selected_employee_id`: Currently selected employee
- `offer_letter_generated`: Generation status
- `pdf_file_path`: Generated PDF location
- `offer_letter_text`: Generated letter content
- `deadline`: Offer response deadline

**UI Components**:
- Navigation radio buttons
- Employee search and selection
- Offer letter generation form
- PDF download button
- Email send button
- Employee management tabs

---

### 2. generate_offer_letter.py - AI Offer Letter Generator

**Purpose**: Generate personalized offer letters using CrewAI and OpenAI

**Key Functions**:

**`fetch_employee_data(employee_id: str) -> dict`**
- Queries `employees.db` for employee details
- Returns dictionary with all employee fields
- Handles missing employee gracefully
- Purpose: Retrieve employee data for personalization

**`generate_offer_letter_with_agent(employee_data: dict, additional_info: dict) -> str`**
- **AI Agent Setup**:
  - LLM: GPT-4o-mini via CrewAI
  - Role: "HR Offer Letter Specialist"
  - Goal: Create professional, personalized letters
  - Backstory: 15 years HR experience

- **Task Description**:
  - Includes template structure
  - Employee information (name, position, experience, skills)
  - Additional info (dates, manager, deadline)
  - Explicit instructions to use exact dates provided
  - Enhancement guidelines for personalization

- **Execution**:
  - Creates CrewAI Crew with agent and task
  - Executes `crew.kickoff()`
  - Extracts generated letter from result
  - Returns complete letter text

**`save_to_pdf(generated_letter: str, employee_id: str, name: str) -> str`**
- Creates PDF using ReportLab
- Output directory: `offer_letters/`
- Filename: `Offer_Letter_{employee_id}_{name}.pdf`
- Styling: Professional letter format
- Returns file path
- Purpose: Persist offer letter as PDF

**Template Content**:
- Embedded as string constant
- Includes company info, placeholders
- Structure: Header → Date → Subject → Body → Closing → Signature

---

### 3. send_email_agent.py - Email Automation & Tracking

**Purpose**: Send professional emails and track offer submissions

**Key Functions**:

**`create_offers_database() -> sqlite3.Connection`**
- Creates `offered_employees.db` if doesn't exist
- Defines table schema
- Returns database connection
- Purpose: Initialize tracking database

**`record_offer_sent(employee_data: dict, deadline_date: str) -> bool`**
- Checks if employee already has offer
- Updates existing or inserts new record
- Sets status to 'Sent'
- Returns success/failure
- Purpose: Log offer submission

**`generate_email_body_with_agent(employee_data: dict, offer_letter_text: str, hr_email: str) -> str`**
- **AI Agent Setup**:
  - LLM: GPT-4o-mini
  - Role: "Professional HR Email Specialist"
  - Goal: Create warm, professional emails
  - Backstory: 10 years communication experience

- **Task Description**:
  - Includes employee information
  - Context: Offer letter prepared
  - Email composition guidelines
  - No placeholder instructions
  - Signature format with HR email

- **Return Format**:
  ```
  SUBJECT: [subject line]
  
  BODY: [email body]
  ```

**`parse_email_content(email_content: str) -> tuple`**
- Parses AI-generated email
- Extracts subject and body
- Handles different formats
- Returns (subject, body)
- Purpose: Separate email components

**`send_offer_letter_email(hr_email, employee_email, employee_data, pdf_file_path, offer_letter_text, deadline) -> tuple`**
- **Email Generation**:
  - Calls `generate_email_body_with_agent()`
  - Parses subject and body
  - Cleans body of duplicate SUBJECT lines

- **SMTP Setup**:
  - Loads Gmail App Password from `.env`
  - Connects to smtp.gmail.com:587
  - Starts TLS encryption

- **Message Construction**:
  - Creates MIMEMultipart message
  - Sets From, To, Subject
  - Attaches email body
  - Adds PDF as attachment with base64 encoding

- **Email Sending**:
  - Authenticates with Gmail credentials
  - Sends message
  - Records offer in database

- **Return**:
  - Returns (success: bool, message: str)

**Error Handling**:
- Configuration errors (missing GMAIL_APP_PASSWORD)
- SMTP authentication errors
- Database errors
- General exception handling

---

### 4. manage_employees.py - Employee CRUD Operations

**Purpose**: Add and delete employees from database

**Key Functions**:

**`create_database_if_not_exists() -> sqlite3.Connection`**
- Creates `employees.db` if missing
- Defines table schema
- Returns connection
- Purpose: Database initialization

**`add_employee(name, employee_id, email, phone, position, department, experience_years, skills) -> tuple`**
- Validates employee_id uniqueness
- Prepares data for insertion
- Inserts new employee record
- Returns (success: bool, message: str)
- Handles duplicate IDs

**`delete_employee(employee_id: str) -> tuple`**
- Verifies employee existence
- Displays employee name for confirmation
- Deletes record from database
- Returns (success: bool, message: str)
- Handles not found errors

**`get_employee_by_id(employee_id: str) -> dict`**
- Retrieves employee by ID
- Returns complete employee data dictionary
- Returns None if not found
- Purpose: Employee data lookup

---

### 5. populate_db.py - Initial Database Setup

**Purpose**: Initial database population from Excel

**Key Functions**:

**`create_database() -> sqlite3.Connection`**
- Creates `employees.db` table
- Prints confirmation
- Returns connection

**`populate_database_from_excel(conn: sqlite3.Connection) -> bool`**
- Reads `employees.xlsx`
- Cleans column names
- Handles missing 'phone' column
- Inserts each row into database
- Skips duplicates
- Prints progress and statistics
- Returns success/failure

**Use Case**: Initial setup when migrating from Excel to database

---

### 6. view_offers.py - Command-Line Offer Viewer

**Purpose**: View and manage offers from command line

**Key Functions**:

**`view_all_offers()`**
- Queries all offers from database
- Displays formatted table
- Shows statistics (total, sent, accepted)
- Handles empty database

**`update_offer_status(employee_id: str, new_status: str) -> bool`**
- Updates offer status
- Validates status values
- Returns success/failure

**`main()`**
- Command-line interface
- Supports:
  - `python view_offers.py view` - Display all offers
  - `python view_offers.py update <id> <status>` - Update status
- Interactive mode if no arguments

---

### 7. query_offers_agent.py - AI Offer Database Query Agent

**Purpose**: Enable natural language queries about offer letters database

**Key Functions**:

**`load_offers_database() -> str`**
- Connects to `offered_employees.db`
- Queries all offer records
- Formats data with statistics:
  - Total record count
  - Status breakdown (Sent, Accepted, Declined, Expired)
  - Department breakdown
  - Complete record details
- Returns formatted string for AI agent context
- Handles empty database and missing tables

**`query_offers_with_agent(user_query: str) -> str`**
- **AI Agent Setup**:
  - LLM: GPT-4o-mini via CrewAI
  - Role: "HR Data Analytics Specialist"
  - Goal: Analyze and answer questions about offer data
  - Backstory: 10 years HR data analysis experience

- **Task Description**:
  - Includes complete database content as context
  - User's natural language question
  - Instructions for analysis, filtering, calculations
  - Guidelines for professional, accurate responses

- **Execution**:
  - Creates CrewAI Crew with agent and task
  - Executes `crew.kickoff()`
  - Extracts generated response
  - Returns answer to user's question

**Use Cases**:
- "How many offers have been sent?"
- "List all pending offers"
- "Which department has the most offers?"
- "Show me all accepted offers"
- "What is the status of employee EMP0001?"
- Statistical analysis and filtering

---

### 8. query_offers_ui.py - Offer Query User Interface

**Purpose**: Streamlit UI for querying offer letters database

**Key Functions**:

**`render_query_offers_page()`**
- Renders complete "Ask About Offers" page
- **Features**:
  - Chat interface for questions
  - Conversation history with expandable Q&A
  - Clear history functionality
  - OpenAI API key validation
  - Loading spinners and error handling

- **Session State Management**:
  - `offer_query_history`: List of (query, response) tuples
  - Persists during session

- **User Interaction Flow**:
  1. User enters question in text area
  2. Clicks "Ask AI" button
  3. Agent processes query with database context
  4. Response displayed and stored in history
  5. History shown with expandable items

**Integration**: Called from `app.py` when "Ask About Offers" page is selected

---

### 9. app_guide_agent.py - Application Guide & Help Agent

**Purpose**: Provide AI-powered guidance on using the HR Portal application

**Key Functions**:

**`get_app_guidance_with_agent(user_query: str, current_page: str = None) -> str`**
- **AI Agent Setup**:
  - LLM: GPT-4o-mini via CrewAI
  - Role: "HR Portal Application Guide and Support Specialist"
  - Goal: Provide clear, helpful guidance on app usage
  - Backstory: Expert application support specialist

- **Application Information Included**:
  - Complete feature descriptions
  - Step-by-step workflows
  - Page-specific instructions
  - Navigation guidance
  - Requirements and setup info

- **Context Awareness**:
  - Receives current page name
  - Provides page-specific help
  - References actual button names and features

- **Task Description**:
  - Includes comprehensive app information
  - User's question about app usage
  - Instructions for providing step-by-step guidance
  - Emphasis on clarity and specificity

**Use Cases**:
- "How do I generate an offer letter?"
- "What is this page for?"
- "How do I send an email?"
- "How do I add a new employee?"
- Troubleshooting and feature explanations

---

### 10. app_guide_ui.py - Floating Help Guide Widget

**Purpose**: Floating sidebar widget for application guidance

**Key Functions**:

**`render_floating_guide(current_page: str = None)`**
- Renders floating help widget in sidebar
- **Features**:
  - Toggle button ("Help & Guide") to open/close
  - Quick help buttons for common questions:
    - "How to generate offer?"
    - "How to send email?"
    - "How to add employee?"
    - "What is this page?" (context-aware)
  - Text input for custom questions
  - Conversation history (last 3 questions)
  - Clear history button
  - OpenAI API key validation

- **Session State Management**:
  - `guide_open`: Boolean for widget visibility
  - `guide_history`: List of (query, response) tuples
  - `guide_query`: Quick help button queries
  - `ask_guide`: Flag for quick help triggers

- **Availability**: 
  - Renders on all authenticated pages
  - Context-aware based on current page
  - Always accessible in sidebar

**Integration**: Called from `app.py` sidebar on all authenticated pages

---

## API Integrations

### 1. OpenAI API

**Purpose**: AI-powered content generation

**Endpoint**: OpenAI GPT-4o-mini via CrewAI

**Authentication**:
- API Key from environment variable: `OPENAI_API_KEY`
- Loaded via `python-dotenv`

**Usage**:
1. **Offer Letter Generation**:
   - Agent: HR Offer Letter Specialist
   - Model: gpt-4o-mini
   - Input: Employee data + template + instructions
   - Output: Personalized offer letter text

2. **Email Composition**:
   - Agent: Professional HR Email Specialist
   - Model: gpt-4o-mini
   - Input: Employee data + offer context
   - Output: Professional email content

3. **Database Query & Analysis**:
   - Agent: HR Data Analytics Specialist
   - Model: gpt-4o-mini
   - Input: Database content + user question
   - Output: Insights, statistics, filtered data

4. **Application Guidance**:
   - Agent: HR Portal Application Guide and Support Specialist
   - Model: gpt-4o-mini
   - Input: App information + user question + current page
   - Output: Step-by-step instructions and help

**Integration Points**:
- `generate_offer_letter.py`: Letter generation
- `send_email_agent.py`: Email composition
- `query_offers_agent.py`: Database queries
- `app_guide_agent.py`: Application guidance

**Features**:
- Natural language understanding
- Context-aware generation
- Personalized content creation
- Tone and style adaptation
- Data analysis and insights
- Contextual help and guidance

### 2. Gmail SMTP Server

**Purpose**: Send emails with attachments

**Server Details**:
- Host: `smtp.gmail.com`
- Port: `587`
- Protocol: SMTP with STARTTLS
- Authentication: Gmail App Password

**Authentication**:
- Credential: App Password from environment
- Variable: `GMAIL_APP_PASSWORD`
- Format: 16-character generated password

**Usage Flow**:
1. Load Gmail App Password from `.env`
2. Connect to SMTP server
3. Start TLS encryption
4. Authenticate with credentials
5. Construct MIME message
6. Attach PDF offer letter
7. Send email
8. Close connection

**Security**:
- TLS encryption for data in transit
- App Password (not regular password)
- No OAuth complexity

**Integration Point**: `send_email_agent.py`

---

## Workflow Diagrams

### 1. User Authentication Workflow

```
User Opens App
      │
      ▼
┌─────────────────┐
│  Check Session  │
│  State: Auth?   │
└────────┬────────┘
         │
    ┌────┴────┐
    │ No      │ Yes
    ▼         ▼
┌─────────┐ ┌──────────────┐
│  Login  │ │  Show Main   │
│  /Signup│ │  Dashboard   │
│  Form   │ └──────────────┘
└────┬────┘
     │
Submit Form
     │
     ▼
┌─────────────────┐
│ Validate Creds  │
└────────┬────────┘
         │
    ┌────┴────┐
    │ Valid   │ Invalid
    ▼         ▼
┌─────────┐ ┌─────────┐
│  Set    │ │  Show   │
│  Session│ │  Error  │
│  State  │ └─────────┘
└────┬────┘
     │
     ▼
Display Dashboard
```

### 2. Offer Letter Generation Workflow

```
HR Selects Employee
      │
      ▼
┌─────────────────────┐
│ Enter Details:      │
│ - Start Date        │
│ - Manager           │
└──────────┬──────────┘
           │
           ▼
    Click "Generate"
           │
           ▼
┌─────────────────────┐
│  Validate API Key   │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │ Set         │ Not Set
    ▼             ▼
┌────────┐    ┌────────┐
│Continue│    │  Error │
└───┬────┘    └────────┘
    │
    ▼
┌──────────────────────┐
│ Fetch Employee Data  │
│ from Database        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Calculate Dates:    │
│  - Today = Letter    │
│  - Start + 30 = DL   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  AI Agent: Generate  │
│  Personalized Letter │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Save Letter to PDF   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Display Preview      │
│ + Download Button    │
│ + Send Button        │
└──────────────────────┘
```

### 3. Email Sending Workflow

```
Click "Send Email"
      │
      ▼
┌─────────────────────┐
│  Validate Gmail     │
│  App Password       │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │ Set     │ Not Set
      ▼         ▼
┌────────┐   ┌────────┐
│Continue│   │  Error │
└───┬────┘   └────────┘
    │
    ▼
┌──────────────────────┐
│ AI Agent: Generate   │
│ Email Content        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Parse Subject & Body │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Connect SMTP Server  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Create MIME Message  │
│ - From: HR Email     │
│ - To: Employee       │
│ - Subject            │
│ - Body               │
│ - PDF Attachment     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Send via SMTP       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Record in Database  │
│  (offered_employees) │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Show Success Msg    │
└──────────────────────┘
```

### 4. Employee Management Workflow

```
Navigate to "Manage Employees"
      │
      ▼
┌─────────────────────┐
│  Select Tab:        │
│  - Add Employee     │
│  - Delete Employee  │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │ Add     │ Delete
      ▼         ▼
┌─────────┐ ┌─────────────────────┐
│ Fill    │ │ Load All Employees  │
│ Form    │ └──────────┬──────────┘
└────┬────┘            │
     │                 ▼
Submit│         ┌─────────────────────┐
     │         │  Select from        │
     ▼         │  Dropdown           │
┌─────────────┐ └──────────┬──────────┘
│ Validate    │            │
│ Required    │            ▼
│ Fields      │     ┌─────────────────────┐
└──────┬──────┘     │  Show Details       │
       │            │  + Warning          │
       ▼            └──────────┬──────────┘
┌─────────────┐                │
│  Add to DB  │                ▼
└──────┬──────┘         ┌─────────────────────┐
       │                 │  Confirm Deletion   │
       ▼                 │                     │
┌─────────────┐          └──────────┬──────────┘
│  Show Msg   │                     │
└─────────────┘                     ▼
                            ┌─────────────────────┐
                            │  Delete from DB     │
                            │  + Refresh List     │
                            └─────────────────────┘
```

---

## Request Handling

### 1. Authentication Requests

**Login Request**
- **User Action**: Enters email and password, clicks "Login"
- **Processing**:
  1. Read credentials from Excel
  2. Hash password with SHA256
  3. Match email and hashed password
  4. Set session state variables
  5. Display dashboard
- **Response**: Success message + dashboard OR error message

**Sign Up Request**
- **User Action**: Enters name, email, password, clicks "Sign Up"
- **Processing**:
  1. Load existing credentials
  2. Check for duplicate email
  3. Hash password
  4. Add new record to Excel
  5. Save file
- **Response**: Success message OR error with reason

**Logout Request**
- **User Action**: Clicks "Logout" button
- **Processing**:
  1. Clear session state
  2. Reset authentication flag
  3. Reload app
- **Response**: Login/signup forms displayed

### 2. Employee Management Requests

**Load Employees Request**
- **Trigger**: Page load or search
- **Processing**:
  1. Connect to `employees.db`
  2. Execute SELECT query
  3. Convert to DataFrame
  4. Display in UI
- **Response**: Employee list in selectbox

**Search Employees Request**
- **User Action**: Enters search term
- **Processing**:
  1. Format search term with wildcards
  2. Execute LIKE query on name, ID, dept, position
  3. Return filtered results
- **Response**: Filtered employee list

**Add Employee Request**
- **User Action**: Fills form, clicks "Add Employee"
- **Processing**:
  1. Validate required fields
  2. Check for duplicate employee_id
  3. Insert into database
  4. Commit transaction
- **Response**: Success/error message

**Delete Employee Request**
- **User Action**: Selects employee, confirms deletion
- **Processing**:
  1. Retrieve employee details
  2. Display warning
  3. On confirmation: DELETE from database
  4. Refresh list
- **Response**: Success message + updated list

### 3. Offer Letter Generation Requests

**Generate Request**
- **User Action**: Selects employee, enters details, clicks "Generate"
- **Processing**:
  1. Validate OpenAI API key
  2. Fetch full employee data
  3. Calculate dates (today, deadline = start + 30 days)
  4. Initialize CrewAI agent
  5. Generate letter via OpenAI API
  6. Convert to PDF
  7. Save to `offer_letters/` directory
  8. Store in session state
- **Response**: Preview + download button + send button

**Download PDF Request**
- **User Action**: Clicks "Download Offer Letter PDF"
- **Processing**:
  1. Read PDF from filesystem
  2. Stream to browser
  3. Set filename
- **Response**: PDF file download

### 4. Email Sending Requests

**Send Email Request**
- **User Action**: Clicks "Send Offer Letter via Email"
- **Processing**:
  1. Validate Gmail App Password
  2. Retrieve HR email from session
  3. Get employee email
  4. Initialize CrewAI email agent
  5. Generate email via OpenAI API
  6. Parse subject and body
  7. Connect to SMTP server
  8. Create MIME message
  9. Attach PDF
  10. Send email
  11. Record in tracking database
- **Response**: Success/error message

### 5. Offer Tracking Requests

**View Offers Request**
- **Trigger**: Navigate to "View Sent Offers"
- **Processing**:
  1. Connect to `offered_employees.db`
  2. Query all records
  3. Calculate statistics
  4. Display table
- **Response**: Offers table + statistics

**Update Status Request**
- **User Action**: Selects employee and new status, clicks "Update"
- **Processing**:
  1. Validate status value
  2. Update database record
  3. Commit transaction
  4. Refresh display
- **Response**: Success message + updated table

### 6. Offer Query Requests

**Ask Question Request**
- **User Action**: Enters question, clicks "Ask AI"
- **Processing**:
  1. Validate OpenAI API key
  2. Load complete offer database content
  3. Initialize CrewAI query agent
  4. Send database content + question to agent
  5. Agent analyzes data and generates answer
  6. Store query and response in session history
- **Response**: AI-generated answer + updated history

**Query Types Supported**:
- Statistics queries (counts, percentages)
- Filtering queries (by status, department, etc.)
- Specific employee queries
- Comparative analysis
- Date-based queries

### 7. App Guide Requests

**Quick Help Request**
- **User Action**: Clicks quick help button (e.g., "How to generate offer?")
- **Processing**:
  1. Set predefined query based on button
  2. Initialize CrewAI guide agent
  3. Send app information + query + current page
  4. Agent generates contextual guidance
  5. Store in history
- **Response**: Step-by-step guidance

**Custom Question Request**
- **User Action**: Types question in guide input, clicks "Ask"
- **Processing**:
  1. Validate OpenAI API key
  2. Initialize CrewAI guide agent
  3. Send app information + question + current page
  4. Agent generates help response
  5. Store in history
- **Response**: Contextual help answer

**Features**:
- Context-aware (knows current page)
- Quick help buttons for common questions
- Conversation history
- Clear history functionality

---

## Data Flow

### Employee Data Flow

```
Excel/Manual Input
      │
      ▼
┌─────────────────┐
│  employees.xlsx │  ← Initial Setup
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ populate_db.py  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ employees.db    │  ← Persistent Storage
└────────┬────────┘
         │
    ┌────┼────────────────┐
    │    │                │
    ▼    ▼                ▼
┌────────┐  ┌────────────┐  ┌──────────────────┐
│Search  │  │Manage CRUD │  │Generate Offer    │
│& View  │  │(Add/Delete)│  │Letter (Read)     │
└────────┘  └────────────┘  └──────────────────┘
```

### Offer Letter Generation Flow

```
Employee Selection
      │
      ▼
┌─────────────────┐
│  Employee Data  │
│  from DB        │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│  AI Agent (CrewAI + GPT-4o-mini)        │
│  Input:                                  │
│  - Employee Data                         │
│  - Template                              │
│  - Instructions                          │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│ Generated       │
│ Letter Text     │
└────────┬────────┘
         │
    ┌────┼────┐
    │    │    │
    ▼    ▼    ▼
┌─────┐┌─────┐┌────────────┐
│PDF  ││Display││Store in    │
│File ││Preview││Session     │
└─────┘└─────┘└────────────┘
```

### Email & Tracking Flow

```
Generated Offer Letter
      │
      ▼
┌─────────────────────────────────────────┐
│  AI Agent (Email Specialist)            │
│  Generates Email Content                │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│ Email Content   │
│ (Subject+Body)  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│  SMTP Processing                        │
│  - Create MIME                          │
│  - Attach PDF                           │
│  - Send via Gmail                       │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│  Database Tracking                      │
│  Record in offered_employees.db         │
│  Status: Sent                           │
└─────────────────────────────────────────┘
```

### Offer Query Flow

```
User Asks Question
      │
      ▼
┌─────────────────────┐
│  Validate API Key   │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │ Set     │ Not Set
      ▼         ▼
┌────────┐   ┌────────┐
│Continue│   │  Error │
└───┬────┘   └────────┘
    │
    ▼
┌──────────────────────┐
│ Load Database        │
│ (All Offers)         │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Format Data:         │
│ - Statistics         │
│ - Status Breakdown   │
│ - Department Stats   │
│ - All Records        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ AI Agent: Analyze    │
│ + Generate Answer    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Display Answer       │
│ Store in History     │
└──────────────────────┘
```

### App Guide Flow

```
User Opens Guide
      │
      ▼
┌─────────────────────┐
│  Quick Help Button? │
│  OR Custom Question │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │ Quick   │ Custom
      ▼         ▼
┌─────────┐ ┌─────────────────────┐
│Set Pre- │ │ User Types Question │
│defined  │ └──────────┬──────────┘
│Query    │            │
└────┬────┘            │
     │                 │
     └────────┬────────┘
              │
              ▼
┌──────────────────────┐
│ AI Agent: Generate   │
│ Help Response        │
│ (Context: Current    │
│  Page + App Info)    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Display Answer       │
│ Store in History     │
└──────────────────────┘
```

### Status Update Flow

```
HR Reviews Offers
      │
      ▼
┌─────────────────┐
│  View Table     │
│  (All Offers)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Select Employee│
│  + New Status   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Update Database│
│  SET status = ? │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Refresh Table  │
└─────────────────┘
```

---

## Setup & Deployment

### Prerequisites

**System Requirements**:
- Python 3.7 or higher
- pip (Python package manager)
- Internet connection (for API calls)
- Gmail account with 2-Factor Authentication enabled

**Development Environment**:
- Virtual environment (recommended)
- Code editor/IDE
- Terminal/Command Prompt

### Installation Steps

**Step 1: Clone or Download Project**
```bash
# Navigate to project directory
cd AI_demo
```

**Step 2: Create Virtual Environment (Optional)**
```bash
# Windows
python -m venv demo
demo\Scripts\activate

# Mac/Linux
python3 -m venv demo
source demo/bin/activate
```

**Step 3: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 4: Configure Environment Variables**

Create `.env` file in project root:
```env
OPENAI_API_KEY=sk-your-openai-api-key-here
GMAIL_APP_PASSWORD=your-16-char-app-password
```

**Get OpenAI API Key**:
1. Visit https://platform.openai.com/api-keys
2. Sign up or login
3. Create new API key
4. Copy to `.env` file

**Get Gmail App Password**:
1. Go to https://myaccount.google.com/apppasswords
2. Sign in to Google account
3. Enable 2-Factor Authentication if not enabled
4. Select "Mail" and "Other"
5. Generate 16-character password
6. Copy to `.env` file

**Step 5: Initial Database Setup**

Option A: From Excel file (recommended for initial setup)
```bash
python populate_db.py
```

Option B: Manual entry via UI
- Run app, navigate to "Manage Employees"
- Add employees via form

**Step 6: Run Application**
```bash
streamlit run app.py
```

Application will open at `http://localhost:8501`

### First-Time Usage

1. **Sign Up**: Create HR account with name, email, password
2. **Login**: Use credentials from signup
3. **Explore**: Navigate between tabs to explore features
4. **Generate Offer**: Select employee, generate letter
5. **Send Email**: Configure Gmail and send offer
6. **Track**: View sent offers in tracking dashboard
7. **Query Offers**: Use "Ask About Offers" to get AI-powered insights
8. **Get Help**: Click "Help & Guide" in sidebar for contextual assistance

### Deployment Considerations

**Security**:
- Keep `.env` file secure and never commit to version control
- Use strong Gmail App Passwords
- Regular password rotation
- Database backup strategy

**Scalability**:
- Current SQLite suitable for small-medium organizations
- For large scale, consider PostgreSQL migration
- Add connection pooling for high traffic

**Monitoring**:
- Log API usage for cost tracking
- Monitor email sending quotas
- Database performance monitoring
- Error logging and alerting

**Backup Strategy**:
- Regular SQLite database backups
- Export HR credentials periodically
- Archive generated PDFs
- Track OpenAI API costs

### Troubleshooting

**Common Issues**:

1. **OpenAI API Key Error**
   - Verify key in `.env` file
   - Check key is active at OpenAI dashboard
   - Ensure sufficient API credits

2. **Gmail Authentication Error**
   - Verify App Password is correct
   - Check 2FA is enabled on Gmail
   - Regenerate App Password if needed

3. **Database Not Found**
   - Run `python populate_db.py` for initial setup
   - Check file permissions on database files
   - Verify SQLite3 is installed

4. **PDF Generation Error**
   - Ensure `offer_letters/` directory exists
   - Check write permissions
   - Verify ReportLab installation

5. **Email Not Sending**
   - Test Gmail App Password connectivity
   - Check SMTP port 587 is not blocked
   - Verify recipient email is valid

---

## Summary

This HR Portal represents a complete end-to-end solution for managing employees and automating offer letter workflows. It combines:

- **Modern Web Interface** (Streamlit) for user-friendly interactions
- **AI-Powered Content Generation** (OpenAI GPT-4o-mini via CrewAI) for personalization
- **Robust Data Management** (SQLite databases) for persistence
- **Automated Communication** (Gmail SMTP) for professional email delivery
- **Comprehensive Tracking** for offer management and analytics
- **Intelligent Query System** for natural language database analysis and insights
- **Interactive Help System** with AI-powered guidance and support

The system includes **4 AI agents**:
1. **HR Offer Letter Specialist** - Generates personalized offer letters
2. **Professional HR Email Specialist** - Composes professional email content
3. **HR Data Analytics Specialist** - Analyzes and answers questions about offer data
4. **Application Guide and Support Specialist** - Provides contextual help and guidance

The system is designed to scale from small teams to larger organizations while maintaining simplicity, security, and professional standards throughout the hiring and onboarding process. The integrated AI assistants enhance user experience by providing intelligent automation, data insights, and on-demand help.

