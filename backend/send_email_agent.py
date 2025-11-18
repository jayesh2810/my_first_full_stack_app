import os
import smtplib
import sqlite3
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from crewai import Agent, Task, Crew, LLM
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database file for tracking offer letters
OFFER_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")

def create_offers_database():
    """Create SQLite database for tracking offered employees"""
    conn = sqlite3.connect(OFFER_DB_FILE)
    cursor = conn.cursor()
    
    # Create offered_employees table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS offered_employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            position TEXT NOT NULL,
            department TEXT NOT NULL,
            offer_sent_date TIMESTAMP NOT NULL,
            offer_deadline TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Sent',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    return conn

def record_offer_sent(employee_data, deadline_date):
    """Record offer letter sent to database"""
    try:
        conn = create_offers_database()
        cursor = conn.cursor()
        
        # Check if employee already has an offer
        cursor.execute('SELECT id, status FROM offered_employees WHERE employee_id = ?', 
                      (employee_data['employee_id'],))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing record
            cursor.execute('''
                UPDATE offered_employees 
                SET offer_sent_date = ?, 
                    offer_deadline = ?, 
                    status = 'Sent'
                WHERE employee_id = ?
            ''', (datetime.now(), deadline_date, employee_data['employee_id']))
        else:
            # Insert new record
            cursor.execute('''
                INSERT INTO offered_employees 
                (employee_id, name, email, position, department, offer_sent_date, offer_deadline, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Sent')
            ''', (
                employee_data['employee_id'],
                employee_data['name'],
                employee_data['email'],
                employee_data['position'],
                employee_data['department'],
                datetime.now(),
                deadline_date
            ))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error recording offer: {e}")
        return False

def generate_email_body_with_agent(employee_data, offer_letter_text, hr_email="HR Team"):
    """Use CrewAI agent to generate personalized email body"""
    
    # Initialize LLM with gpt-4o-mini
    llm = LLM(model="gpt-4o-mini")
    
    # Create the Email Composition Agent
    email_agent = Agent(
        role="Professional HR Email Specialist",
        goal="Create professional, warm, and engaging email messages that effectively communicate offer letter details while maintaining enthusiasm and professionalism.",
        backstory="""You are an experienced HR communication specialist with over 10 years in crafting professional correspondence. 
        You excel at writing emails that are both formal and friendly, ensuring important details are conveyed clearly while 
        maintaining a positive tone. You understand the importance of first impressions and how to create excitement about 
        new opportunities. Your emails are known for being concise yet warm, comprehensive yet easy to read, and always 
        professional.""",
        llm=llm,
        verbose=True
    )
    
    # Create the email composition task
    email_task = Task(
        description=f"""Create a professional email message to accompany an employment offer letter with the following information:
        
        **Recipient Information:**
        - Name: {employee_data['name']}
        - Employee ID: {employee_data['employee_id']}
        - Position: {employee_data['position']}
        - Department: {employee_data['department']}
        - Experience: {employee_data['experience_years']} years
        
        **Offer Letter Context:**
        An offer letter has been prepared and will be attached to this email. The offer is for the position mentioned above.
        
        Your task is to:
        1. Write a professional yet warm email subject line
        2. Create a welcoming email body that:
           - Greets the candidate by name
           - Expresses excitement about their joining the team
           - Mentions that the offer letter is attached
           - Highlights why they are valued (based on their experience and skills)
           - Maintains professional tone while being enthusiastic
           - Keeps the message concise but meaningful
           - Ends with a professional closing and signature from the HR team
        
        **Important Instructions:**
        - Do NOT include placeholders like [Your Name], [Your Job Title], [Your Company], or [Your Contact Information]
        - Simply end with "Best regards," or "Warmest regards," followed by the HR email: {hr_email}
        - The email body should be clean and professional with no placeholders
        
        Return ONLY the email content in the following format:
        
        SUBJECT: [your subject line]
        
        [blank line]
        
        BODY: [your email body WITHOUT any placeholders]
        
        Do not include any explanations or meta-commentary - just the email content.""",
        agent=email_agent,
        expected_output="Professional email message with subject and body for offer letter"
    )
    
    # Create and run the crew
    crew = Crew(
        agents=[email_agent],
        tasks=[email_task],
        verbose=True
    )
    
    # Execute the task
    result = crew.kickoff()
    
    # Extract the generated email from the result
    if hasattr(result, 'tasks_output'):
        generated_email = result.tasks_output[0].raw
    else:
        generated_email = str(result)
    
    return generated_email

def parse_email_content(email_content):
    """Parse the AI-generated email content into subject and body"""
    lines = email_content.strip().split('\n')
    
    subject = ""
    body_lines = []
    
    in_body = False
    for line in lines:
        line_stripped = line.strip()
        
        if line_stripped.startswith("SUBJECT:"):
            subject = line_stripped.replace("SUBJECT:", "").strip()
        elif line_stripped == "BODY:" or in_body:
            if line_stripped == "BODY:":
                in_body = True
            else:
                body_lines.append(line)
    
    body = '\n'.join(body_lines).strip()
    
    # Fallback if parsing fails
    if not subject:
        subject = "Offer of Employment - TechNova Solutions"
    if not body:
        body = email_content
    
    return subject, body

def send_offer_letter_email(hr_email, employee_email, employee_data, pdf_file_path, offer_letter_text, deadline):
    """Send offer letter via SMTP using CrewAI agent"""
    
    try:
        # Generate personalized email using CrewAI agent
        print("🤖 Generating personalized email with AI agent...")
        email_content = generate_email_body_with_agent(employee_data, offer_letter_text, hr_email)
        
        # Parse email content
        subject, body = parse_email_content(email_content)
        print(f"✓ Email generated successfully")
        print(f"  Subject: {subject}")
        
        # Clean body - remove SUBJECT line if it appears in body
        body_lines = body.split('\n')
        cleaned_body_lines = []
        for line in body_lines:
            line_stripped = line.strip()
            # Skip lines that start with SUBJECT: or just "SUBJECT:"
            if line_stripped.startswith("SUBJECT:"):
                continue
            cleaned_body_lines.append(line)
        body = '\n'.join(cleaned_body_lines).strip()
        
        # Get Gmail credentials from environment variables
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")
        if not gmail_password:
            raise ValueError(
                "GMAIL_APP_PASSWORD not set. Please set it in your .env file. "
                "You need to create an app password in your Google Account settings."
            )
        
        # Create MIME message
        message = MIMEMultipart()
        message['From'] = hr_email
        message['To'] = employee_email
        message['Subject'] = subject
        
        # Add body to email
        message.attach(MIMEText(body, 'plain'))
        
        # Add PDF attachment
        if pdf_file_path and os.path.exists(pdf_file_path):
            with open(pdf_file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            
            filename = os.path.basename(pdf_file_path)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            
            message.attach(part)
        
        # Send email via Gmail SMTP
        print(f"\n📬 Sending email to {employee_email}...")
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(hr_email, gmail_password)
            server.send_message(message)
        
        # Record offer letter sent to database
        print("\n💾 Recording offer letter in database...")
        record_offer_sent(employee_data, deadline)
        print("✓ Offer letter recorded successfully!")
        
        print(f"✅ Offer letter email sent successfully!")
        return True, "Email sent successfully!"
        
    except ValueError as e:
        error_msg = f"Configuration error: {str(e)}"
        print(f"❌ {error_msg}")
        return False, error_msg
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"Gmail authentication failed: {str(e)}"
        print(f"❌ {error_msg}")
        return False, error_msg
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        print(f"❌ {error_msg}")
        return False, error_msg

def main():
    """Main function for testing"""
    print("="*70)
    print("EMAIL AGENT - OFFER LETTER SENDER")
    print("="*70)
    
    print("\nThis script provides functions for sending offer letters via Gmail SMTP.")
    print("Main functions:")
    print("- send_offer_letter_email()")
    print("- generate_email_body_with_agent()")
    print("\nSetup: Add GMAIL_APP_PASSWORD to .env file")

if __name__ == "__main__":
    main()
