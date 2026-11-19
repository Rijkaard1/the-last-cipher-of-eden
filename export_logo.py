"""Exports the chosen logo (Cipher Wheel) to PNG sizes and a Windows .ico in ./logo_final
Run:  python export_logo.py
"""
import os, shutil
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
import pypdfium2 as pdfium
from PIL import Image

SRC = "logos/logo_2_cipher_wheel.svg"
OUT = "logo_final"
os.makedirs(OUT, exist_ok=True)
shutil.copy(SRC, os.path.join(OUT, "eden_logo.svg"))

renderPDF.drawToFile(svg2rlg(SRC), os.path.join(OUT, "_tmp.pdf"))
pdf = pdfium.PdfDocument(os.path.join(OUT, "_tmp.pdf"))
# render large with a transparent background, then scale down for clean edges
big = pdf[0].render(scale=4, fill_color=(0, 0, 0, 0)).to_pil().convert("RGBA")
big = big.resize((2048, 2048), Image.LANCZOS)
pdf.close()
os.remove(os.path.join(OUT, "_tmp.pdf"))

for size in (1024, 512, 256, 128, 64, 48, 32, 16):
    big.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f"eden_logo_{size}.png"))
big.resize((256, 256), Image.LANCZOS).save(
    os.path.join(OUT, "eden_logo.ico"), sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print(sorted(os.listdir(OUT)))
print("corner pixel alpha:", big.getpixel((2, 2))[3], " centre alpha:", big.getpixel((1024, 1024))[3])
