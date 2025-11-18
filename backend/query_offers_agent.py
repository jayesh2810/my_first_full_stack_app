import os
import sqlite3
import pandas as pd
from crewai import Agent, Task, Crew, LLM
from dotenv import load_dotenv

from flask import Flask, request, jsonify

app = Flask(__name__)


# Load environment variables
load_dotenv()

# Database file for tracking offer letters
OFFER_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")

def load_offers_database():
    """Load all data from offered_employees database and return as formatted string"""
    try:
        conn = sqlite3.connect(OFFER_DB_FILE)
        
        # Get all records
        df = pd.read_sql_query('''
            SELECT 
                employee_id,
                name,
                email,
                position,
                department,
                offer_sent_date,
                offer_deadline,
                status,
                created_at
            FROM offered_employees
            ORDER BY offer_sent_date DESC
        ''', conn)
        
        conn.close()
        
        if df.empty:
            return "The database is currently empty. No offer letters have been sent yet."
        
        # Format the data for the agent
        formatted_data = "=== OFFERED EMPLOYEES DATABASE ===\n\n"
        formatted_data += f"Total Records: {len(df)}\n\n"
        
        # Add summary statistics
        status_counts = df['status'].value_counts().to_dict()
        formatted_data += "Status Summary:\n"
        for status, count in status_counts.items():
            formatted_data += f"  - {status}: {count}\n"
        formatted_data += "\n"
        
        # Add department breakdown
        if 'department' in df.columns:
            dept_counts = df['department'].value_counts().to_dict()
            formatted_data += "Department Breakdown:\n"
            for dept, count in dept_counts.items():
                formatted_data += f"  - {dept}: {count}\n"
            formatted_data += "\n"
        
        # Add all records in a readable format
        formatted_data += "=== ALL RECORDS ===\n\n"
        for idx, row in df.iterrows():
            formatted_data += f"Record {idx + 1}:\n"
            formatted_data += f"  Employee ID: {row['employee_id']}\n"
            formatted_data += f"  Name: {row['name']}\n"
            formatted_data += f"  Email: {row['email']}\n"
            formatted_data += f"  Position: {row['position']}\n"
            formatted_data += f"  Department: {row['department']}\n"
            formatted_data += f"  Offer Sent Date: {row['offer_sent_date']}\n"
            formatted_data += f"  Offer Deadline: {row['offer_deadline']}\n"
            formatted_data += f"  Status: {row['status']}\n"
            formatted_data += f"  Created At: {row['created_at']}\n"
            formatted_data += "\n"
        
        return formatted_data
        
    except sqlite3.OperationalError as e:
        if "no such table" in str(e):
            return "The database table does not exist yet. No offer letters have been sent."
        return f"Database error: {str(e)}"
    except Exception as e:
        return f"Error loading database: {str(e)}"

@app.route('/query_offers', methods=['POST'])
def query_offers_with_agent():
    """Use CrewAI agent to answer questions about the offered employees database"""
    
    user_query = request.json.get("query", "")
    if not user_query:
        return jsonify({"error": "No query provided"}), 400

    # Load database data
    db_content = load_offers_database()
    
    # Initialize LLM with gpt-4o-mini
    llm = LLM(model="gpt-4o-mini")
    
    # Create the Database Query Agent
    db_agent = Agent(
        role="HR Data Analytics Specialist",
        goal="Analyze and answer questions about offer letter data, providing insights, statistics, and filtered information in a clear and professional manner.",
        backstory="""You are an experienced HR data analyst with over 10 years of experience in analyzing recruitment and hiring data. 
        You excel at interpreting database information, calculating statistics, identifying trends, and providing actionable insights. 
        You understand HR metrics, offer tracking, and can help answer questions about offer status, timelines, departments, positions, 
        and employee information. You always provide accurate, detailed responses based on the data provided, and you can filter, 
        calculate, and summarize information as needed. Your responses are clear, professional, and helpful.""",
        llm=llm,
        verbose=True
    )
    
    # Create the query task
    query_task = Task(
        description=f"""You have access to the offered employees database. Answer the user's question based on the following data:

{db_content}

**User Question:**
{user_query}

**Your Task:**
1. Analyze the database content provided above
2. Understand what the user is asking about (status, dates, employees, departments, statistics, etc.)
3. Provide a clear, accurate, and detailed answer based on the data
4. If the question requires calculations (e.g., averages, counts, percentages), perform them
5. If the question asks about specific employees, departments, or statuses, filter and present relevant information
6. If information is not available in the database, clearly state that
7. Format your response in a professional and readable manner

**Response Guidelines:**
- Be specific and use actual data from the database
- If listing employees or records, include relevant details (name, ID, status, dates, etc.)
- If providing statistics, include numbers and percentages where appropriate
- If the database is empty, inform the user politely
- Be conversational yet professional

Return ONLY your answer to the user's question. Do not include meta-commentary or explanations about how you processed the data.""",
        agent=db_agent,
        expected_output="Clear, accurate answer to the user's question about the offered employees database"
    )
    
    # Create and run the crew
    crew = Crew(
        agents=[db_agent],
        tasks=[query_task],
        verbose=True
    )
    
    # Execute the task
    result = crew.kickoff()
    
    # Extract the generated response from the result
    if hasattr(result, 'tasks_output'):
        response = result.tasks_output[0].raw
    else:
        response = str(result)
    
    return jsonify({"response": response})

def main():
    """Main function for testing"""
    print("="*70)
    print("QUERY OFFERS AGENT - DATABASE Q&A")
    print("="*70)
    
    print("\nThis script provides an AI agent to answer questions about offered_employees.db")
    print("Main function: query_offers_with_agent(user_query)")
    print("\nExample queries:")
    print("- 'How many offers have been sent?'")
    print("- 'List all pending offers'")
    print("- 'Which department has the most offers?'")
    print("- 'Show me all accepted offers'")
    print("- 'What is the status of employee EMP0001?'")

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)

