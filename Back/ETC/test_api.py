
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))
TTB_KEY = os.getenv("ALADIN_TTB_KEY", "")

# Fallback for .env parsing if os.getenv fails
if not TTB_KEY:
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'), 'r', encoding='utf-8') as f:
            for line in f:
                if "TTB_KEY" in line and "=" in line:
                    TTB_KEY = line.split('=')[1].strip().strip('"').strip("'")
                    break
    except:
        pass

print(f"Key: {TTB_KEY[:5]}...")

url = "http://www.aladin.co.kr/ttb/api/ItemList.aspx"
params = {
    'ttbkey': TTB_KEY,
    'QueryType': 'Bestseller',
    'MaxResults': 10,
    'start': 1,
    'SearchTarget': 'Book',
    'output': 'js',
    'Version': '20131101',
    'Year': 2024,
    'Month': 1,
    'Week': 1
}

res = requests.get(url, params=params)
print(f"Status: {res.status_code}")
data = res.json()
if 'item' in data:
    print(f"Found {len(data['item'])} items.")
    for item in data['item'][:2]:
        print(f" - {item.get('title')}")
else:
    print("No items found.")
    print(data)
