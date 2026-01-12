import os
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine
from dotenv import load_dotenv
from tqdm import tqdm

# Load environment variables from .env file
load_dotenv()
db_password = os.getenv('DB_PASSWORD')

# Ensure the DB_PASSWORD is available
if not db_password:
    raise ValueError(".env not found or DB_PASSWORD not set")

# Create a SQLAlchemy engine to connect to the PostgreSQL database
db_connection_str = f'postgresql://postgres:{db_password}@localhost:5432/postgres'
engine = create_engine(db_connection_str)

# Define the path to the raw data folder
raw_data_folder = Path(__file__).parent.parent / 'data' / 'raw'

# Get a list of all CSV files in the raw data folder
csv_files = list(raw_data_folder.glob('*.csv'))

# Calculate the total size of all CSV files for progress tracking
total_bytes = sum(f.stat().st_size for f in csv_files)

print(f"Total {len(csv_files)} files ({total_bytes / (1024 * 1024):.2f} MB) to import")

# Iterate over each CSV file and import it into the database
# Use tqdm to show overall progress
# unit='B' to indicate bytes, unit_scale=True to scale units appropriately
with tqdm(total=total_bytes, unit='B', unit_scale=True, desc="Overall Progress") as pbar:
    
    for csv_file in csv_files:
        try:
            pbar.set_description(f"Importing {csv_file.stem}")
            # Derive table name from the csv file name
            # Convert to lowercase to maintain consistency
            table_name = csv_file.stem.lower()

            # Read the CSV file into a DataFrame
            # low_memory is set to False to avoid dtype warnings
            # on_bad_lines is set to 'skip' to skip malformed lines
            df = pd.read_csv(csv_file, low_memory=False, on_bad_lines='skip', encoding='latin1')

            # Write the DataFrame to the SQL table, replacing it if it already exists
            df.to_sql(name=table_name, con=engine, if_exists='replace', index=False, chunksize=10000)

            pbar.update(csv_file.stat().st_size)
        except Exception as e:
            # Log the error but continue with the next file
            tqdm.write(f"Failed to import {csv_file.name}: {e}")

print("\nAll done!")