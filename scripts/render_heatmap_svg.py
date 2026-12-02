import json
from pathlib import Path
from datetime import date, timedelta

data = json.loads(
    Path("data/contributions.json").read_text(
        encoding="utf-8"
    )
)

days = data["days"]
total = data["total_contributions"]

PALETTE = [
    "#161b22",
    "#0e4429",
    "#006d32",
    "#26a641",
    "#39d353"
]

WIDTH = 900
HEIGHT = 230

SIZE = 12
GAP = 3
STEP = SIZE + GAP

START_X = 65
START_Y = 65

first = date.fromisoformat(days[0]["date"])

# Align first week with Sunday
first -= timedelta(
    days=(first.weekday() + 1) % 7
)

svg = [f'''
<svg xmlns="http://www.w3.org/2000/svg"
     width="{WIDTH}" height="{HEIGHT}"
     viewBox="0 0 {WIDTH} {HEIGHT}">

    <rect width="100%" height="100%"
          rx="10" fill="#0d1117"/>

    <text x="24" y="30"
          font-family="monospace"
          font-size="16"
          fill="#3fb950">
        $ ./contributions.sh
    </text>
''']

# Weekday labels
for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:

    y = START_Y + row * STEP + 10

    svg.append(f'''
    <text x="24" y="{y}"
          font-family="monospace"
          font-size="11"
          fill="#8b949e">{label}</text>
    ''')

previous_month = None

for day in days:

    current = date.fromisoformat(day["date"])

    offset = (current - first).days

    col = offset // 7
    row = offset % 7

    x = START_X + col * STEP
    y = START_Y + row * STEP

    level = min(day["level"], 4)
    color = PALETTE[level]

    delay = (col + row) * 0.045

    # Month labels
    if current.month != previous_month:

        svg.append(f'''
        <text x="{x}" y="55"
              font-family="monospace"
              font-size="10"
              fill="#8b949e">
            {current.strftime("%b")}
        </text>
        ''')

        previous_month = current.month

    # Animated contribution box
    svg.append(f'''
    <rect x="{x}" y="{y}"
          width="{SIZE}" height="{SIZE}"
          rx="2" fill="{color}">

        <animate attributeName="opacity"
                 from="0" to="1"
                 begin="{delay}s"
                 dur="0.3s"
                 fill="freeze"/>

        <animateTransform
                 attributeName="transform"
                 type="translate"
                 from="0 -5" to="0 0"
                 begin="{delay}s"
                 dur="0.3s"
                 fill="freeze"/>

        <title>{day["date"]}: {day["count"]} contributions</title>

    </rect>
    ''')

# Total contributions
svg.append(f'''
<text x="24" y="205"
      font-family="monospace"
      font-size="13"
      fill="#c9d1d9">
    {total:,} contributions in the last year
</text>

<text x="730" y="205"
      font-family="monospace"
      font-size="10"
      fill="#8b949e">Less</text>
''')

# Color legend
for i, color in enumerate(PALETTE):

    svg.append(f'''
    <rect x="{765 + i * 17}" y="194"
          width="13" height="13"
          rx="2" fill="{color}"/>
    ''')

svg.append('''
<text x="854" y="205"
      font-family="monospace"
      font-size="10"
      fill="#8b949e">More</text>
</svg>
''')

Path("assets").mkdir(exist_ok=True)

Path("assets/contrib-heatmap.svg").write_text(
    "\n".join(svg),
    encoding="utf-8"
)

print("Animated contribution heatmap generated!")