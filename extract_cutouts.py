"""
Extract Cutouts
This script creates 4 cutouts from the source images:
1. kid.png - Kid with transparent background
2. kid_background.png - Studio background without kid
3. car.png - Car with transparent background
4. city_background.png - City background without car
"""

import numpy as np
from PIL import Image
from rembg import remove
import os

def extract_subject_cutout(image_path, output_path):
    """Extract subject as transparent cutout using rembg"""
    print(f"Extracting subject from {image_path}...")
    img = Image.open(image_path)
    img_array = np.array(img)
    
    # Remove background
    cutout = remove(img_array)
    cutout_img = Image.fromarray(cutout)
    
    # Save cutout
    cutout_img.save(output_path)
    print(f"✓ Saved: {output_path}")
    return cutout_img

def extract_background_only(image_path, output_path):
    """Extract background by removing subject"""
    print(f"Extracting background from {image_path}...")
    img = Image.open(image_path)
    img_array = np.array(img)
    
    # Get subject mask
    cutout = remove(img_array)
    cutout_img = Image.fromarray(cutout)
    
    # Extract alpha channel (subject mask)
    if cutout_img.mode == 'RGBA':
        alpha = np.array(cutout_img.split()[3])
    else:
        alpha = np.zeros((img.height, img.width), dtype=np.uint8)
    
    # Create inverse mask (background only)
    background_mask = 255 - alpha
    
    # Apply mask to original image
    original_rgb = np.array(img.convert('RGB'))
    background_only = original_rgb.copy()
    
    # Blend subject area with gray/neutral color
    gray_value = np.array([200, 200, 200])  # Light gray
    for c in range(3):
        background_only[:, :, c] = np.where(
            background_mask > 128,
            background_only[:, :, c],
            gray_value[c]
        )
    
    bg_img = Image.fromarray(background_only)
    bg_img.save(output_path)
    print(f"✓ Saved: {output_path}")
    return bg_img

def main():
    # File paths
    kid_photo = "Shadow-Files/25_1107O_11974 PB + 1 - Photo Calendar B_Lamborghini HAS.JPG"
    car_photo = "Shadow-Files/B_Lamborghini Red.JPG"
    
    cutouts_dir = "cutouts"
    os.makedirs(cutouts_dir, exist_ok=True)
    
    print("=" * 60)
    print("EXTRACTING CUTOUTS FOR SHADOW GENERATOR ASSIGNMENT")
    print("=" * 60)
    
    # 1. Extract kid cutout
    extract_subject_cutout(
        kid_photo,
        os.path.join(cutouts_dir, "kid.png")
    )
    
    # 2. Extract kid's background (studio)
    extract_background_only(
        kid_photo,
        os.path.join(cutouts_dir, "kid_background.png")
    )
    
    # 3. Extract car cutout
    extract_subject_cutout(
        car_photo,
        os.path.join(cutouts_dir, "car.png")
    )
    
    # 4. Extract car's background (city)
    extract_background_only(
        car_photo,
        os.path.join(cutouts_dir, "city_background.png")
    )
    
    print("\n" + "=" * 60)
    print("✓ All cutouts created!")
    print("=" * 60)
    print("\nNow run the shadow generator with swapped subjects:")
    print("\n1. Kid in city background:")
    print('   python shadow-gen.py --foreground cutouts/kid.png --background cutouts/city_background.png --angle 45 --elevation 60 --output output_kid_in_city')
    print("\n2. Car in studio background:")
    print('   python shadow-gen.py --foreground cutouts/car.png --background cutouts/kid_background.png --angle 45 --elevation 60 --output output_car_in_studio')

if __name__ == '__main__':
    main()
