"""src/index.html + assets/ → index.html (모두 들어 있는 파일 하나). 실행: python3 tools/build.py
필요: pip install pillow fonttools brotli"""
import base64, io, json, os, re
from fontTools import subset
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 이름: (assets 안의 파일, 확대 배율, webp 품질)
ART = {'b0': ('bubbles/strawberry', 1.4, 90), 'b1': ('bubbles/blueberry', 1.4, 90), 'b2': ('bubbles/lemon', 1.4, 90), 'b3': ('bubbles/kiwi', 1.4, 90), 'b4': ('bubbles/peach', 1.4, 90), 'b5': ('bubbles/fig', 1.4, 90),
  'poster': ('main/poster', 2, 80), 'ribbon': ('main/ribbon', 1.5, 82), 'cake': ('main/cake', 1.5, 82), 'sp1': ('main/sparkle1', 1.5, 85), 'sp2': ('main/sparkle2', 1.5, 85),
  'play': ('buttons/start_blank', 2, 85), 'list': ('buttons/menu_blank', 2, 85), 'blank': ('buttons/blank', 2, 85), 'retry': ('buttons/retry', 2, 85), 'menu': ('buttons/menu', 2, 85), 'sound': ('buttons/sound', 2, 85), 'pause': ('buttons/pause_red', 2, 85),
  'board': ('background/game_board', 2, 80), 'awning': ('background/awning', 1.5, 78), 'front': ('background/pie_plate_front', 2, 85), 'navy': ('background/navy_plain', 2, 72), 'gingham': ('background/gingham', 2, 85),
  'frame': ('background/paper_frame', 1, 90), 'paper': ('background/paper', 1, 80), 'pie': ('background/pie', 2, 82)}
def data(b, t): return f'data:{t};base64,' + base64.b64encode(b).decode()
def pic(name, z, q):
    im = Image.open(f'{ROOT}/assets/{name}.png')
    if z != 1: im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, 'WEBP', quality=q, method=6, alpha_quality=95); return data(f.getvalue(), 'image/webp')
def font(name, text):
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern']; f = subset.load_font(f'{ROOT}/src/fonts/{name}', o)
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f); b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); return data(b.getvalue(), 'font/woff2')
html = open(ROOT + '/src/index.html', encoding='utf-8').read()
text = ''.join(sorted(set(html) | set(map(chr, range(32, 127)))))
html = html.replace('{{FONT_KO}}', font('SongMyung-Regular.ttf', text)).replace('{{FONT_NUM}}', font('Lobster-Regular.ttf', '0123456789,'))
html = html.replace('{{ART}}', json.dumps({k: pic(*v) for k, v in ART.items()}, indent=0))
open(ROOT + '/index.html', 'w', encoding='utf-8').write(html); print(len(html) // 1024, 'KB')
