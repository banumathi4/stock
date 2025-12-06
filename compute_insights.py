# compute_insights.py
import pandas as pd
from pathlib import Path

def compute_all_insights():
    # ======= SETUP =======
    processed_dir = Path("processed_data/processed_symbols")
    output_dir = Path("processed_data/insights")
    output_dir.mkdir(exist_ok=True)

    # Load sector mapping
    # Load sector mapping and extract clean ticker from Symbol column
    sectors_df = pd.read_csv("sector_mapping.csv")

    # Extract ticker (part after ": ") from Symbol column
    sectors_df["Ticker"] = sectors_df["Symbol"].str.split(": ").str[1]

    # Keep only Ticker and sector, and rename sector -> Sector
    sectors_df = sectors_df[["Ticker", "sector"]].rename(columns={"sector": "Sector"})

    # Remove rows with missing ticker (if any)
    sectors_df = sectors_df.dropna(subset=["Ticker"])

    print(f"✅ Cleaned sector data for {len(sectors_df)} stocks")
    print("Sample tickers:", sectors_df["Ticker"].head().tolist())

    # ======= STEP 1: Load all processed stock data into one DataFrame =======
    all_dfs = []
    for csv_file in processed_dir.glob("*.csv"):
        df = pd.read_csv(csv_file, parse_dates=["date"])
        ticker = csv_file.stem
        df["Ticker"] = ticker
        all_dfs.append(df)
    
    master_df = pd.concat(all_dfs, ignore_index=True)
    print("✅ Master data loaded:", len(master_df), "rows")

    # ======= STEP 2: Yearly Return per Stock (FIXED) =======
    # Get first and last close for each ticker
    yearly_data = master_df.groupby("Ticker").agg(
        first_close=("close", "first"),
        last_close=("close", "last")
    ).reset_index()

    # Calculate yearly return
    yearly_data["yearly_return"] = (yearly_data["last_close"] - yearly_data["first_close"]) / yearly_data["first_close"]
    
    # Keep only needed columns and sort
    yearly_return = yearly_data[["Ticker", "yearly_return"]].copy()
    yearly_return = yearly_return.sort_values("yearly_return", ascending=False)
    yearly_return.to_csv(output_dir / "yearly_performance.csv", index=False)

    top_10_green = yearly_return.head(10)
    top_10_red = yearly_return.tail(10)
    top_10_green.to_csv(output_dir / "top_10_green.csv", index=False)
    top_10_red.to_csv(output_dir / "top_10_red.csv", index=False)

    # ======= STEP 3: Market Summary =======
    green_count = (yearly_return["yearly_return"] > 0).sum()
    red_count = len(yearly_return) - green_count
    avg_price = master_df["close"].mean()
    avg_volume = master_df["volume"].mean()

    market_summary = pd.DataFrame([{
        "total_stocks": len(yearly_return),
        "green_stocks": green_count,
        "red_stocks": red_count,
        "green_percent": round(green_count / len(yearly_return) * 100, 2),
        "avg_close_price": round(avg_price, 2),
        "avg_volume": round(avg_volume, 0)
    }])
    market_summary.to_csv(output_dir / "market_summary.csv", index=False)

    # ======= STEP 4: Volatility (Std Dev of Daily Returns) =======
    volatility = master_df.groupby("Ticker")["daily_return"].std().reset_index()
    volatility.columns = ["Ticker", "volatility"]
    volatility = volatility.sort_values("volatility", ascending=False)
    volatility.to_csv(output_dir / "volatility.csv", index=False)
    volatility.head(10).to_csv(output_dir / "top_10_volatile.csv", index=False)

    # ======= STEP 5: Cumulative Return Data (for top 5) =======
    top5_tickers = top_10_green["Ticker"].head(5).tolist()
    cum_return_top5 = master_df[master_df["Ticker"].isin(top5_tickers)][["Ticker", "date", "cumulative_return"]]
    cum_return_top5.to_csv(output_dir / "cumulative_return_top5.csv", index=False)

    # ======= STEP 6: Sector-wise Performance =======
    sector_perf = yearly_return.merge(sectors_df, on="Ticker", how="left")
    # Drop tickers with no sector
    sector_perf = sector_perf.dropna(subset=["Sector"])
    
    sector_avg = sector_perf.groupby("Sector")["yearly_return"].mean().reset_index()
    sector_avg = sector_avg.sort_values("yearly_return", ascending=False)
    sector_avg.to_csv(output_dir / "sector_performance.csv", index=False)

    # ======= STEP 7: Correlation Matrix =======
    pivot_close = master_df.pivot(index="date", columns="Ticker", values="close")
    returns_corr = pivot_close.pct_change().corr()
    returns_corr.to_csv(output_dir / "correlation_matrix.csv")

    # ======= STEP 8: Monthly Top 5 Gainers/Losers =======
    master_df["month"] = pd.to_datetime(master_df["date"]).dt.to_period("M")

    monthly_data = master_df.groupby(["Ticker", "month"]).agg(
        first_close=("close", "first"),
        last_close=("close", "last")
    ).reset_index()

    monthly_data["monthly_return"] = (monthly_data["last_close"] - monthly_data["first_close"]) / monthly_data["first_close"]

    monthly_rankings = []
    for month in monthly_data["month"].unique():
        month_df = monthly_data[monthly_data["month"] == month].copy()
        month_df = month_df.sort_values("monthly_return", ascending=False)
        top5 = month_df.head(5).copy()
        top5["rank_type"] = "gainer"
        bottom5 = month_df.tail(5).copy()
        bottom5["rank_type"] = "loser"
        monthly_rankings.append(pd.concat([top5, bottom5], ignore_index=True))
    
    monthly_summary = pd.concat(monthly_rankings, ignore_index=True)
    monthly_summary.to_csv(output_dir / "monthly_top5_gainers_losers.csv", index=False)

    # ======= DONE =======
    print("\n✅ All insights saved to 'processed_data/insights/'")
    print("📁 Files created:")
    for f in output_dir.glob("*.csv"):
        print(f"  - {f.name}")

if __name__ == "__main__":
    compute_all_insights()