import os
import time
import json
import numpy as np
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
    
    # 1. Gemini identification with 4s sleep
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
        
    time.sleep(4.0) # 4 seconds rate limit pause
    
    # 2. Advanced Pillow & NumPy processing (Grayscale tones, edge background removal, autocontrast)
    try:
        img = Image.open(input_path).convert("RGB")
        img_gray = ImageOps.autocontrast(img.convert("L"), cutoff=2)
        
        arr = np.array(img_gray)
        h_dim, w_dim = arr.shape
        
        # Check border pixels to determine if background is dark or light
        border_pixels = np.concatenate([
            arr[0, :], arr[-1, :], arr[:, 0], arr[:, -1]
        ])
        mean_border = np.mean(border_pixels)
        is_dark_bg = mean_border < 80
        
        # Create RGBA
        arr_rgb = np.array(img.convert("RGB"))
        alpha = np.ones((h_dim, w_dim), dtype=np.uint8) * 255
        
        if is_dark_bg:
            # remove dark background
            mask = arr < 45
            alpha[mask] = 0
        else:
            # remove light/white background
            mask = arr > 225
            alpha[mask] = 0
            
        # Convert to grayscale RGBA
        gray_arr = np.array(img_gray)
        rgba_arr = np.dstack((gray_arr, gray_arr, gray_arr, alpha))
        
        processed_img = Image.fromarray(rgba_arr, mode="RGBA")
        
        # Crop to bounding box
        bbox = processed_img.getbbox()
        if bbox:
            processed_img = processed_img.crop(bbox)
            
        # Resize height to 64px keeping aspect ratio
        target_height = 64
        w, h = processed_img.size
        if h > 0:
            target_width = int(w * (target_height / float(h)))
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

print("Generisanje partneri.json završeno uspešno!")
