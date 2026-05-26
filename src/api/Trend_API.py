from pytrends.request import TrendReq
import pandas as pd
import time

# Initialize pytrends
pytrends = TrendReq(hl='en-US', tz=330)

# Load CSV
df = pd.read_csv(r"C:\Users\ratho\OneDrive\Desktop\Analytics_Agent\analysis\Predictive_AI_System_new\Data\E-commerce_data.csv")

# Remove nulls and duplicates
products = df['ProductName'].dropna().unique()

# Create trend score column
trend_scores = []

for product in products:
    try:
        # Fetch trend data
        pytrends.build_payload(
            [product],
            timeframe='today 12-m',
            geo='IN'
        )

        data = pytrends.interest_over_time()

        if not data.empty:
            # Average trend score
            score = round(data[product].mean(), 2)
        else:
            score = 0

    except Exception as e:
        print(f"Error for {product}: {e}")
        score = None

    trend_scores.append({
        'productname': product,
        'trend_score': score
    })

    time.sleep(1)

# Convert to dataframe
trend_df = pd.DataFrame(trend_scores)

# Merge with original data
final_df = df.merge(trend_df, on='productname', how='left')

# Show final dataframe
print(final_df)