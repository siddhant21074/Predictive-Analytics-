# This program fetches and displays the weather information for a given city using the wttr.in service.
# The user is prompted to enter a city name, and the program makes an HTTP GET request to the wttr.in API 
# to retrieve the weather data. The response is then printed to the console.

import pandas as pd
import requests

city = input("Enter city name: ")

# Weather condition
condition_url = f"https://wttr.in/{city}?format=%C"
condition = requests.get(condition_url).text

# Temperature
temp_url = f"https://wttr.in/{city}?format=%t"
temperature = requests.get(temp_url).text

# Read CSV
df = pd.read_excel("product_records_10.xlsx")

# Add columns
df["Weather Type"] = condition
df["Temperature"] = temperature

# Save CSV
df.to_csv("updated_products.csv", index=False)

print("CSV updated successfully!")