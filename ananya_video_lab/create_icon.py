"""
Run this script ONCE to create the app icon.
Usage: python create_icon.py
"""
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    
    os.makedirs("assets", exist_ok=True)
    
    sizes = [16, 32, 48, 64, 128, 256]
    images = []
    
    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Background circle
        margin = size // 10
        draw.ellipse([margin, margin, size - margin, size - margin],
                     fill="#B71C1C")
        
        # Inner circle
        m2 = size // 5
        draw.ellipse([m2, m2, size - m2, size - m2],
                     fill="#7F0000")
        
        # Camera icon (simplified)
        cx, cy = size // 2, size // 2
        cam_w = int(size * 0.45)
        cam_h = int(size * 0.3)
        cam_x = cx - cam_w // 2
        cam_y = cy - cam_h // 2
        
        draw.rectangle([cam_x, cam_y, cam_x + cam_w, cam_y + cam_h],
                        fill="#D4AF37", outline="#FFFFFF", width=max(1, size//32))
        
        # Lens
        lens_r = int(size * 0.12)
        draw.ellipse([cx - lens_r, cy - lens_r, cx + lens_r, cy + lens_r],
                     fill="#1A1A1A", outline="#FFFFFF", width=max(1, size//32))
        
        images.append(img)
    
    # Save as ICO
    images[0].save("assets/app_icon.ico", format="ICO",
                   sizes=[(s, s) for s in sizes],
                   append_images=images[1:])
    
    print("✅ Icon created: assets/app_icon.ico")

except ImportError:
    print("❌ Pillow not installed. Run: pip install Pillow")
    print("   Or use build_noicon.bat to build without icon.")
except Exception as e:
    print(f"❌ Error: {e}")
    print("   Use build_noicon.bat to build without icon.")
