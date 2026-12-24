"""src/index.html + assets/ → index.html (모두 들어 있는 파일 하나). 실행: python3 tools/build.py
필요: pip install pillow fonttools brotli"""
import base64, io, json, os, re
from fontTools import subset
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 이름: (assets 안의 파일, 확대 배율, webp 품질)
ART = {**{f'b{i}': ('bubbles/' + n, 1, 90) for i, n in enumerate(['strawberry', 'blueberry', 'lemon', 'kiwi', 'peach', 'fig'])},
  'poster': ('main/poster', 2, 80), 'cake': ('main/cake', 2, 84), 'sparkle': ('main/sparkle', 1, 90), 'ribbon': ('parts/ribbon', 1.5, 82),
  'start': ('buttons/start', 2, 85), 'next': ('buttons/next', 2, 85), 'resume': ('buttons/resume', 2, 85), 'home': ('buttons/home', 1.5, 85), 'install': ('buttons/install', 1.5, 85), 'retry': ('buttons/retry', 1.5, 85), 'menu': ('buttons/menu', 1.5, 85), 'pause': ('buttons/pause', 1.5, 88), 'sound': ('buttons/sound', 1.5, 88),
  'sbg': ('stage/stage_bg', 1, 80), 'tile': ('stage/tile_open', 1, 90), 'lock': ('stage/tile_lock', 1, 90), 'son': ('stage/star_on', 1, 92), 'soff': ('stage/star_off', 1, 92), 'arrow': ('stage/arrow', 1, 90), 'don': ('stage/dot_on', 1, 92), 'doff': ('stage/dot_off', 1, 92), **{f'n{d}': (f'stage/num_{d}', 1, 92) for d in range(10)},
  'prays': ('props/pie_rays', 2, 85), 'pie': ('props/pie', 2, 84), 'pitcher': ('props/pitcher', 2, 85), 'berries': ('props/strawberry_bowl', 2, 85), 'plate': ('props/plate', 2, 85), 'bowl': ('parts/bowl', 2, 88), 'saucer': ('parts/saucer', 2, 88),
  'board': ('parts/board', 1, 80), 'awning': ('parts/awning_long', 1.5, 78), 'gingham': ('parts/gingham_tile', 1, 85), 'navy': ('parts/navy_plain', 1, 80), 'tall': ('parts/frame_tall', 1, 85),
  'lscore': ('background/label_score', 2, 85), 'llevel': ('background/label_level', 2, 85), 'dot': ('background/aim_dot', 2, 90)}
def data(b, t): return f'data:{t};base64,' + base64.b64encode(b).decode()
def pic(name, z, q):
    im = Image.open(f'{ROOT}/assets/{name}.png')
    if z != 1: im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, 'WEBP', quality=q, method=6, alpha_quality=95); return data(f.getvalue(), 'image/webp')
def font(name, text):
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern']; f = subset.load_font(f'{ROOT}/src/fonts/{name}', o)
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f); b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); return data(b.getvalue(), 'font/woff2')
html = open(ROOT + '/src/index.html', encoding='utf-8').read()
html = html.replace('{{FONT}}', font('Lobster-Regular.ttf', ''.join(map(chr, range(32, 127))) + '·'))
html = html.replace('{{ART}}', json.dumps({k: pic(*v) for k, v in ART.items()}, indent=0))
open(ROOT + '/index.html', 'w', encoding='utf-8').write(html); print(len(html) // 1024, 'KB')
