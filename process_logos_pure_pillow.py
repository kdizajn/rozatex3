import os
import time
import json
from PIL import Image, ImageOps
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
    clean_key = base_name.lower().replace("_", "-").replace("'", "")
    output_filename = clean_key + ".webp"
    output_path = os.path.join(output_dir, output_filename)
    
    print(f"Obrada: {filename} ...")
    
    official_name = base_name.replace("-", " ").replace("_", " ").title()
    try:
        with open(input_path, "rb") as f:
            image_bytes = f.read()
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                image_bytes,
                "Pogledaj ovu sliku grba ili logotipa sportskog kluba, firme, opštine ili udruženja. Vrati ISKLJUČIVO tačan zvanični naziv na srpskom jeziku sa ispravnim našim slovima (š, đ, ž, č, ć). Bez ikakvog dodatnog teksta, objašnjenja ili navodnika. Samo tačan naziv."
            ]
        )
        if response and response.text:
            gemini_name = response.text.strip().replace('"', '').replace("'", "")
            if gemini_name and len(gemini_name) < 60:
                official_name = gemini_name
    except Exception as e:
        print(f"Gemini greška za {filename}: {e}")
        
    time.sleep(4.0)
    
    try:
        img = Image.open(input_path).convert("RGB")
        img_gray = ImageOps.autocontrast(img.convert("L"), cutoff=2)
        
        # Determine background from corners
        w, h = img_gray.size
        corners = [
            img_gray.getpixel((0, 0)),
            img_gray.getpixel((w - 1, 0)),
            img_gray.getpixel((0, h - 1)),
            img_gray.getpixel((w - 1, h - 1))
        ]
        mean_corner = sum(corners) / 4.0
        is_dark_bg = mean_corner < 80
        
        # Build alpha channel
        pixels = img_gray.load()
        alpha = Image.new("L", img_gray.size, 255)
        alpha_pixels = alpha.load()
        
        for y in range(h):
            for x in range(w):
                p = pixels[x, y]
                if is_dark_bg:
                    if p < 45:
                        alpha_pixels[x, y] = 0
                else:
                    if p > 225:
                        alpha_pixels[x, y] = 0
                        
        processed_img = Image.merge("LA", (img_gray, alpha)).convert("RGBA")
        
        bbox = processed_img.getbbox()
        if bbox:
            processed_img = processed_img.crop(bbox)
            
        target_height = 64
        pw, ph = processed_img.size
        if ph > 0:
            target_width = int(pw * (target_height / float(ph)))
            processed_img = processed_img.resize((target_width, target_height), Image.Resampling.LANCZOS)
            
        processed_img.save(output_path, "WEBP", quality=90)
        
        partners.append({
            "name": official_name,
            "image": f"/images/partneri/{output_filename}"
        })
        print(f"Uspešno: {official_name} -> {output_filename}")
        
    except Exception as e:
        print(f"Greška u obradi slike {filename}: {e}")

with open("src/data/partneri.json", "w", encoding="utf-8") as f:
    json.dump(partners, f, ensure_ascii=False, indent=2)

print("Završeno! partneri.json sačuvan.")
