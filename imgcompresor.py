from PIL import Image
import os

INPUT_DIR = "."       # پوشه فعلی (جایی که تصاویر هستند)
OUTPUT_DIR = "optimized"
MAX_WIDTH = 1920      # عرض حداکثر (None = بدون تغییر)
QUALITY = 75          # کیفیت خروجی (60-80 مناسب وب)

os.makedirs(OUTPUT_DIR, exist_ok=True)

#!/usr/bin/env python3
import sys
import subprocess
import importlib

def ensure_pillow():
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow نصب نیست؛ در حال نصب (با pip --user)...")
        cmd = [sys.executable, "-m", "pip", "install", "--user", "pillow"]
        try:
            subprocess.check_call(cmd)
        except Exception as e:
            print(f"نصب pillow شکست خورد: {e}")
            sys.exit(1)

ensure_pillow()

from PIL import Image, features
import os

INPUT_DIR = "."       # پوشه فعلی (جایی که تصاویر هستند)
OUTPUT_DIR = "optimized"
MAX_WIDTH = 1920      # عرض حداکثر (None = بدون تغییر)
QUALITY = 75          # کیفیت خروجی (60-80 مناسب وب)

os.makedirs(OUTPUT_DIR, exist_ok=True)

if not features.check("webp"):
    print("هشدار: pillow بدون پشتیبانی WebP نصب شده است. خروجی WebP ممکن است شکست بخورد.")

total_original_size = 0
total_compressed_size = 0
processed_count = 0

for filename in os.listdir(INPUT_DIR):
    if filename.lower().endswith((".jpg", ".jpeg", ".png")):
        input_path = os.path.join(INPUT_DIR, filename)
        output_path = os.path.join(
            OUTPUT_DIR,
            os.path.splitext(filename)[0] + ".webp"
        )

        try:
            # اندازه فایل اصلی
            original_size = os.path.getsize(input_path)
            
            img = Image.open(input_path).convert("RGB")

            if MAX_WIDTH and img.width > MAX_WIDTH:
                ratio = MAX_WIDTH / img.width
                new_size = (MAX_WIDTH, int(img.height * ratio))
                # استفاده از Image.Resampling.LANCZOS برای نسخه‌های جدید PIL
                try:
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                except AttributeError:
                    img = img.resize(new_size, Image.LANCZOS)

            img.save(output_path, "WEBP", quality=QUALITY, optimize=True)
            
            # اندازه فایل فشرده شده
            compressed_size = os.path.getsize(output_path)
            reduction = ((original_size - compressed_size) / original_size) * 100
            
            total_original_size += original_size
            total_compressed_size += compressed_size
            processed_count += 1
            
            print(f"✔ {filename} -> {os.path.basename(output_path)}")
            print(f"  {original_size/1024:.1f} KB -> {compressed_size/1024:.1f} KB ({reduction:.1f}% کاهش)")
            
        except Exception as e:
            print(f"✖ خطا در پردازش {filename}: {e}")

if processed_count > 0:
    total_reduction = ((total_original_size - total_compressed_size) / total_original_size) * 100
    print(f"\n{'='*50}")
    print(f"تعداد فایل‌های پردازش شده: {processed_count}")
    print(f"حجم کل قبل: {total_original_size/1024/1024:.2f} MB")
    print(f"حجم کل بعد: {total_compressed_size/1024/1024:.2f} MB")
    print(f"کاهش کل: {total_reduction:.1f}%")
else:
    print("هیچ تصویری برای پردازش یافت نشد!")

