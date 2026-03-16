Global Commodity Intelligence Dashboard (GCID)
A multi-layered data engineering and analytics pipeline designed to track agricultural commodity fundamentals against macroeconomic indicators. This tool automates the ingestion of global price data, normalizes disparate units, and models supply-side shocks using price elasticity of demand.

🚀 Key Technical Features
1. Robust Data Ingestion & Recovery
Adaptive Extraction: Implements an adaptive selection layer to handle inconsistencies in the yfinance API (e.g., toggling between Adj Close and Close based on availability).

Resilient Symbols: Utilizes liquid ETF proxies (e.g., UUP) for macroeconomic indicators when primary index feeds are unstable.

Automated Cleaning: Handles time-series alignment using forward-filling logic to synchronize 24/7 exchange rates with trading-session commodity futures.

2. Commodity Data Engineering
Unit Normalization: Converts US-standard "Cents per Bushel" into the international trade standard "USD per Metric Ton."

Conversion Factors Used: Wheat/Soybeans (36.74), Corn (39.37).

Cross-Currency Valuation: Calculates the Real-Adjusted Price to visualize purchasing power parity for major exporters (e.g., Brazil).

3. Analytics & "What-If" Modeling
Supply Shock Simulation: Uses a Price Elasticity of Demand (e) model to predict price spikes:

%ΔPrice=−( 
e
1
​	
 )×%ΔQuantity
Macro Correlation: Overlays the US Dollar Index (DXY) to analyze the inverse relationship between USD strength and export demand.

🛠️ Tech Stack
Language: Python 3.13

Data Science: Pandas, NumPy

Financial APIs: YFinance

Visualization: Plotly (Interactive Dual-Axis Charts)

📊 Sample Output
The dashboard generates interactive time-series visualizations showing:

Price vs. DXY: Identifying periods where currency strength suppresses commodity value.

Global Supply Scenarios: Real-time calculation of predicted prices in the event of a 10% global crop failure.

⚙️ Setup & Usage
Clone the Repo:

Bash
git clone https://github.com/yourusername/GCID.git
cd GCID
Install Dependencies:

Bash
pip install yfinance pandas plotly
Run the Dashboard:

Bash
python commodity_dashboard.py