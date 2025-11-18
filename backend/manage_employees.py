import sqlite3
import os
from datetime import datetime

DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")

def create_database_if_not_exists():
    """Create database and table if they don't exist"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            employee_id TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL,
            phone TEXT,
            position TEXT,
            department TEXT,
            experience_years INTEGER,
            skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    return conn

def add_employee(name, employee_id, email, phone=None, position=None, department=None, experience_years=None, skills=None):
    """
    Add a new employee to the database
    
    Args:
        name: Full name of the employee
        employee_id: Unique employee ID
        email: Email address
        phone: Phone number (optional)
        position: Job position (optional)
        department: Department (optional)
        experience_years: Years of experience (optional)
        skills: Skills (optional)
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        conn = create_database_if_not_exists()
        cursor = conn.cursor()
        
        # Check if employee ID already exists
        cursor.execute('SELECT id FROM employees WHERE employee_id = ?', (employee_id,))
        if cursor.fetchone():
            conn.close()
            return False, f"Employee ID '{employee_id}' already exists"
        
        # Insert new employee
        cursor.execute('''
            INSERT INTO employees 
            (name, employee_id, email, phone, position, department, experience_years, skills)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            name,
            employee_id,
            email,
            phone,
            position,
            department,
            experience_years,
            skills
        ))
        
        conn.commit()
        conn.close()
        
        return True, f"Employee '{name}' (ID: {employee_id}) added successfully"
        
    except sqlite3.IntegrityError as e:
        return False, f"Database error: Employee ID already exists or invalid data"
    except Exception as e:
        return False, f"Error adding employee: {str(e)}"

def delete_employee(employee_id):
    """
    Delete an employee from the database
    
    Args:
        employee_id: Unique employee ID
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Check if employee exists
        cursor.execute('SELECT name FROM employees WHERE employee_id = ?', (employee_id,))
        result = cursor.fetchone()
        
        if not result:
            conn.close()
            return False, f"Employee ID '{employee_id}' not found"
        
        employee_name = result[0]
        
        # Delete employee
        cursor.execute('DELETE FROM employees WHERE employee_id = ?', (employee_id,))
        conn.commit()
        conn.close()
        
        return True, f"Employee '{employee_name}' (ID: {employee_id}) deleted successfully"
        
    except Exception as e:
        return False, f"Error deleting employee: {str(e)}"

def get_employee_by_id(employee_id):
    """
    Get employee details by ID
    
    Args:
        employee_id: Unique employee ID
    
    Returns:
        dict: Employee data or None if not found
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, employee_id, email, phone, position, department, experience_years, skills
            FROM employees
            WHERE employee_id = ?
        ''', (employee_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'name': result[0],
                'employee_id': result[1],
                'email': result[2],
                'phone': result[3],
                'position': result[4],
                'department': result[5],
                'experience_years': result[6],
                'skills': result[7]
            }
        return None
        
    except Exception as e:
        print(f"Error fetching employee: {str(e)}")
        return None

def main():
    """Main function for testing"""
    print("="*70)
    print("EMPLOYEE MANAGEMENT SYSTEM")
    print("="*70)
    
    print("\nFunctions available:")
    print("- add_employee(name, employee_id, email, phone, position, department, experience_years, skills)")
    print("- delete_employee(employee_id)")
    print("- get_employee_by_id(employee_id)")
    print("\nThis script provides functions for managing employees in employees.db")
    print("These functions are imported and used by app.py for the HR Portal.")

if __name__ == "__main__":
    main()

