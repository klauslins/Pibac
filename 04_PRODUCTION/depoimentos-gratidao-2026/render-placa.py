import sys, pathlib, re
from playwright.sync_api import sync_playwright
D = pathlib.Path("/Volumes/Jessé_Lima/05_DEV/Pibac/04_PRODUCTION/depoimentos-gratidao-2026")
html = sys.argv[1]; base = html.replace(".html","")
arq = D/html

APLICA = """(mm) => {
  const f = document.querySelector('.frase');
  f.style.fontSize = mm + 'mm';
  const spans = [...f.querySelectorAll('span')];
  return { larg: Math.max(...spans.map(s=>s.scrollWidth)), alt: f.scrollHeight,
           caixaL: f.clientWidth, caixaA: f.clientHeight };
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1123,"height":794}, device_scale_factor=3.125)
    pg.goto(arq.as_uri()); pg.wait_for_timeout(600)

    # busca binaria: o maior corpo que cabe em largura (98%) e altura (100%)
    lo, hi = 5.0, 90.0
    for _ in range(26):
        meio = (lo+hi)/2
        m = pg.evaluate(APLICA, meio)
        cabe = m["larg"] <= m["caixaL"]*0.98 and m["alt"] <= m["caixaA"]
        if cabe: lo = meio
        else: hi = meio
    corpo = round(lo, 2)
    m = pg.evaluate(APLICA, corpo)
    arq.write_text(re.sub(r"(font-size:\s*)[\d.]+mm", r"\g<1>"+str(corpo)+"mm", arq.read_text(), count=1))
    pg.goto(arq.as_uri()); pg.wait_for_timeout(600)

    print("corpo final: %.2f mm" % corpo)
    print("  largura:  %.0f de %.0f px  (%.0f%% da caixa)" % (m["larg"], m["caixaL"], 100*m["larg"]/m["caixaL"]))
    print("  altura:   %.0f de %.0f px  (%.0f%% da caixa)" % (m["alt"],  m["caixaA"], 100*m["alt"]/m["caixaA"]))
    for l in pg.evaluate("[...document.querySelectorAll('.frase span')].map(s=>({t:s.textContent,r:s.getClientRects().length}))"):
        if l["r"] != 1: print("  !! QUEBROU:", l["t"])

    pg.screenshot(path=str(D/(base+".png")))
    pg.pdf(path=str(D/(base+".pdf")), width="297mm", height="210mm",
           print_background=True, margin={"top":"0","bottom":"0","left":"0","right":"0"})
    b.close()
