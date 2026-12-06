import os
import json
from PIL import Image, ImageOps

source_root = "./sortirano_novo"
prod_dir = "./public/images/proizvodi"
gal_dir = "./public/images/galerija"

os.makedirs(prod_dir, exist_ok=True)
os.makedirs(gal_dir, exist_ok=True)

# Clear old images
for f in os.listdir(prod_dir):
    if f.endswith('.webp'):
        os.remove(os.path.join(prod_dir, f))
for f in os.listdir(gal_dir):
    if f.endswith('.webp'):
        os.remove(os.path.join(gal_dir, f))

cat_mapping = {
    "odeca": {"name": "Odeća", "subs": {"majice": "Majice", "duksevi": "Duksevi", "helanke": "Helanke", "pidzame": "Pidžame", "rolke": "Rolke"}},
    "sportska_oprema": {"name": "Sportska oprema", "subs": {"trenerke": "Trenerke", "sortsevi": "Šortsevi", "dresovi": "Dresovi", "kacketi": "Kačketi"}},
    "deciji_program": {"name": "Dečiji program", "subs": {"za_bebe": "Za bebe", "za_decu": "Za decu"}},
    "radni_program": {"name": "Radni program", "subs": {"radna_odela": "Radna odela", "kecelje": "Kecelje"}},
    "ostalo": {"name": "Ostalo", "subs": {"peskiri": "Peškiri", "torbe": "Torbe", "prekrivaci": "Prekrivači", "kape": "Kape", "prsluci": "Prsluci"}},
    "usluge": {"name": "Usluge", "subs": {"vez": "Vez", "stampa": "Štampa"}}
}

products = []
gallery = []

sku_counter = 1

# Process gallery first
gal_source = os.path.join(source_root, "galerija")
if os.path.exists(gal_source):
    gal_files = sorted([f for f in os.listdir(gal_source) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
    for idx, fname in enumerate(gal_files):
        src_path = os.path.join(gal_source, fname)
        out_name = f"galerija_{idx+1:03d}.webp"
        out_path = os.path.join(gal_dir, out_name)
        try:
            img = Image.open(src_path)
            img = ImageOps.exif_transpose(img)
            img.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
            img.save(out_path, "WEBP", quality=78, method=4)
            gallery.append(f"/images/galerija/{out_name}")
        except Exception as e:
            print(f"Error processing gallery image {fname}: {e}")

# Process categories
for main_key, main_val in cat_mapping.items():
    main_path = os.path.join(source_root, main_key)
    if not os.path.exists(main_path):
        continue
    for sub_key, sub_name in main_val["subs"].items():
        sub_path = os.path.join(main_path, sub_key)
        if not os.path.exists(sub_path):
            continue
        sub_files = sorted([f for f in os.listdir(sub_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
        for idx, fname in enumerate(sub_files):
            src_path = os.path.join(sub_path, fname)
            out_name = f"{sub_key}_{idx+1:03d}.webp"
            out_path = os.path.join(prod_dir, out_name)
            try:
                img = Image.open(src_path)
                img = ImageOps.exif_transpose(img)
                img.thumbnail((900, 900), Image.Resampling.LANCZOS)
                img.save(out_path, "WEBP", quality=78, method=4)
                
                sku = f"RT-{sku_counter:03d}"
                sku_counter += 1
                
                title = f"{sub_name} — Model {idx+1:02d}"
                desc = f"Visokokvalitetan proizvod iz kategorije {main_val['name']} ({sub_name}) izrađen od pažljivo biranih prirodnih materijala. RozaTex."
                
                gramaza = "380g/m²" if main_key in ["sportska_oprema", "odeca"] else "300g/m²"
                materijal = "100% čist pamuk i likra" if main_key in ["odeca", "sportska_oprema"] else "100% prirodni pamuk"
                
                products.append({
                    "id": sku_counter - 1,
                    "sku": sku,
                    "title": title,
                    "mainCategory": main_key,
                    "mainCategoryName": main_val["name"],
                    "category": sub_key,
                    "categoryName": sub_name,
                    "image": f"/images/proizvodi/{out_name}",
                    "description": desc,
                    "gramaza": gramaza,
                    "materijal": materijal,
                    "price": "Na upit (B2C / B2B)"
                })
            except Exception as e:
                print(f"Error processing product {fname}: {e}")

with open("src/data/products.json", "w", encoding="utf-8") as f:
    json.dump(products, f, ensure_ascii=False, indent=2)

with open("src/data/galerija.json", "w", encoding="utf-8") as f:
    json.dump(gallery, f, ensure_ascii=False, indent=2)

print(f"Processed {len(products)} products and {len(gallery)} gallery images successfully!")
