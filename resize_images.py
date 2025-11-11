from PIL import Image
import os

# Folder where your images are stored
img_folder = "static/images"

# Target sizes
sizes = {
    "banner.jpg": (1600, 900),
    "about.jpg": (800, 600),
}

# Default for gallery images
gallery_size = (800, 600)

for filename in os.listdir(img_folder):
    if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
        continue
    path = os.path.join(img_folder, filename)
    img = Image.open(path)
    
    # Pick target size
    if filename in sizes:
        target_size = sizes[filename]
    else:
        target_size = gallery_size

    # Resize and save
    img = img.convert("RGB")
    img.thumbnail(target_size)
    img.save(path, quality=85)
    print(f"✅ Resized {filename} → {target_size}")

