"""Draws the original SVG illustrations and renders 1200x630 PNG share images. Needs playwright (only for PNGs).
Run: python3 art.py"""
import json, pathlib
from html import escape as E
SRC = pathlib.Path(__file__).parent; IMG = SRC.parent / 'qwen3-coding-lab/assets/img'; IMG.mkdir(parents=True, exist_ok=True)
BG, SURF, LINE, TXT, MUTE, TEAL, BLUE, AMB, RED = '#080c12', '#131a26', '#2c384b', '#eef2f6', '#94a3b8', '#3aa8a1', '#5b8def', '#e6a94a', '#e96874'
MONO = "font-family=\"'JetBrains Mono',ui-monospace,monospace\""; SANS = "font-family=\"'Space Grotesk',Inter,sans-serif\""
def text(x, y, s, size=22, fill=TXT, font=MONO, anchor='start'): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {font}>{E(s)}</text>'
def rect(x, y, w, h, fill=SURF, stroke=LINE, extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5" {extra}/>'
def svg(name, body, h=630):
    grid = f'<pattern id="g" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1d2736"/></pattern>'
    (IMG / f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}"><defs>{grid}</defs><rect width="1200" height="{h}" fill="{BG}"/><rect width="1200" height="{h}" fill="url(#g)"/>{body}</svg>\n')

# cover 1: three configs over one set of weights
b = ''
for i, (n, t, c) in enumerate((('Modelfile', 'temperature 0.2', AMB), ('Modelfile-v2', 'temperature 0.1', BLUE), ('Modelfile-v3', 'temperature 0.05', TEAL))):
    x = 90 + i * 350
    b += rect(x, 100, 320, 190, SURF, c) + text(x+24, 145, n, 25) + text(x+24, 182, t, 19, MUTE)
    for j, w in enumerate((250, 210, 265, 150)[: 2 + i] ): b += f'<rect x="{x+24}" y="{205+j*20}" width="{w}" height="6" rx="3" fill="{c}" opacity=".55"/>'
    b += f'<path d="M{x+160} 290V372" stroke="{c}" stroke-width="2" fill="none"/><circle cx="{x+160}" cy="376" r="5" fill="{c}"/>'
b += rect(90, 380, 1020, 170) + ''.join(f'<rect x="{115+i*20}" y="{402+j*20}" width="13" height="13" rx="2" fill="#253247"/>' for i in range(49) for j in range(3))
b += text(115, 495, 'qwen3:1.7b-q4_K_M', 28) + text(115, 528, 'base weights: unchanged in every variant', 19, MUTE)
svg('cover-prompts', b)
# cover 2: data matrix
checks = json.loads((SRC/'checks.json').read_text())
res = [r for f in ('benchmark-round-1.json', 'benchmark-round-2-v3.json') for r in json.loads((SRC/'records/results'/f).read_text())]
ids = ['js-async-01', 'py-parse-01', 'ts-null-01', 'sql-sec-01', 'debug-py-01', 'git-01']
b = ''.join(text(450+i*250, 75, l, 24, c, anchor='middle') for i, (l, c) in enumerate((('base', AMB), ('v2', BLUE), ('v3', TEAL))))
for j, t in enumerate(ids):
    y = 100 + j*82; b += text(90, y+44, t, 22, MUTE)
    for i, k in enumerate(('base', 'v2', 'v3')):
        r = next(r for r in res if r['id'] == t and (r['model'].startswith('qwen3:') if k == 'base' else r['model'].endswith(k)))
        c = checks.get(f'{k}/{t}'); col = LINE if c is None else TEAL if c['passed'] else RED; x = 340+i*250
        n = len(r['must_include_present']); d = n + len(r['must_include_missing'])
        b += rect(x, y, 220, 68, SURF, col) + text(x+30, y+43, f'{n}/{d}', 26) + text(x+185, y+45, '–' if c is None else '✓' if c['passed'] else '✕', 32, MUTE if c is None else col, anchor='middle')
svg('cover-keywords', b)
# cover 3: layers
b = ''
for y, h, title, sub, col, extra in ((70, 125, 'Modelfile: system prompt + parameters', 'CHANGED in these experiments', TEAL, ''), (235, 125, 'LoRA adapter', 'NOT BUILT: hypothetical future step', AMB, 'stroke-dasharray="10 8"'), (400, 160, 'Qwen3 1.7B base weights (Q4_K_M)', 'UNCHANGED', LINE, '')):
    b += rect(180, y, 840, h, SURF if not extra else 'none', col, extra) + text(220, y+55, title, 29) + text(220, y+95, sub, 20, col if col != LINE else MUTE)
svg('cover-hardware', b)
# workflow diagram
steps = [('Modelfile', 'prompt + settings'), ('Script', '6 prompts'), ('Ollama', 'local, CPU'), ('JSON', 'raw responses'), ('Review', 'keywords + reading')]
b = ''
for i, (t, s) in enumerate(steps):
    x = 30 + i*236; b += rect(x, 120, 196, 130, SURF, TEAL if i in (0, 4) else LINE) + text(x+98, 175, t, 28, TXT, SANS, 'middle') + text(x+98, 215, s, 16, MUTE, anchor='middle')
    if i < 4: b += f'<path d="M{x+201} 185h28m-9-8 9 8-9 8" stroke="{BLUE}" stroke-width="2.5" fill="none"/>'
b += f'<path d="M1072 250v90H128v-78m-9 11 9-11 9 11" stroke="{BLUE}" stroke-width="2" stroke-dasharray="7 6" fill="none"/>' + text(600, 380, 'findings inform the next configuration', 21, MUTE, anchor='middle')
svg('workflow', b, 440)
(IMG/'icon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="{BG}"/><text x="50" y="66" font-size="52" text-anchor="middle" fill="{TEAL}" font-family="monospace">Q3</text></svg>\n')
# share images
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1200, 'height': 630})
    for n in ('cover-prompts', 'cover-keywords', 'cover-hardware'):
        pg.set_content('<body style="margin:0">' + (IMG/f'{n}.svg').read_text()); pg.screenshot(path=str(IMG/f'{n}.png'))
    home = (IMG/'cover-prompts.svg').read_text().replace('</svg>', f'<rect width="1200" height="630" fill="{BG}" opacity=".88"/>' + text(90, 290, 'Qwen3 Coding Lab', 92, TXT, SANS) + text(92, 360, 'Local model experiments, recorded honestly.', 30, MUTE, SANS) + text(92, 560, 'dranimalis.is-a.dev/qwen3-coding-lab', 22, TEAL) + '</svg>')
    pg.set_content('<body style="margin:0">' + home); pg.screenshot(path=str(IMG/'og-home.png')); br.close()
print('art done')
