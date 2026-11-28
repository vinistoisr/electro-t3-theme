"""Render test frames of the Electro background in headless Chrome.
1) inline SVG, animations seeked to given times -> PNGs
2) mini SVG used as CSS background-image, real time -> proves animations run inside a background image
"""
import sys, os, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gen

OUT = os.path.join(gen.OUT, "frames")
os.makedirs(OUT, exist_ok=True)
svg = open(os.path.join(gen.OUT, 'electro.svg'), encoding='utf8').read()
times = [float(t) for t in sys.argv[1:]] or [60, 200, 404, 420, 455, 478, 485, 700, 890, 1300]

PAGE = """<!doctype html><html><body style='margin:0;background:%s'>
<div style='width:1600px;height:900px;position:relative;overflow:hidden'>
<div id='bg' style='position:absolute;inset:0;opacity:%s'>%s</div></div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1600, 'height': 900})
    for mode, bgc, op in (('dark', '#141414', '1'), ('light', '#f6f6f6', '1')):
        pg.set_content(PAGE % (bgc, op, svg.replace("<svg ", "<svg width='1600' height='900' ")))
        n = pg.evaluate("document.getAnimations().length")
        print(mode, 'animations', n)
        for t in times if mode == 'dark' else times[2:3]:
            pg.evaluate("t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}}", t)
            pg.screenshot(path=os.path.join(OUT, '%s_%04d.png' % (mode, t)))
    # background-image check with a fast mini SVG
    mini = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 100'><style>"
            "path{fill:none;stroke:rgb(255,0,0);stroke-width:6;stroke-dasharray:1 2;animation:w 3s linear infinite both;"
            "animation-delay:calc(var(--o) + sibling-index()*var(--s))}"
            "@keyframes w{0%{stroke-dashoffset:1}20%,100%{stroke-dashoffset:0}}</style>"
            "<g style='--o:0s;--s:.6s'><path pathLength='1' d='M10 20h180'/><path pathLength='1' d='M10 50h180'/><path pathLength='1' d='M10 80h180'/></g></svg>")
    uri = gen.to_uri(mini)
    pg.set_content("<div style='width:400px;height:200px;background:url(\"%s\") center/cover'></div>" % uri)
    t0 = time.time()
    for i in range(4):
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'bgtest_%d.png' % i), clip={'x': 0, 'y': 0, 'width': 400, 'height': 200})
    b.close()
print('done')
