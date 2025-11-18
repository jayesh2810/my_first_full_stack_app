import os
from crewai import Agent, Task, Crew, LLM
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_app_guidance_with_agent(user_query, current_page=None):
    """Use CrewAI agent to provide guidance on using the HR Portal app"""
    
    app_information = """
    === HR PORTAL APPLICATION GUIDE ===
    
    This HR Portal application has the following main features:
    
    1. GENERATE OFFER LETTERS
       - Search for employees by name, ID, department, or position
       - Select an employee from the search results
       - Choose a start date using the date picker
       - The response deadline is automatically calculated (30 days from start date)
       - Enter the reporting manager's name
       - Click "Generate Offer Letter" to create a personalized offer letter using AI
       - Download the generated PDF offer letter
       - Send the offer letter via email to the employee
    
    2. VIEW SENT OFFERS
       - View all sent offer letters in a table format
       - See statistics: Total Offers, Pending, Accepted
       - Update offer status (Sent, Accepted, Declined, Expired)
       - Select an employee ID and update their offer status
    
    3. MANAGE EMPLOYEES
       - Add Employee: Fill in employee details (Name, Employee ID, Email are required)
       - Delete Employee: Select an employee and confirm deletion
       - View all employees in the database
    
    4. ASK ABOUT OFFERS
       - Ask natural language questions about the offer letters database
       - Get AI-powered insights and statistics
       - Examples: "How many offers are sent?", "List all pending offers", etc.
    
    AUTHENTICATION:
    - Sign up with Name, Email, and Password
    - Login with Email and Password
    - Logout button available in the sidebar
    
    REQUIREMENTS:
    - OpenAI API key must be set in environment variables for AI features
    - Gmail App Password must be set for email sending functionality
    """
    
    # Initialize LLM with gpt-4o-mini
    llm = LLM(model="gpt-4o-mini")
    
    # Create the App Guide Agent
    guide_agent = Agent(
        role="HR Portal Application Guide and Support Specialist",
        goal="Provide clear, helpful, and accurate guidance to users on how to use the HR Portal application features and resolve any questions or issues they may have.",
        backstory="""You are an expert application support specialist with extensive experience in user training and technical support. 
        You excel at explaining complex features in simple terms, providing step-by-step instructions, and helping users understand 
        how to effectively use software applications. You are patient, friendly, and always focused on helping users accomplish their 
        tasks efficiently. You understand the HR Portal application thoroughly and can guide users through any feature or workflow.""",
        llm=llm,
        verbose=True
    )
    
    # Create the guidance task
    current_page_context = f"\n**Current Page:** {current_page}" if current_page else ""
    
    guide_task = Task(
        description=f"""You are helping a user understand how to use the HR Portal application. Answer their question based on the following application information:

{app_information}

{current_page_context}

**User Question/Request:**
{user_query}

**Your Task:**
1. Understand what the user is asking about (how to use a feature, troubleshooting, general questions about the app)
2. Provide clear, step-by-step instructions if they're asking how to do something
3. Reference specific features, buttons, and pages by name
4. If they're on a specific page, provide context-aware help relevant to that page
5. Be concise but thorough - users want quick, actionable answers
6. If they ask about something not in the app information, politely let them know

**Response Guidelines:**
- Be friendly and helpful
- Use clear, simple language
- Provide specific button names, page names, and navigation instructions
- If explaining a process, break it down into numbered steps
- Include tips and best practices when relevant
- Keep responses concise but complete

Return ONLY your helpful response to the user. Do not include meta-commentary about how you processed the request.""",
        agent=guide_agent,
        expected_output="Clear, helpful guidance on using the HR Portal application"
    )
    
    # Create and run the crew
    crew = Crew(
        agents=[guide_agent],
        tasks=[guide_task],
        verbose=True
    )
    
    # Execute the task
    result = crew.kickoff()
    
    # Extract the generated response from the result
    if hasattr(result, 'tasks_output'):
        response = result.tasks_output[0].raw
    else:
        response = str(result)
    
    return response

def main():
    """Main function for testing"""
    print("="*70)
    print("APP GUIDE AGENT - HR PORTAL ASSISTANT")
    print("="*70)
    
    print("\nThis script provides an AI agent to guide users on using the HR Portal app")
    print("Main function: get_app_guidance_with_agent(user_query, current_page=None)")
    print("\nExample queries:")
    print("- 'How do I generate an offer letter?'")
    print("- 'What is this page for?'")
    print("- 'How do I send an email?'")
    print("- 'How do I add a new employee?'")

if __name__ == "__main__":
    main()

