import sys
import cv2
import numpy as np
from PIL import Image, ImageOps
from rembg import remove

input_path = sys.argv[1] if len(sys.argv) > 1 else "source-photo.jpg"

image = Image.open(input_path).convert("RGBA")

# Remove background
subject = remove(image).convert("RGBA")

# Extract transparency mask
alpha = subject.getchannel("A")

# Convert to grayscale
gray = ImageOps.autocontrast(subject.convert("L"))
gray = np.array(gray)

# Improve local contrast
clahe = cv2.createCLAHE(
    clipLimit=3.0,
    tileGridSize=(8, 8)
)

enhanced = clahe.apply(gray)

# Improve visibility of darker regions
enhanced = 255 * (enhanced / 255.0) ** 0.75
enhanced = enhanced.astype(np.uint8)

result = Image.fromarray(enhanced).convert("RGBA")
result.putalpha(alpha)

# Black background
background = Image.new("RGBA", subject.size, "black")
background = Image.alpha_composite(background, result)

background.convert("L").save("source-prepped.png")

print("Improved photo preprocessing completed!")