import requests
import json
import re
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import date

USERNAME = "rishabhofficial005-alt"

URL = f"https://github.com/users/{USERNAME}/contributions"

response = requests.get(
    URL,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "en-US"
    },
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

days = []

for cell in soup.select("[data-date][data-level]"):

    day = cell["data-date"]
    level = int(cell["data-level"])

    if date.fromisoformat(day) > date.today():
        continue

    cell_id = cell.get("id")

    tooltip = soup.find(
        "tool-tip",
        attrs={"for": cell_id}
    ) if cell_id else None

    text = (
        tooltip.get_text(" ", strip=True)
        if tooltip
        else cell.get("aria-label", "")
    )

    match = re.search(
        r"([\d,]+)\s+contributions?",
        text,
        re.IGNORECASE
    )

    if match:
        count = int(match.group(1).replace(",", ""))
    elif level == 0:
        count = 0
    else:
        raise ValueError(f"Missing contribution count: {day}")

    days.append({
        "date": day,
        "level": level,
        "count": count
    })

if not days:
    raise RuntimeError("No contribution data found")

days.sort(key=lambda item: item["date"])

total = sum(day["count"] for day in days)

data = {
    "username": USERNAME,
    "total_contributions": total,
    "days": days
}

Path("data").mkdir(exist_ok=True)

Path("data/contributions.json").write_text(
    json.dumps(data, indent=4),
    encoding="utf-8"
)

print("Contribution data fetched successfully!")
print(f"Total contributions: {total}")
print(f"Calendar days: {len(days)}")