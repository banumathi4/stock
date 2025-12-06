# add_metrics.py
import pandas as pd
from pathlib import Path

def add_financial_metrics(input_dir: str = "processed_data/symbol_csvs",
                          output_dir: str = "processed_data/processed_symbols"):
    """
    Reads each ticker CSV, adds financial metrics, and saves enhanced version.
    New columns: daily_return, cumulative_return, year, month
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    print("📈 Processing each stock file to add financial metrics...")

    # Get all CSV files in input_dir
    csv_files = list(input_path.glob("*.csv"))
    print(f"📁 Found {len(csv_files)} stock files.")

    for csv_file in csv_files:
        try:
            # Load stock data
            df = pd.read_csv(csv_file, parse_dates=["date"])
            
            # Sort by date (just in case)
            df = df.sort_values("date").reset_index(drop=True)
            
            # ---- ADD METRICS ----
            # 1. Daily Return = (Close_today - Close_yesterday) / Close_yesterday
            df["daily_return"] = df["close"].pct_change()
            
            # 2. Cumulative Return = (1 + daily_return).cumprod() - 1
            df["cumulative_return"] = (1 + df["daily_return"]).cumprod() - 1
            
            # 3. Helper columns for grouping
            df["year"] = df["date"].dt.year
            df["month"] = df["date"].dt.to_period("M")  # e.g., 2023-10
            
            # Optional: fill NaN in cumulative_return on day 1 with 0
            df["cumulative_return"] = df["cumulative_return"].fillna(0)
            df["daily_return"] = df["daily_return"].fillna(0)  # First day has no return

            # Save enhanced file
            ticker = csv_file.stem  # e.g., "SBIN"
            output_file = output_path / f"{ticker}.csv"
            df.to_csv(output_file, index=False)
            
            print(f"  → Processed {ticker} ({len(df)} days)")

        except Exception as e:
            print(f"❌ Error processing {csv_file.name}: {e}")

    print(f"\n✅ Done! Enhanced files saved to '{output_dir}'")

if __name__ == "__main__":
    add_financial_metrics()