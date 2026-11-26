from datetime import datetime
import json
import os
import time
import pandas as pd
import requests

# ১. কার্ডের ID, নাম ও OVR ম্যাপিং
cards_info = {
    "24001234": {"name": "Card Name 1", "ovr": 105},
    "24005678": {"name": "Card Name 2", "ovr": 104},
}

# ২. আপনার পাওয়া API URL টেমপ্লেট (যেখানে কার্ড ID বসবে সেখানে {card_id} দিন)
url_template = "https://renderz.app/api/player/market/30902634/{30902634}"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://renderz.app/",
}

output_file = "fc_all_cards_prices.csv"


def get_rank_price(data, rank_key, field="basePrice"):
  # JSON-এ কী (key) স্ট্রিং ("0") বা সংখ্যা (0) যেকোনোভাবে থাকতে পারে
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
      response = requests.get(url, headers=headers, timeout=15)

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
        print(f"[FAILED] {info['name']} ({card_id}): Status {response.status_code}")

    except Exception as e:
      print(f"[ERROR] {info['name']} ({card_id}): {e}")

    time.sleep(2)

  if rows:
    df = pd.DataFrame(rows)
    if not os.path.isfile(output_file):
      df.to_csv(output_file, index=False)
    else:
      df.to_csv(output_file, mode="a", header=False, index=False)
    print(f"\nমোট {len(rows)}টি কার্ডের ডাটা '{output_file}' ফাইলে যুক্ত হয়েছে।")
  else:
    print("\nকোনো ডাটা সেভ করা যায়নি।")


if __name__ == "__main__":
  fetch_prices()
