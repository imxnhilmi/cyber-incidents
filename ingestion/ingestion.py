import pandas as pd
from sqlalchemy import create_engine, schema 
import os 

def load_data_to_postgres():
    # 1. Database Connection Configuration
    # It is best practice to use environment variables, but you can hardcode 
    # these for local testing if preferred.
    DB_USER = os.getenv('DB_USER')
    DB_PASS = os.getenv('DB_PASSWORD')
    DB_HOST = os.getenv('DB_HOST')
    DB_PORT = os.getenv('DB_PORT')
    DB_NAME = os.getenv('DB_NAME')
    
    # 2. Create the SQLAlchemy Engine
    connection_string = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    # 3. Define the Schema
    target_schema = 'cyber'
    
    # Ensure the target schema exists in PostgreSQL before loading
    with engine.connect() as conn:
        if not conn.dialect.has_schema(conn, target_schema):
            conn.execute(schema.CreateSchema(target_schema))
            conn.commit()
            print(f"Created schema: '{target_schema}'")

    # 4. Define your files and target table names
    # Dictionary format: {'target_table_name': 'path_to_csv_file'}
    datasets = {
        'incidents_master': 'data/incidents_master.csv',
        'financial_impact': 'data/financial_impact.csv',
        'market_impact': 'data/market_impact.csv'
    }

    # 5. Extract and Load Loop
    for table_name, file_path in datasets.items():
        try:
            print(f"Reading {file_path}...")
            # Extract: Read the CSV into a pandas DataFrame
            df = pd.read_csv(file_path)
            
            print(f"Loading {len(df)} rows into {target_schema}.{table_name}...")
            # Load: Write the DataFrame to PostgreSQL
            # if_exists='replace' drops the table before inserting new values. 
            # Use 'append' if you are adding batches of new records over time.
            df.to_sql(
                name=table_name,
                con=engine,
                schema=target_schema,
                if_exists='replace', 
                index=False,          # We don't want to write the pandas DataFrame index as a column
                chunksize=1000        # Loads data in batches for better memory management
            )
            print(f"✅ Successfully loaded {target_schema}.{table_name}\n")
            
        except FileNotFoundError:
            print(f"❌ Error: Could not find file at {file_path}. Please check your paths.\n")
        except Exception as e:
            print(f"❌ An error occurred while processing {table_name}: {e}\n")

if __name__ == "__main__":
    load_data_to_postgres()