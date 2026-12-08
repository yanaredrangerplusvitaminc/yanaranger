import json, re
R = '/tmp/claude-0/s/225017410892/scratchpad/deck'
d = json.load(open(R + '/project/deck.json'))
css = open(R + '/project/deck.css').read()
m = {'917df254a2f3cb19c0662581433033c6': '/tmp/claude-0/s/225017410892/scratchpad/master/assets/bg_hero.jpg',
     '74cd5dfc5dde98f910937041ea426bd1': '/tmp/claude-0/s/225017410892/scratchpad/master/assets/bg_soft.jpg',
     '93a1b49fdcd192a9808e4876da4e60d0': R + '/assets/bg_wave.jpg',
     'ba4d289151bef2d2ec6f0d8da3c17b53': '/tmp/claude-0/s/225017410892/scratchpad/master/assets/ranger_white.png'}
gen = open(R + '/gen_deck.py').read()
ids = re.search(r'SAL = \[(.*?)\]', gen, re.S).group(1)
for i, x in enumerate(re.findall(r'"([0-9a-f]{32})"', ids)):
    m[x] = f'{R}/assets/sal-{i+1:02d}.jpg'
body = ''
for sid in d['order']:
    h = open(f"{R}/project/slides/{sid}.html").read()
    h = re.sub(r'<aside>.*?</aside>', '', h, flags=re.S).replace(' hidden>', '>')
    h = re.sub(r'/_blob/([0-9a-f]{32})', lambda k: 'file://' + m[k.group(1)], h)
    h = h.replace('<x-shape kind="arrow-up" class="ar"></x-shape>', '<div class="ar" style="clip-path:polygon(50% 0,100% 40%,70% 40%,70% 100%,30% 100%,30% 40%,0 40%)"></div>')
    body += h
open(R + '/preview.html', 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>' + css +
    '\nbody{margin:0} section{position:relative;width:1920px;height:1080px;overflow:hidden} section > *:not(.bg):not(.full):not(.glass):not(.p2-test):not(.p3-arr):not(.p3-out):not(.p3-own):not(.p3-rec):not(.p3-silo):not(.p3-team):not(.p3-test):not(.p3-txt):not(.p3-txt2):not(.p3-txt3):not(.p3-txt4):not(.road):not(.roads):not(.s-foot):not(.s-sec):not(.s-src):not(aside){position:relative}</style></head><body>' + body + '</body></html>')
print('ok')
