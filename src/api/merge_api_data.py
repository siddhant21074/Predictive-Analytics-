import pandas as pd
import requests
import time
from pytrends.request import TrendReq


CITY = "Mumbai"

API_KEY = "JyqBgqa0H1GnzzX1bzbrqCS6mwTRyTR5"

INPUT_FILE = r"C:/Users/ratho/OneDrive/Desktop/Analytics_Agent/analysis/Predictive_AI_System_new/Data/E-commerce_data.csv"
df = pd.read_csv(INPUT_FILE)

# Clean column names
df.columns = df.columns.str.strip()

# Convert Date column
df["DateAdded"] = pd.to_datetime(df["DateAdded"])

# WEATHER DATA
weather_base = f"https://wttr.in/{CITY}"

weather_params = {
    "condition": "%C",
    "temperature": "%t"
}

weather_data = {}

for key, fmt in weather_params.items():

    response = requests.get(
        f"{weather_base}?format={fmt}",
        timeout=10
    )

    weather_data[key] = response.text.strip()

# Add weather columns
df["Weather Type"] = weather_data["condition"]
df["Temperature"] = weather_data["temperature"]

# HOLIDAY & FESTIVAL DATA
years = df["DateAdded"].dt.year.unique()

holiday_dict = {}

url = "https://calendarific.com/api/v2/holidays"

for year in years:

    params = {
        "api_key": API_KEY,
        "country": "IN",
        "year": int(year),
        "type": "national,religious"
    }

    try:

        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()

        holidays = (
            response.json()
            .get("response", {})
            .get("holidays", [])
        )

        for holiday in holidays:

            date_str = holiday["date"]["iso"]
            holiday_name = holiday["name"]

            holiday_dict.setdefault(date_str, []).append(holiday_name)

        print(f"Fetched holidays for {year}")

    except Exception as e:
        print(f"Error fetching holidays for {year}: {e}")

# Convert holiday list -> string
holiday_dict = {
    k: ", ".join(v)
    for k, v in holiday_dict.items()
}

df["Holiday_Festival"] = (
    df["DateAdded"]
    .dt.strftime("%Y-%m-%d")
    .map(holiday_dict)
    .fillna("None")
)

# GOOGLE TREND SCORE
pytrends = TrendReq(hl='en-US', tz=330)

products = df['ProductName'].dropna().unique()

trend_scores = []

for product in products:

    try:

        pytrends.build_payload(
            [product],
            timeframe='today 12-m',
            geo='IN'
        )

        data = pytrends.interest_over_time()

        if not data.empty:
            score = round(data[product].mean(), 2)
        else:
            score = 0

    except Exception as e:

        print(f"Error for {product}: {e}")
        score = None

    trend_scores.append({
        'ProductName': product,
        'trend_score': score
    })

    time.sleep(1)

# Trend dataframe
trend_df = pd.DataFrame(trend_scores)

# MERGE TREND SCORE

updated_df = df.merge(
    trend_df,
    on='ProductName',
    how='left'
)

# MOVE trend_score COLUMN
# AFTER Holiday_Festival

cols = list(updated_df.columns)

cols.remove("trend_score")

holiday_index = cols.index("Holiday_Festival")

cols.insert(holiday_index + 1, "trend_score")

updated_df = updated_df[cols]

# FINAL OUTPUT
print(updated_df.head())
