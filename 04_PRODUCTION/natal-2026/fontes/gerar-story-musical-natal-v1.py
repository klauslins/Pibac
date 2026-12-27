from playwright.sync_api import sync_playwright
from PIL import Image
import sys, os
S = os.path.dirname(os.path.abspath(__file__))
saida = sys.argv[1]
tmp = f"{S}/_2x.png"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1080,"height":1920}, device_scale_factor=2)
    pg.goto(f"file://{S}/story.html")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=tmp)
    b.close()
im = Image.open(tmp)
im.resize((1080,1920), Image.LANCZOS).save(saida, optimize=True)
os.remove(tmp)
print(saida, Image.open(saida).size)
