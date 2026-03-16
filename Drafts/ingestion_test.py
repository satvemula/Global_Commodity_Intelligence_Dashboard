import yfinance as yf
import pandas as pd
import time

def run_ingestion():
    print("--- Starting Production-Grade Ingestion (v3) ---")
    start_date = "2024-01-01"
    
    tickers = {
        'Wheat': 'ZW=F', 
        'Corn': 'ZC=F', 
        'Soybeans': 'ZS=F',
        'USD_Proxy': 'UUP' 
    }
    
    final_data = {}

    for name, ticker in tickers.items():
        print(f"Fetching {name} ({ticker})...")
        try:
            # auto_adjust=True ensures we get a 'Close' column that is already adjusted
            data = yf.download(ticker, start=start_date, progress=False, auto_adjust=True)
            
            if not data.empty:
                # This line 'squeezes' the data: if it's a MultiIndex, it pulls the right column.
                # If it's a simple DataFrame, it works the same.
                if isinstance(data.columns, pd.MultiIndex):
                    series = data['Close'][ticker]
                else:
                    series = data['Close']
                
                final_data[name] = series
                print(f"  ✅ {name} retrieved.")
            else:
                print(f"  ⚠️ {name} returned empty data.")
        except Exception as e:
            print(f"  ❌ Error fetching {name}: {e}")
        time.sleep(1) # Gentle pacing to respect API limits

    if final_data:
        df = pd.DataFrame(final_data)
        
        # Clean the timeline: carry Friday prices through the weekend (ffill)
        # and drop any remaining NaNs at the very beginning of the series.
        df = df.ffill().dropna()
        
        print("\n[Final Cleaned Data - Last 5 Days]")
        print(df.tail())
        
        df.to_csv("commodity_data_final.csv")
        print(f"\n✅ Success! Dataset saved to 'commodity_data_final.csv'.")
    else:
        print("❌ Data collection failed. Please check internet connection.")

if __name__ == "__main__":
    run_ingestion()