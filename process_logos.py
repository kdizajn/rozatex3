import os
import time
import json
from PIL import Image, ImageOps, ImageEnhance
from google import genai

client = genai.Client()

input_dir = "./logo-saradnici"
output_dir = "./public/images/partneri"
os.makedirs(output_dir, exist_ok=True)

partners = []

files = sorted([f for f in os.listdir(input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])

print(f"Pronađeno {len(files)} logotipa za obradu.")

for filename in files:
    input_path = os.path.join(input_dir, filename)
    base_name = os.path.splitext(filename)[0]
    output_filename = base_name.lower().replace("_", "-") + ".webp"
    output_path = os.path.join(output_dir, output_filename)
    
    print(f"Obrada: {filename} ...")
    
    # 1. Gemini identification
    official_name = base_name.replace("-", " ").replace("_", " ")
    try:
        with open(input_path, "rb") as f:
            image_bytes = f.read()
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                image_bytes,
                "Pogledaj ovu sliku grba ili logotipa sportskog kluba, firme, opštine ili udruženja. Vrati ISKLJUČIVO tačan zvanični naziv na srpskom jeziku (ćirilica ili latinica, ali u latinici sa ispravnim našim slovima š, đ, ž, č, ć). Bez ikakvog dodatnog teksta, objašnjenja ili navodnika. Samo tačan naziv."
            ]
        )
        if response and response.text:
            gemini_name = response.text.strip().replace('"', '').replace("'", "")
            if gemini_name and len(gemini_name) < 50:
                official_name = gemini_name
    except Exception as e:
        print(f"Greška sa Gemini API za {filename}: {e}")
        
    time.sleep(1.5) # Rate limit avoidance
    
    # 2. Pillow image processing
    try:
        img = Image.open(input_path).convert("RGBA")
        
        # Trim white/dark background to make transparent
        # Simple thresholding / background removal for clean logos
        data = img.getdata()
        new_data = []
        
        # Sample corners to determine background color (white or dark)
        top_left = img.getpixel((0, 0))
        is_dark_bg = (top_left[0] < 50 and top_left[1] < 50 and top_left[2] < 50)
        
        for item in data:
            # item is (r, g, b, a)
            r, g, b, a = item
            if a < 200:
                new_data.append((255, 255, 255, 0))
                continue
                
            if is_dark_bg:
                # remove dark background
                if r < 60 and g < 60 and b < 60:
                    new_data.append((255, 255, 255, 0))
                else:
                    # convert to monochrome dark text color #2B2325 (43, 35, 37)
                    # Use luminance to preserve alpha/shading or convert directly to #2B2325 silhouette/grayscale
                    gray = int(0.299 * r + 0.587 * g + 0.114 * b)
                    alpha = 255 - gray if gray < 240 else 0
                    new_data.append((43, 35, 37, 255 if alpha > 50 else 0))
            else:
                # remove light/white background
                if r > 220 and g > 220 and b > 220:
                    new_data.append((255, 255, 255, 0))
                else:
                    # convert to solid #2B2325 with proper alpha
                    gray = int(0.299 * r + 0.587 * g + 0.114 * b)
                    alpha = 255 - gray
                    new_data.append((43, 35, 37, 255))
                    
        img.putdata(new_data)
        
        # Crop to bounding box of non-transparent pixels
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
            
        # Resize height to 64px preserving aspect ratio
        target_height = 64
        w, h = img.size
        target_width = int(w * (target_height / float(h)))
        img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # Save as webp
        img.save(output_path, "WEBP", quality=90)
        
        partners.json_entry = {
            "name": official_name,
            "image": f"/images/partneri/{output_filename}"
        }
        partners.append(partners.json_entry)
        print(f"Uspešno obrađeno: {official_name} -> {output_filename}")
        
    except Exception as e:
        print(f"Greška u Pillow obradi za {filename}: {e}")

# Save partners.json
with open("src/data/partneri.json", "w", encoding="utf-8") as f:
    json.dump(partners, f, ensure_ascii=False, indent=2)

print("Generisanje partneri.json završeno!")
