import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import traceback

# --- 1. DATA INGESTION ENGINE ---
class CommodityDataSourcing:
    def __init__(self, start_date="2020-01-01"):
        self.start = start_date
        self.end = datetime.now().strftime('%Y-%m-%d')
        
    def get_market_data(self):
        tickers = {
            'Wheat': 'ZW=F', 
            'Corn': 'ZC=F', 
            'Soybeans': 'ZS=F',
            'DXY': 'UUP',        
            'USDBRL=X': 'USDBRL=X'
        }
        print(f"Fetching {len(tickers)} market symbols...")
        raw_data = yf.download(list(tickers.values()), start=self.start, end=self.end)
        
        # Select price column adaptively
        if 'Adj Close' in raw_data.columns.get_level_values(0):
            df = raw_data['Adj Close']
        else:
            df = raw_data['Close']
            
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        inv_tickers = {v: k for k, v in tickers.items()}
        df = df.rename(columns=inv_tickers)
        return df.dropna(how='all').ffill().bfill()

# --- 2. DATA ENGINEERING PIPELINE ---
class CommodityEngineering:
    def __init__(self, df):
        self.df = df.copy()
        
    def process_pipeline(self):
        # Normalization: Cents/Bushel to USD/Metric Ton
        if 'Wheat' in self.df.columns: self.df['Wheat_MT'] = (self.df['Wheat'] / 100) * 36.74
        if 'Corn' in self.df.columns: self.df['Corn_MT'] = (self.df['Corn'] / 100) * 39.37
        if 'Soybeans' in self.df.columns: self.df['Soybeans_MT'] = (self.df['Soybeans'] / 100) * 36.74
            
        # Regional Insight: Price in Brazilian Real
        if 'Soybeans_MT' in self.df.columns and 'USDBRL=X' in self.df.columns:
            self.df['Soy_BRL_Price'] = self.df['Soybeans_MT'] * self.df['USDBRL=X']
        return self.df

# --- 3. ANALYTICS ENGINE ---
class CommodityAnalytics:
    def __init__(self, df):
        self.df = df
        self.elasticity = {'Wheat': 0.4, 'Corn': 0.5, 'Soybeans': 0.6}

    def simulate_supply_shock(self, commodity, shock_percent=-0.10):
        e = self.elasticity.get(commodity, 0.5)
        price_change_pred = -(1/e) * shock_percent
        current_price = self.df[f'{commodity}_MT'].iloc[-1]
        return round(current_price * (1 + price_change_pred), 2)

# --- 4. VISUALIZATION LAYER ---
class CommodityVisualizer:
    def __init__(self, df):
        self.df = df

    def plot_market_intelligence(self, commodity_mt):
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Commodity Price Trace
        fig.add_trace(
            go.Scatter(x=self.df.index, y=self.df[commodity_mt], name=f"{commodity_mt} ($/MT)",
                       line=dict(color="#2ecc71", width=2.5)),
            secondary_y=False,
        )

        # DXY Trace (USD Strength)
        fig.add_trace(
            go.Scatter(x=self.df.index, y=self.df['DXY'], name="USD Index (UUP)",
                       line=dict(color="#34495e", width=1.5, dash='dot')),
            secondary_y=True,
        )

        fig.update_layout(
            title=f"<b>{commodity_mt} Global Intelligence Dashboard</b>",
            template="plotly_white",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        fig.update_yaxes(title_text="Price ($/MT)", secondary_y=False)
        fig.update_yaxes(title_text="USD Strength (UUP)", secondary_y=True)
        fig.show()

# --- 5. EXECUTIVE REPORTING ---
def print_report(df, analytics):
    print("\n" + "="*40)
    print(" COMMODITY MARKET EXECUTIVE SUMMARY ")
    print("="*40)
    for crop in ['Wheat', 'Corn', 'Soybeans']:
        price = round(df[f'{crop}_MT'].iloc[-1], 2)
        shock = analytics.simulate_supply_shock(crop)
        print(f"{crop:8} | Current: ${price}/MT | 10% Supply Shock Est: ${shock}/MT")
    print("="*40 + "\n")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    try:
        # Run Pipeline
        source = CommodityDataSourcing()
        raw_data = source.get_market_data()
        
        engineer = CommodityEngineering(raw_data)
        final_df = engineer.process_pipeline()
        
        engine = CommodityAnalytics(final_df)
        visuals = CommodityVisualizer(final_df)
        
        # Output 1: Terminal Report
        print_report(final_df, engine)
        
        # Output 2: Interactive Charts for all Commodities
        for crop_col in ['Wheat_MT', 'Corn_MT', 'Soybeans_MT']:
            visuals.plot_market_intelligence(crop_col)
            
        # Export for GitHub
        final_df.to_csv("commodity_data_final.csv")
        print("[SUCCESS] Pipeline complete. Data saved to CSV.")

    except Exception as e:
        print(f"Critical Failure: {e}")
        traceback.print_exc()