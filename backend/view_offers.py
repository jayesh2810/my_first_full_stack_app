import sqlite3
import pandas as pd
import os

def view_all_offers():
    """View all offer letters sent"""
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")
    conn = sqlite3.connect(db_path)
    
    try:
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
        
        if df.empty:
            print("\n📭 No offer letters have been sent yet.")
        else:
            print("\n" + "="*100)
            print("📋 OFFER LETTERS DATABASE")
            print("="*100)
            print(f"\nTotal offers sent: {len(df)}")
            print("\n" + "-"*100)
            print(df.to_string(index=False))
            print("-"*100)
            
            # Statistics
            print("\n📊 Statistics:")
            print(f"  • Total offers sent: {len(df)}")
            print(f"  • Status 'Sent': {len(df[df['status'] == 'Sent'])}")
            print(f"  • Status 'Accepted': {len(df[df['status'] == 'Accepted'])}")
            
    except sqlite3.OperationalError as e:
        if "no such table" in str(e):
            print("\n❌ Database table does not exist yet.")
            print("No offer letters have been sent.")
        else:
            print(f"\n❌ Error: {e}")
    finally:
        conn.close()

def update_offer_status(employee_id, new_status):
    """Update the status of an offer letter"""
    allowed_statuses = ['Sent', 'Accepted', 'Declined', 'Expired']
    
    if new_status not in allowed_statuses:
        print(f"❌ Invalid status. Allowed statuses: {', '.join(allowed_statuses)}")
        return False
    
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "offered_employees.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE offered_employees 
            SET status = ?
            WHERE employee_id = ?
        ''', (new_status, employee_id))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"\n✅ Updated offer status for employee {employee_id} to '{new_status}'")
            return True
        else:
            print(f"❌ No offer found for employee ID: {employee_id}")
            return False
            
    except sqlite3.OperationalError as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        conn.close()

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) > 1:
        # Command line mode
        if sys.argv[1] == "view":
            view_all_offers()
        elif sys.argv[1] == "update":
            if len(sys.argv) < 4:
                print("\nUsage: python view_offers.py update <employee_id> <status>")
                print("Example: python view_offers.py update EMP001 Accepted")
            else:
                update_offer_status(sys.argv[2], sys.argv[3])
        else:
            print("\nUsage:")
            print("  python view_offers.py view              - View all offers")
            print("  python view_offers.py update <id> <status> - Update offer status")
    else:
        # Interactive mode
        print("="*70)
        print("OFFER LETTERS VIEWER")
        print("="*70)
        
        view_all_offers()
        
        print("\n" + "="*70)
        print("To update offer status, run:")
        print("  python view_offers.py update <employee_id> <status>")
        print("="*70)

if __name__ == "__main__":
    main()

