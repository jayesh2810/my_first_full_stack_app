import pandas as pd
import sqlite3
import os

def create_database():
    """Create SQLite database and employees table"""
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create employees table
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
    print("✓ Database and table created successfully!")
    return conn

def populate_database_from_excel(conn):
    """Populate database from employees.xlsx file"""
    excel_file = os.path.join(os.path.dirname(__file__), "..", "data", "employees.xlsx")
    
    if not os.path.exists(excel_file):
        print(f"❌ Error: {excel_file} not found!")
        return False
    
    try:
        # Read Excel file
        df = pd.read_excel(excel_file)
        print(f"✓ Loaded {len(df)} rows from {excel_file}")
        
        # Display column info
        print("\nColumns found in Excel:")
        for col in df.columns:
            print(f"  - {col}")
        
        # Clean column names (handle any whitespace)
        df.columns = df.columns.str.strip()
        
        # Handle missing 'phone' column (if not in Excel)
        if 'phone' not in df.columns:
            df['phone'] = None
            print("\n⚠ Warning: 'phone' column not found. Adding as NULL values.")
        
        # Insert data into database
        cursor = conn.cursor()
        inserted_count = 0
        skipped_count = 0
        
        for index, row in df.iterrows():
            try:
                # Convert skills list to string if it's a list
                skills = row.get('skills', '')
                if isinstance(skills, list):
                    skills = str(skills)
                elif pd.isna(skills):
                    skills = ''
                
                cursor.execute('''
                    INSERT INTO employees 
                    (name, employee_id, email, phone, position, department, experience_years, skills)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    str(row.get('name', '')),
                    str(row.get('employee_id', '')),
                    str(row.get('email', '')),
                    str(row.get('phone', '')) if pd.notna(row.get('phone')) else None,
                    str(row.get('position', '')) if pd.notna(row.get('position')) else None,
                    str(row.get('department', '')) if pd.notna(row.get('department')) else None,
                    int(row.get('experience_years', 0)) if pd.notna(row.get('experience_years')) else 0,
                    str(skills)
                ))
                inserted_count += 1
            except sqlite3.IntegrityError:
                # Skip duplicate employee_id
                skipped_count += 1
                print(f"  ⚠ Skipping duplicate employee_id: {row.get('employee_id', 'N/A')}")
        
        conn.commit()
        print(f"\n✓ Successfully inserted {inserted_count} records")
        if skipped_count > 0:
            print(f"  ⚠ Skipped {skipped_count} duplicate records")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return False

def display_summary(conn):
    """Display database summary"""
    cursor = conn.cursor()
    
    # Get total count
    cursor.execute('SELECT COUNT(*) FROM employees')
    total_count = cursor.fetchone()[0]
    
    print(f"\n{'='*60}")
    print(f"DATABASE SUMMARY")
    print(f"{'='*60}")
    print(f"Total employees: {total_count}")
    
    # Count by department
    cursor.execute('SELECT department, COUNT(*) FROM employees GROUP BY department')
    dept_data = cursor.fetchall()
    if dept_data:
        print(f"\nEmployees by Department:")
        for dept, count in dept_data:
            print(f"  - {dept}: {count}")
    
    # Display sample records
    cursor.execute('SELECT name, employee_id, email, department FROM employees LIMIT 5')
    sample = cursor.fetchall()
    if sample:
        print(f"\nSample Records:")
        for name, emp_id, email, dept in sample:
            print(f"  - {name} ({emp_id}): {email} - {dept}")

def main():
    """Main function"""
    print("="*60)
    print("EMPLOYEE DATABASE POPULATION TOOL")
    print("="*60)
    
    # Create database
    conn = create_database()
    
    # Populate from Excel
    success = populate_database_from_excel(conn)
    
    if success:
        # Display summary
        display_summary(conn)
        print("\n✓ Process completed successfully!")
    else:
        print("\n❌ Process failed!")
    
    conn.close()

if __name__ == "__main__":
    main()

