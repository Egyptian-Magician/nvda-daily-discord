import os
import requests
import yfinance as yf
from datetime import datetime


def get_nvda_data():
    ticker = yf.Ticker("NVDA")
    info = ticker.info

    price = info.get("currentPrice") or info.get("regularMarketPrice")
    prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
    change = price - prev_close
    change_pct = (change / prev_close) * 100

    return {
        "price": price,
        "change": change,
        "change_pct": change_pct,
        "open": info.get("open") or info.get("regularMarketOpen"),
        "high": info.get("dayHigh") or info.get("regularMarketDayHigh"),
        "low": info.get("dayLow") or info.get("regularMarketDayLow"),
        "volume": info.get("volume") or info.get("regularMarketVolume"),
        "avg_volume": info.get("averageVolume"),
        "market_cap": info.get("marketCap"),
        "week_52_high": info.get("fiftyTwoWeekHigh"),
        "week_52_low": info.get("fiftyTwoWeekLow"),
    }


def format_market_cap(n):
    if n >= 1_000_000_000_000:
        return f"${n / 1_000_000_000_000:.2f}T"
    if n >= 1_000_000_000:
        return f"${n / 1_000_000_000:.2f}B"
    return f"${n / 1_000_000:.2f}M"


def post_to_discord(data):
    webhook_url = os.environ["DISCORD_WEBHOOK_URL"]

    is_up = data["change"] >= 0
    color = 0x00C851 if is_up else 0xFF4444
    arrow = "▲" if is_up else "▼"
    today = datetime.now().strftime("%B %d, %Y")

    embed = {
        "title": "NVDA Daily Update",
        "description": (
            f"**${data['price']:.2f}** {arrow} "
            f"{data['change']:+.2f} ({data['change_pct']:+.2f}%)"
        ),
        "color": color,
        "fields": [
            {"name": "Open",        "value": f"${data['open']:.2f}",              "inline": True},
            {"name": "High",        "value": f"${data['high']:.2f}",              "inline": True},
            {"name": "Low",         "value": f"${data['low']:.2f}",               "inline": True},
            {"name": "Volume",      "value": f"{data['volume']:,}",               "inline": True},
            {"name": "Avg Volume",  "value": f"{data['avg_volume']:,}",           "inline": True},
            {"name": "Market Cap",  "value": format_market_cap(data['market_cap']), "inline": True},
            {"name": "52W High",    "value": f"${data['week_52_high']:.2f}",      "inline": True},
            {"name": "52W Low",     "value": f"${data['week_52_low']:.2f}",       "inline": True},
        ],
        "footer": {"text": f"NVIDIA Corporation • {today}"},
    }

    response = requests.post(webhook_url, json={"embeds": [embed]})
    response.raise_for_status()
    print(f"Posted: NVDA ${data['price']:.2f} ({data['change_pct']:+.2f}%)")


if __name__ == "__main__":
    data = get_nvda_data()
    post_to_discord(data)
