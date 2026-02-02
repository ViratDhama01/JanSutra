import os
from PIL import Image
import shutil
import subprocess

def create_icns(source_png, output_icns):
    iconset_name = "logo.iconset"
    if os.path.exists(iconset_name):
        shutil.rmtree(iconset_name)
    os.makedirs(iconset_name)

    img = Image.open(source_png)

    # List of tuples: (name, side_length)
    sizes = [
        ("icon_16x16.png", 16),
        ("icon_16x16@2x.png", 32),
        ("icon_32x32.png", 32),
        ("icon_32x32@2x.png", 64),
        ("icon_128x128.png", 128),
        ("icon_128x128@2x.png", 256),
        ("icon_256x256.png", 256),
        ("icon_256x256@2x.png", 512),
        ("icon_512x512.png", 512),
        ("icon_512x512@2x.png", 1024),
    ]

    for filename, size in sizes:
        resized_img = img.resize((size, size), Image.Resampling.LANCZOS)
        resized_img.save(os.path.join(iconset_name, filename))

    print(f"Generated iconset: {iconset_name}")

    # Use iconutil to convert to icns
    try:
        subprocess.run(["iconutil", "-c", "icns", iconset_name, "-o", output_icns], check=True)
        print(f"Successfully created {output_icns}")
    except Exception as e:
        print(f"Error converting to icns: {e}")
    finally:
        # Cleanup
        if os.path.exists(iconset_name):
            shutil.rmtree(iconset_name)

if __name__ == "__main__":
    create_icns("src/assets/logo.png", "src/assets/logo.icns")
