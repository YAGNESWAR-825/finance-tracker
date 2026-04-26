"""
Simple script to create an application icon
Run this before building your app
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    """Create a simple finance tracker icon"""
    # Create a 256x256 image
    size = 256
    img = Image.new('RGBA', (size, size), (44, 62, 80, 255))  # Dark blue background
    draw = ImageDraw.Draw(img)
    
    # Draw a dollar sign
    try:
        font = ImageFont.truetype("arial.ttf", 180)
    except:
        font = ImageFont.load_default()
    
    # Draw dollar sign
    text = "$"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - 20
    
    draw.text((x, y), text, fill=(52, 152, 219, 255), font=font)
    
    # Save as PNG first
    img.save('icon.png', 'PNG')
    print("✅ Created icon.png")
    
    # Try to convert to ICO (Windows)
    try:
        img.save('icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
        print("✅ Created icon.ico")
    except Exception as e:
        print(f"⚠️  Could not create .ico file: {e}")
        print("   Install Pillow: pip install Pillow")
    
    print("\n🎉 Icon created successfully!")

if __name__ == '__main__':
    try:
        create_icon()
    except ImportError:
        print("❌ PIL/Pillow not installed")
        print("   Run: pip install Pillow")
        print("   Then run this script again")