import pandas as pd
import requests

API_KEY = "JyqBgqa0H1GnzzX1bzbrqCS6mwTRyTR5"

INPUT_FILE = "annual_product_log_2024.xlsx"
OUTPUT_FILE = "products_with_holidays.csv"

# =========================================================
# READ EXCEL FILE
# =========================================================

df = pd.read_excel(INPUT_FILE)

# Clean column names
df.columns = df.columns.str.strip()

# Convert Date column
df["Date"] = pd.to_datetime(df["Date"])

# =========================================================
# GET UNIQUE YEARS
# =========================================================

years = df["Date"].dt.year.unique()

holiday_dict = {}

# =========================================================
# FETCH HOLIDAYS
# =========================================================

for year in years:

    url = "https://calendarific.com/api/v2/holidays"

    params = {
        "api_key": API_KEY,
        "country": "IN",
        "year": int(year),
        "type": "national,religious"
    }

    response = requests.get(url, params=params)

    # Check request status
    print(f"\nFetching holidays for {year}")
    print("Status Code:", response.status_code)

    data = response.json()

    # Debug API response
    print(data)

    # Safe extraction
    holidays = data.get("response", {}).get("holidays", [])

    for holiday in holidays:

        date_str = holiday["date"]["iso"]
        holiday_name = holiday["name"]

        if date_str in holiday_dict:
            holiday_dict[date_str] += ", " + holiday_name
        else:
            holiday_dict[date_str] = holiday_name

# =========================================================
# MAP HOLIDAYS TO DATAFRAME
# =========================================================

df["Holiday_Festival"] = (
    df["Date"]
    .dt.strftime("%Y-%m-%d")
    .map(holiday_dict)
    .fillna("")
)

# =========================================================
# SAVE FILE
# =========================================================

df.to_csv(OUTPUT_FILE, index=False)

print(f"\nUpdated file saved as: {OUTPUT_FILE}")