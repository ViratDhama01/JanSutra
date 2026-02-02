import os
from rembg import remove
from PIL import Image

def process_logo():
    input_path = 'src/assets/logo.png'
    output_path = 'src/assets/logo.png' # Overwrite

    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return

    print(f"Processing {input_path}...")
    
    try:
        input_image = Image.open(input_path)
        output_image = remove(input_image)
        output_image.save(output_path)
        print(f"Successfully saved to {output_path}")
    except Exception as e:
        print(f"Error processing image: {e}")

if __name__ == "__main__":
    process_logo()
