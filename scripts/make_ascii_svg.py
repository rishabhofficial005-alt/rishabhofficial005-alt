from PIL import Image
from pathlib import Path
from html import escape

RAMP = " .,:;irsXA253hMHGS#9B&@"

COLS = 150
FONT_SIZE = 6
CHAR_WIDTH = 3.6
LINE_HEIGHT = 7
PADDING = 15

# Load preprocessed image
image = Image.open("source-prepped.png").convert("L")

# Calculate character grid
width, height = image.size
rows = int((height / width) * COLS * 0.52)

image = image.resize(
    (COLS, rows),
    Image.Resampling.LANCZOS
)

# Convert pixels to ASCII characters
ascii_rows = []

for y in range(rows):
    line = ""

    for x in range(COLS):
        pixel = image.getpixel((x, y))
        index = int(pixel / 255 * (len(RAMP) - 1))
        line += RAMP[index]

    ascii_rows.append(line)

# SVG dimensions
svg_width = COLS * CHAR_WIDTH + PADDING * 2
svg_height = rows * LINE_HEIGHT + PADDING * 2

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{svg_width}" height="{svg_height}" '
    f'viewBox="0 0 {svg_width} {svg_height}">',

    '<rect width="100%" height="100%" '
    'rx="8" fill="#0d1117"/>',

    '<defs>'
]

# Create animated clipping rectangles
for i in range(rows):

    y = PADDING + i * LINE_HEIGHT
    delay = i * 0.045

    svg.append(f'''
    <clipPath id="row{i}">
        <rect x="{PADDING}" y="{y}"
              width="{COLS * CHAR_WIDTH}"
              height="{LINE_HEIGHT}">
            <animate
                attributeName="width"
                from="0"
                to="{COLS * CHAR_WIDTH}"
                begin="{delay}s"
                dur="0.5s"
                fill="freeze"/>
        </rect>
    </clipPath>
    ''')

svg.append("</defs>")

# Render ASCII text
for i, line in enumerate(ascii_rows):

    y = PADDING + i * LINE_HEIGHT + FONT_SIZE

    svg.append(f'''
    <text
        x="{PADDING}"
        y="{y}"
        font-family="monospace"
        font-size="{FONT_SIZE}"
        fill="#c9d1d9"
        xml:space="preserve"
        clip-path="url(#row{i})"
        textLength="{COLS * CHAR_WIDTH}"
        lengthAdjust="spacingAndGlyphs">
        {escape(line)}</text>
    '''.replace(f'\n        {escape(line)}', escape(line)))

svg.append("</svg>")

# Save SVG
Path("assets").mkdir(exist_ok=True)

Path("assets/portrait-ascii.svg").write_text(
    "\n".join(svg),
    encoding="utf-8"
)

print("Animated ASCII portrait generated!")