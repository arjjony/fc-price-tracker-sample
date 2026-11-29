from datetime import datetime
import json
import os
import time
from curl_cffi import requests as cffi_requests
import pandas as pd

cards_info = {
    "30902634": {"name": "Gullit", "ovr": 105},
}

url_template = "https://renderz.app/api/player/market/{30902634}"

headers = {
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://renderz.app/",
}

output_file = "fc_all_cards_prices.csv"


def get_rank_price(data, rank_key, field="basePrice"):
  rank_obj = data.get(str(rank_key)) or data.get(rank_key)
  if isinstance(rank_obj, dict):
    return rank_obj.get(field, 0)
  return 0


def fetch_prices():
  rows = []
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  for card_id, info in cards_info.items():
    url = url_template.format(card_id=card_id)

    try:
      response = cffi_requests.get(
          url, headers=headers, impersonate="chrome120", timeout=20
      )

      if response.status_code == 200:
        data = response.json()

        base_price = get_rank_price(data, 0, "basePrice")
        green_price = get_rank_price(data, 1, "basePrice")
        blue_price = get_rank_price(data, 2, "basePrice")
        purple_price = get_rank_price(data, 3, "basePrice")
        red_price = get_rank_price(data, 4, "basePrice")
        gold_price = get_rank_price(data, 5, "basePrice")

        rows.append({
            "Timestamp": now,
            "Card ID": card_id,
            "Card Name": info["name"],
            "OVR": info["ovr"],
            "Base Price": base_price,
            "Green Price": green_price,
            "Blue Price": blue_price,
            "Purple Price": purple_price,
            "Red Price": red_price,
            "Gold Price": gold_price,
            "Raw JSON": json.dumps(data),
        })
        print(
            f"[OK] {info['name']} | Base: {base_price} | Red: {red_price} |"
            f" Gold: {gold_price}"
        )

      else:
        print(
            f"[FAILED] {info['name']} ({card_id}): Status {response.status_code}"
        )

    except Exception as e:
      print(f"[ERROR] {info['name']} ({card_id}): {e}")

    time.sleep(2)

  if rows:
    df = pd.DataFrame(rows)
    if not os.path.isfile(output_file):
      df.to_csv(output_file, index=False)
    else:
      df.to_csv(output_file, mode="a", header=False, index=False)
    print(f"\nমোট {len(rows)}টি কার্ডের ডাটা '{output_file}' ফাইলে যুক্ত হয়েছে।")
  else:
    print("\nকোনো ডাটা সেভ করা যায়নি।")


if __name__ == "__main__":
  fetch_prices()
