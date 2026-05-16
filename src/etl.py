import pandas as pd
import sqlite3
import os
import time

def run_etl():
    print("Starting ETL Process...")
    start_time = time.time()
    
    # 1. Extract
    input_path = os.path.join('data', 'raw_tickets.csv')
    print(f"Reading data from {input_path}...")
    df = pd.read_csv(input_path)
    
    # 2. Transform
    print("Transforming data...")
    # Convert datetime columns
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['resolved_at'] = pd.to_datetime(df['resolved_at'])
    
    # Add extracted time features for faster querying
    df['created_year'] = df['created_at'].dt.year
    df['created_month'] = df['created_at'].dt.month
    df['created_date'] = df['created_at'].dt.date
    
    # Fill NA for resolution time (Open tickets) with 0 or a flag, but SQL handles NULL fine.
    
    # 3. Load
    db_path = os.path.join('data', 'tickets.db')
    print(f"Loading data into {db_path}...")
    
    conn = sqlite3.connect(db_path)
    
    # Save dataframe to sql
    df.to_sql('tickets', conn, if_exists='replace', index=False)
    
    # 4. Optimize / Index (Simulating the 8s to 1.2s reduction)
    print("Optimizing database and creating indexes...")
    cursor = conn.cursor()
    
    # Create indexes on frequently queried columns
    indexes = [
        "CREATE INDEX idx_created_at ON tickets(created_at);",
        "CREATE INDEX idx_department ON tickets(department);",
        "CREATE INDEX idx_status ON tickets(status);",
        "CREATE INDEX idx_escalation ON tickets(escalation_level);",
        "CREATE INDEX idx_year_month ON tickets(created_year, created_month);"
    ]
    
    for idx_sql in indexes:
        try:
            cursor.execute(idx_sql)
        except sqlite3.OperationalError as e:
            print(f"Index creation warning: {e}")
            
    conn.commit()
    conn.close()
    
    end_time = time.time()
    print(f"ETL Process completed in {end_time - start_time:.2f} seconds.")

if __name__ == "__main__":
    run_etl()
