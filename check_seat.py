import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://webapi.shohoz.com/v1.0/web/booking/bus/search-trips"
SEARCH_URL = "https://www.shohoz.com/bus-tickets/booking/bus/search?fromcity=Dhaka&tocity=Lalmonirhat&doj=25-May-2026&dor="

PARAMS = {
    "from_city": "Dhaka",
    "to_city": "Lalmonirhat",
    "date_of_journey": "25-May-2026",
    "dor": ""
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Referer": "https://www.shohoz.com/",
}

TARGET_COMPANY_ID = 16  # S.R Travels (Pvt) Ltd
TARGET_BUS_TYPE = 1     # 1 = AC, 2 = Non AC

def check_seats():
    print("Checking Shohoz API...")
    resp = requests.get(API_URL, params=PARAMS, headers=HEADERS, timeout=30)

    if resp.status_code != 200:
        print(f"API error: {resp.status_code}")
        return

    data = resp.json()
    trips = data.get("data", {}).get("trips", {}).get("list", [])
    print(f"Total trips found: {len(trips)}")

    found_trips = []

    for trip in trips:
        company_id = trip.get("company_id")
        bus_type = int(trip.get("bus_type", 0))
        seats = int(trip.get("noOfSeatsAvailable", 0))
        company_name = trip.get("company_name", "")
        departure = trip.get("departure_time", "")
        bc = float(trip.get("business_class_fare") or 0)
        ec = float(trip.get("economy_class_fare") or 0)
        fare = bc if bc > 0 else ec

        if company_id == TARGET_COMPANY_ID and bus_type == TARGET_BUS_TYPE:
            print(f"  {company_name} | Departure: {departure} | Seats: {seats} | Fare: {fare}")
            if seats >= 0:
                found_trips.append({
                    "name": company_name,
                    "departure": departure,
                    "seats": seats,
                    "fare": fare
                })

    if found_trips:
        print(f"\n🎉 SEATS AVAILABLE! Sending notification...")
        send_telegram(found_trips)
    else:
        print(f"\nNo seats available for S.R Travels (AC) yet.")

def send_telegram(trips):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("Telegram secrets missing!")
        return

    trip_lines = "\n".join([
        f"🕐 {t['departure']} | {t['seats']} seat(s) | ৳{t['fare']}"
        for t in trips
    ])

    message = (
        f"🚌 *{sum(t['seats'] for t in trips)} Seat(s) Available!*\n\n"
        f"*Route:* Dhaka → Lalmonirhat\n"
        f"*Date:* 25-May-2026\n"
        f"*Operator:* S.R Travels (Pvt) Ltd\n\n"
        f"{trip_lines}\n\n"
        f"👉 [Book Now]({SEARCH_URL})"
    )

    resp = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"},
        timeout=15
    )

    if resp.status_code == 200:
        print("Telegram notification sent!")
    else:
        print(f"Telegram error: {resp.text}")
# updated
if __name__ == "__main__":
    print("Checking: Dhaka → Lalmonirhat | 25-May-2026")
    print("Target: S.R Travels (Pvt) Ltd | AC (bus_type=1)")
    print("-" * 40)
    check_seats()
