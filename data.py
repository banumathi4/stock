# data.py
import yaml
import pandas as pd
from pathlib import Path

def load_all_yaml_data(root_dir: str = "raw_data") -> pd.DataFrame:
    """
    Reads all YAML files inside raw_data/YYYY-MM/ folders.
    Handles missing days automatically.
    Returns one big pandas DataFrame.
    """
    root = Path(root_dir)
    all_records = []  # This will store every stock record from every file

    # Go through each month folder (e.g., 2023-10, 2023-11, etc.)
    for month_folder in root.iterdir():
        if month_folder.is_dir():  # Only process folders, not files
            print(f"📁 Processing month folder: {month_folder.name}")
            
            # Find all .yaml files in this folder (e.g., 2023-10-03_05-30-00.yaml)
            for yaml_file in month_folder.glob("*.yaml"):
                try:
                    # Open and read the YAML file
                    with open(yaml_file, "r") as f:
                        data = yaml.safe_load(f)  # Converts YAML to Python list/dict
                    
                    # Skip empty files
                    if data:  
                        all_records.extend(data)  # Add all entries in this file to our big list
                
                except Exception as e:
                    # If a file is corrupted, just skip it and tell us
                    print(f"❌ Error reading {yaml_file}: {e}")

    # If no data was found, something is wrong
    if not all_records:
        raise RuntimeError("No data loaded! Check if 'raw_data' folder exists and has .yaml files.")

    # Turn the big list into a table (DataFrame)
    df = pd.DataFrame(all_records)
    
    # Convert the 'date' column from text to real datetime (so we can sort/filter by date)
    df["date"] = pd.to_datetime(df["date"])
    
    # Sort by stock symbol and date (clean order)
    df = df.sort_values(["Ticker", "date"]).reset_index(drop=True)
    
    return df

# This part runs only if you type: python data.py
if __name__ == "__main__":
    print("🚀 Starting to load stock data...")
    
    # Create output folder if needed
    Path("processed_data").mkdir(exist_ok=True)
    
    # Load the data
    df = load_all_yaml_data("raw_data")
    
    # ✅ Better: Save inside processed_data folder with clear name
    Path("processed_data").mkdir(exist_ok=True)  # Create folder if not exists
    df.to_csv("processed_data/combined_raw.csv", index=False)
    
    print("💾 Saved combined data to processed_data/combined_raw.csv")
    
    # Print useful summary
    print("\n✅ SUCCESS!")
    print(f"Total records loaded: {len(df)}")
    print(f"Number of unique stocks (tickers): {df['Ticker'].nunique()}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Sample tickers: {sorted(df['Ticker'].unique())[:5]} ...")