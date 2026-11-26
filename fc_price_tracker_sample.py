from datetime import datetime
import os
import pandas as pd
import requests

# ধাপ ১ থেকে পাওয়া RenderZ API URL এখানে দিন
url = "https://renderz.app/api/player/market/30902634"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://renderz.app/",
}


def fetch_and_save():
  try:
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
      data = response.json()

      # দ্রষ্টব্য: RenderZ-এর JSON স্ট্রাকচার অনুযায়ী নিচের অংশটি পরিবর্তন করতে হতে পারে
      card_name = data.get("name", "Card")
      base_price = data.get("price", 0)

      now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

      df = pd.DataFrame({
          "Timestamp": [now],
          "Card Name": [card_name],
          "Market Price": [base_price],
      })

      file_name = "fc_mobile_prices.csv"
      if not os.path.isfile(file_name):
        df.to_csv(file_name, index=False)
      else:
        df.to_csv(file_name, mode="a", header=False, index=False)

      print("Success:", now, base_price)
    else:
      print("Failed with status:", response.status_code)
  except Exception as e:
    print("Error:", e)


if __name__ == "__main__":
  fetch_and_save()
