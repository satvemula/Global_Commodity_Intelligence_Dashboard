import yfinance as yf
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# --- STEP 1: ADAPTIVE DATA INGESTION ---
class CommodityDataSourcing:
    def __init__(self, start_date="2020-01-01"):
        self.start = start_date
        self.end = datetime.now().strftime('%Y-%m-%d')
        
    def get_market_data(self):
        tickers = {
            'Wheat': 'ZW=F', 
            'Corn': 'ZC=F', 
            'Soybeans': 'ZS=F',
            'DXY': 'UUP',        # Stable proxy for Dollar Index
            'USDBRL=X': 'USDBRL=X'
        }
        
        print(f"Fetching {len(tickers)} market symbols...")
        
        # 1. Download full dataset
        raw_data = yf.download(list(tickers.values()), start=self.start, end=self.end)
        
        # 2. Adaptive Selection: Find the right price column
        # Some versions of yfinance use 'Adj Close', some use 'Close'
        if 'Adj Close' in raw_data.columns.get_level_values(0):
            df = raw_data['Adj Close']
        elif 'Close' in raw_data.columns.get_level_values(0):
            df = raw_data['Close']
        else:
            # Fallback for older pandas/yfinance versions
            df = raw_data
            
        # 3. Flatten columns if they are still a MultiIndex
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # 4. Map tickers to friendly names
        inv_tickers = {v: k for k, v in tickers.items()}
        df = df.rename(columns=inv_tickers)
        
        # 5. Clean Data: Drop any rows that are entirely empty and fill gaps
        df = df.dropna(how='all').ffill().bfill()
        
        return df

# --- STEP 2: DATA ENGINEERING ---
class CommodityEngineering:
    def __init__(self, df):
        self.df = df.copy()
        
    def process_pipeline(self):
        # Unit Normalization (USD/Bushel -> USD/Metric Ton)
        # Factors: Wheat/Soy (36.74), Corn (39.37)
        if 'Wheat' in self.df.columns:
            self.df['Wheat_MT'] = (self.df['Wheat'] / 100) * 36.74
        if 'Corn' in self.df.columns:
            self.df['Corn_MT'] = (self.df['Corn'] / 100) * 39.37
        if 'Soybeans' in self.df.columns:
            self.df['Soybeans_MT'] = (self.df['Soybeans'] / 100) * 36.74
            
        # Local Currency Adjustment (Brazil context)
        if 'Soybeans_MT' in self.df.columns and 'USDBRL=X' in self.df.columns:
            self.df['Soy_BRL_Price'] = self.df['Soybeans_MT'] * self.df['USDBRL=X']
            
        return self.df

# --- EXECUTION ---
if __name__ == "__main__":
    try:
        sourcer = CommodityDataSourcing()
        clean_df = sourcer.get_market_data()
        
        engineer = CommodityEngineering(clean_df)
        final_df = engineer.process_pipeline()
        
        print("\n--- Pipeline Success ---")
        print(f"Sync Period: {final_df.index.min().date()} to {final_df.index.max().date()}")
        
        # Columns to display for the audit
        display_cols = ['Soybeans_MT', 'DXY', 'USDBRL=X', 'Soy_BRL_Price']
        available = [c for c in display_cols if c in final_df.columns]
        
        print("\nLatest Processed Trends:")
        print(final_df[available].tail())
        
    except Exception as e:
        print(f"Pipeline Error: {e}")
        # Helpful debug info for your portfolio notes
        import traceback
        traceback.print_exc()
# --- STEP 3: THE ANALYTICS ENGINE ---
class CommodityAnalytics:
    def __init__(self, df):
        self.df = df.copy()
        # Historical Elasticity Constants (Approximated for Portfolio)
        # Low elasticity means small supply changes lead to huge price swings
        self.elasticity = {
            'Wheat': 0.4,
            'Corn': 0.5,
            'Soybeans': 0.6
        }

    def calculate_stocks_to_use(self, ending_stocks, total_consumption):
        """
        Calculates the fundamental health of the market.
        Formula: (Ending Stocks / Total Consumption) * 100
        """
        if total_consumption == 0: return 0
        return (ending_stocks / total_consumption) * 100

    def simulate_supply_shock(self, commodity, shock_percent):
        """
        Predicts price shift based on historical price elasticity.
        Input: shock_percent (e.g., -0.10 for a 10% supply drop)
        """
        if commodity not in self.elasticity:
            return "Commodity not modeled."
            
        e = self.elasticity[commodity]
        # Economic Logic: % Change in Price = -(1/e) * % Change in Quantity
        price_change_pred = -(1/e) * shock_percent
        
        current_price = self.df[f'{commodity}_MT'].iloc[-1]
        predicted_price = current_price * (1 + price_change_pred)
        
        return {
            'Current Price': round(current_price, 2),
            'Predicted Price': round(predicted_price, 2),
            'Percentage Increase': f"{round(price_change_pred * 100, 2)}%"
        }

# --- UPDATED EXECUTION ---
if __name__ == "__main__":
    try:
        # (Previous steps 1 & 2 remain the same)
        sourcer = CommodityDataSourcing()
        clean_df = sourcer.get_market_data()
        engineer = CommodityEngineering(clean_df)
        final_df = engineer.process_pipeline()
        
        # New: Analytics Execution
        analytics = CommodityAnalytics(final_df)
        
        print("\n--- Step 3: Analytics Engine Output ---")
        
        # 1. Mock Fundamental Data (In a real app, this comes from USDA WASDE)
        # Example: US Corn 2024 (Stocks: 2,122M bushels / Use: 14,840M bushels)
        stu_ratio = analytics.calculate_stocks_to_use(2122, 14840)
        print(f"US Corn Stocks-to-Use Ratio: {round(stu_ratio, 2)}%")
        
        # 2. Supply Shock Simulation
        # What if a drought reduces Soy supply by 10%?
        shock_results = analytics.simulate_supply_shock('Soybeans', -0.10)
        
        print("\nSCENARIO: 10% Global Soy Supply Shock (Drought)")
        for key, value in shock_results.items():
            print(f"{key}: {value}")
            
    except Exception as e:
        print(f"Pipeline Error: {e}")
# --- STEP 4: THE VISUALIZATION LAYER ---
class CommodityVisualizer:
    def __init__(self, df):
        self.df = df

    def plot_price_vs_macro(self, commodity='Soybeans_MT'):
        """
        Creates a dual-axis interactive chart showing the relationship 
        between commodity price and the US Dollar strength.
        """
        # Create figure with secondary y-axis
        fig = make_subplots(specs=[[{"secondary_y": True}]])

        # Add Commodity Price Trace
        fig.add_trace(
            go.Scatter(x=self.df.index, y=self.df[commodity], 
                       name=f"{commodity} ($/MT)",
                       line=dict(color="#2ecc71", width=2)),
            secondary_y=False,
        )

        # Add DXY (Dollar Index) Trace
        fig.add_trace(
            go.Scatter(x=self.df.index, y=self.df['DXY'], 
                       name="US Dollar Index (Proxy)",
                       line=dict(color="#34495e", width=1.5, dash='dot')),
            secondary_y=True,
        )

        # Formatting the layout
        fig.update_layout(
            title_text=f"Market Intelligence: {commodity} vs. USD Strength",
            hovermode="x unified",
            template="plotly_white",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )

        # Set y-axis titles
        fig.update_yaxes(title_text="<b>Price</b> ($ per Metric Ton)", secondary_y=False)
        fig.update_yaxes(title_text="<b>USD Index</b> (UUP)", secondary_y=True)

        fig.show()

# --- UPDATED EXECUTION ---
if __name__ == "__main__":
    try:
        # Steps 1-3 (Inference/Sourcing/Engineering)
        sourcer = CommodityDataSourcing()
        clean_df = sourcer.get_market_data()
        engineer = CommodityEngineering(clean_df)
        final_df = engineer.process_pipeline()
        
        # New: Visualization Execution
        print("\n--- Step 4: Launching Dashboard ---")
        visualizer = CommodityVisualizer(final_df)
        
        # You can swap 'Soybeans_MT' for 'Wheat_MT' or 'Corn_MT'
        visualizer.plot_price_vs_macro(commodity='Soybeans_MT')
        
    except Exception as e:
        print(f"Dashboard Error: {e}")
# --- STEP 5: THE EXECUTIVE REPORTING LAYER ---
class CommodityReporter:
    def __init__(self, df):
        self.df = df

    def generate_summary(self):
        """Generates a text-based market summary for a dashboard header."""
        latest_date = self.df.index[-1].date()
        soy_price = round(self.df['Soybeans_MT'].iloc[-1], 2)
        dxy_val = round(self.df['DXY'].iloc[-1], 2)
        
        # Calculate 7-day trend
        week_ago_price = self.df['Soybeans_MT'].iloc[-7]
        trend = "UP" if soy_price > week_ago_price else "DOWN"
        pct_change = round(((soy_price - week_ago_price) / week_ago_price) * 100, 2)

        summary = (
            f"--- EXECUTIVE SUMMARY ({latest_date}) ---\n"
            f"Market Status: Soybeans are currently trading at ${soy_price}/MT.\n"
            f"7-Day Trend: {trend} ({pct_change}%).\n"
            f"Macro Watch: The USD Index is at {dxy_val}. "
            f"{'Strong dollar may pressure exports.' if dxy_val > 102 else 'Weak dollar supporting export demand.'}"
        )
        return summary

# --- FINAL CONSOLIDATED EXECUTION ---
if __name__ == "__main__":
    try:
        # 1. Ingestion
        sourcer = CommodityDataSourcing()
        raw_df = sourcer.get_market_data()
        
        # 2. Engineering
        engineer = CommodityEngineering(raw_df)
        processed_df = engineer.process_pipeline()
        
        # 3. Analytics
        analytics = CommodityAnalytics(processed_df)
        report = CommodityReporter(processed_df)
        
        # --- OUTPUTS ---
        print("\n" + report.generate_summary())
        
        # Save to CSV for Portfolio Evidence
        processed_df.to_csv("commodity_intelligence_data.csv")
        print("\n[SUCCESS] Data exported to 'commodity_intelligence_data.csv' for GitHub.")
        
        # 4. Visualization
        visualizer = CommodityVisualizer(processed_df)
        visualizer.plot_price_vs_macro(commodity='Soybeans_MT')
        
    except Exception as e:
        print(f"Final Pipeline Error: {e}")