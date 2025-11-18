import os
import sqlite3
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from crewai import Agent, Task, Crew, LLM
import docx
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Load template from template.docx
# template_file = "C:\Users\Jayesh Bhadane\Desktop\AI_demo\template.docx"
template_content = """
TechNova Solutions Inc.
Headquarters: 450 Mission Street, 9th Floor
San Francisco, CA 94105, USA
Phone: (415) 555-0148 | www.technovasolutions.com

Date: [Insert Date]


Subject: Offer of Employment

Dear [Employee Name],

We are excited to offer you the position of [Position Title] in the [Department Name] department at TechNova Solutions Inc., based in our Silicon Valley office. You will be reporting directly to [Reporting Manager’s Name, Title].

Your employment is scheduled to begin on [Start Date].

At TechNova Solutions, we’re building next-generation software and AI-driven platforms that power some of the most innovative companies in the world. We believe your experience and skills will make a significant contribution to our team and company goals.

Your compensation, benefits, and detailed employment terms will be outlined in your formal employment agreement, which you will receive separately.

Please sign and return a copy of this letter by [Response Deadline], e.g., within 5 business days] to confirm your acceptance of this offer.

If you have any questions, please contact our HR team at hr@technovasolutions.com
 or call (415) 555-0175.

Sincerely,
Ritika Johnson
Human Resources Manager
TechNova Solutions Inc.

Acknowledgment and Acceptance

I, [Employee Name], accept the offer of employment for the position of [Position Title] at TechNova Solutions Inc., effective [Start Date].

Signature: ___________________________
Date: ___________________________
"""

nda_content = """
Non-Disclosure Agreement (NDA)
You cannot work for out competitors for a period of [NDA Duration] after leaving TechNova Solutions Inc."""


# Database connection
DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")

def fetch_employee_data(employee_id):
    """Fetch employee data from database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT name, employee_id, email, position, department, experience_years, skills
        FROM employees 
        WHERE employee_id = ?
    ''', (employee_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'name': row[0],
            'employee_id': row[1],
            'email': row[2],
            'position': row[3],
            'department': row[4],
            'experience_years': row[5],
            'skills': row[6]
        }
    return None

def generate_offer_letter_with_agent(employee_data, additional_info):
    """Use CrewAI agent to generate personalized offer letter and NDA (exported to PDF)"""
    
    # NDA duration from additional_info (fallback to '12 months' if not provided)
    nda_duration = additional_info.get('nda_duration', '12 months')
    # Debug/log the NDA duration being used (helps verify value passed from UI)
    try:
        print(f"Using NDA duration: {nda_duration}")
    except Exception:
        pass
    
    # Initialize LLM with gpt-4o-mini
    llm = LLM(model="gpt-4o-mini")
    
    # Create the HR Offer Letter Agent with gpt-4o-mini model
    hr_agent = Agent(
        role="HR Offer Letter Specialist",
        goal="Create professional, personalized, and engaging offer letters and NDAs that reflect the candidate's qualifications and the company's values while maintaining legal compliance.",
        backstory="""You are an experienced HR professional with over 15 years in talent acquisition and employee relations. 
        You excel at crafting offer letters and NDAs that are clear, professional, and legally mindful. You always consider the candidate's background, experience, 
        and the specific role when drafting these documents. Your letters are warm yet professional, comprehensive yet concise, and always tailored to the individual.""",
        llm=llm,
        verbose=True
    )
    
    # Create the personalized offer letter task
    offer_letter_task = Task(
        description=f"""Create a personalized offer letter using the following information:
        
        **Template Structure:**
        {template_content}
        
        **Employee Information:**
        - Name: {employee_data['name']}
        - Employee ID: {employee_data['employee_id']}
        - Email: {employee_data['email']}
        - Position: {employee_data['position']}
        - Department: {employee_data['department']}
        - Experience: {employee_data['experience_years']} years
        - Skills: {employee_data['skills']}
        
        **Additional Information:**
        - Letter Date: {additional_info.get('letter_date', 'TBD')}
        - Start Date: {additional_info.get('start_date', 'TBD')}
        - Reporting Manager: {additional_info.get('reporting_manager', 'TBD')}
        - Response Deadline: {additional_info.get('deadline', 'TBD')}
        
        Your task is to:
        1. Analyze the template and understand the required format and sections.
        2. Personalize the letter using the candidate's background.
        3. Replace all placeholders with the provided values (use the exact dates provided).
        4. Enhance the letter with contextually relevant details that highlight why this candidate is valued.
        5. Maintain a warm, professional tone.
        
        Return ONLY the complete offer letter with all placeholders replaced. Do not include explanations or meta-commentary.""",
        agent=hr_agent,
        expected_output="Complete, personalized offer letter with all placeholders replaced and enhanced with relevant details"
    )
    
    # Create NDA task: generate NDA text using nda_content and replace [NDA Duration] with nda_duration
    nda_task = Task(
        description=f"""Using the NDA template below, replace the placeholder [NDA Duration] with the exact value "{nda_duration}".
        
        NDA TEMPLATE:
        {nda_content}
        
        Your task:
        1. Replace the placeholder [NDA Duration] exactly with: {nda_duration}
        2. Ensure the NDA is phrased professionally and clearly, suitable for printing and signing.
        3. Do not add extra sections beyond the template unless to improve clarity (brief and minimal).
        4. Return ONLY the final NDA text with the placeholder replaced. Do NOT include any explanations or metadata.
        """,
        agent=hr_agent,
        expected_output="Complete NDA text with [NDA Duration] replaced"
    )
    
    # Create and run the crew with both tasks
    crew = Crew(
        agents=[hr_agent],
        tasks=[offer_letter_task, nda_task],
        verbose=True
    )
    
    # Execute the tasks
    result = crew.kickoff()
    
    # Extract outputs
    generated_letter = ""
    nda_text = ""
    if hasattr(result, 'tasks_output') and len(result.tasks_output) >= 1:
        try:
            generated_letter = result.tasks_output[0].raw
        except Exception:
            generated_letter = str(result.tasks_output[0])
        if len(result.tasks_output) > 1:
            try:
                nda_text = result.tasks_output[1].raw
            except Exception:
                nda_text = str(result.tasks_output[1])
    else:
        # Fallback if structure differs
        generated_letter = str(result)
        nda_text = ""
    
    # If NDA text was produced, save it to PDF
    if nda_text:
        try:
            # Local helper to save arbitrary text to PDF with a custom prefix
            def _save_text_to_pdf(text, employee_id, employee_name, prefix="NDA"):
                output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "offer_letters")
                os.makedirs(output_dir, exist_ok=True)
                safe_name = employee_name.replace(" ", "_").replace("/", "-")
                filename = os.path.join(output_dir, f"{prefix}_{employee_id}_{safe_name}.pdf")
                
                doc = SimpleDocTemplate(filename, pagesize=letter)
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=14,
                    textColor='#000000',
                    spaceAfter=12
                )
                normal_style = ParagraphStyle(
                    'CustomNormal',
                    parent=styles['Normal'],
                    fontSize=11,
                    leading=14,
                    spaceAfter=6,
                    leftIndent=0,
                    rightIndent=0
                )
                
                story = []
                paragraphs = text.split('\n\n')
                for para_text in paragraphs:
                    para_text = para_text.strip()
                    if para_text:
                        if len(para_text) < 100 and (para_text.isupper() or 'Date:' in para_text or 'Subject:' in para_text):
                            story.append(Paragraph(para_text, title_style))
                        else:
                            story.append(Paragraph(para_text, normal_style))
                        story.append(Spacer(1, 0.2*inch))
                doc.build(story)
                return filename
            
            nda_pdf = _save_text_to_pdf(nda_text, employee_data['employee_id'], employee_data['name'], prefix="NDA")
            print(f"✓ NDA saved as: {nda_pdf}")
        except Exception as e:
            print(f"⚠ Failed to save NDA PDF: {e}")
    
    # Return only the generated offer letter text (existing callers expect a single string)
    return generated_letter

def save_to_pdf(letter_content, employee_id, employee_name):
    """Save the offer letter to PDF format"""
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "offer_letters")
    os.makedirs(output_dir, exist_ok=True)
    
    # Create a safe filename
    safe_name = employee_name.replace(" ", "_").replace("/", "-")
    filename = os.path.join(output_dir, f"Offer_Letter_{employee_id}_{safe_name}.pdf")
    
    # Create PDF document
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        textColor='#000000',
        spaceAfter=12
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        spaceAfter=6,
        leftIndent=0,
        rightIndent=0
    )
    
    # Split content into paragraphs and create PDF elements
    story = []
    paragraphs = letter_content.split('\n\n')
    
    for para_text in paragraphs:
        para_text = para_text.strip()
        if para_text:
            # Check if this looks like a header/title
            if len(para_text) < 100 and (para_text.isupper() or 'Date:' in para_text or 'Subject:' in para_text):
                story.append(Paragraph(para_text, title_style))
            else:
                story.append(Paragraph(para_text, normal_style))
            story.append(Spacer(1, 0.2*inch))
    
    # Build PDF
    doc.build(story)
    print(f"✓ Offer letter saved as: {filename}")
    return filename

def main():
    print("="*70)
    print("OFFER LETTER GENERATION SYSTEM")
    print("="*70)
    
    # Get employee ID from HR
    employee_id = input("\nEnter Employee ID (e.g., EMP0001): ").strip()
    
    # Fetch employee data
    employee_data = fetch_employee_data(employee_id)
    
    if not employee_data:
        print(f"❌ Employee with ID {employee_id} not found!")
        return
    
    print(f"\n✓ Found employee: {employee_data['name']}")
    print(f"  Position: {employee_data['position']}")
    print(f"  Department: {employee_data['department']}")
    
    # Get additional information for the offer letter
    print("\nPlease provide additional information for the offer letter:")
    start_date = input("Start Date (e.g., January 15, 2025): ").strip()
    reporting_manager = input("Reporting Manager Name: ").strip()
    
    # Auto-calculate deadline (5 business days from now)
    deadline_date = datetime.now() + timedelta(days=7)  # 7 days = ~5 business days
    deadline = deadline_date.strftime("%B %d, %Y")
    
    additional_info = {
        'start_date': start_date or 'TBD',
        'reporting_manager': reporting_manager or 'TBD',
        'deadline': deadline
    }
    
    print(f"\n{'='*70}")
    print("GENERATING OFFER LETTER WITH AI AGENT...")
    print(f"{'='*70}\n")
    
    # Generate offer letter using CrewAI agent
    generated_letter = generate_offer_letter_with_agent(employee_data, additional_info)
    
    print("\n" + "="*70)
    print("OFFER LETTER GENERATED SUCCESSFULLY!")
    print("="*70)
    
    # Display generated letter
    print("\nGenerated Offer Letter:")
    print("-" * 70)
    print(generated_letter)
    print("-" * 70)
    
    # Save to PDF
    print("\nSaving to PDF...")
    pdf_file = save_to_pdf(generated_letter, employee_data['employee_id'], employee_data['name'])
    
    print(f"\n✓ Process completed!")
    print(f"✓ PDF saved to: {pdf_file}")

if __name__ == "__main__":
    # Set OpenAI API key from environment variable
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠ Warning: OPENAI_API_KEY environment variable not set!")
        print("Please set it with: set OPENAI_API_KEY=your_key_here")
        print("\nOr export OPENAI_API_KEY=your_key_here (on Linux/Mac)")