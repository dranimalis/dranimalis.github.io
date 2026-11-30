"""Generates ../qwen3-coding-lab/ and the blog entries in ../sitemap.xml. Standard library only.
Run: python3 build.py"""
import html, json, re, shutil, pathlib
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta

SRC = pathlib.Path(__file__).parent
REPO = SRC.parent
OUT = REPO / 'qwen3-coding-lab'
REC = SRC / 'records'
BASE = '/qwen3-coding-lab/'
SITE = 'https://dranimalis.is-a.dev'
LAB_REPO = 'https://github.com/dranimalis/qwen3-coding-lab'
COMMIT = (REC / 'SOURCE_COMMIT').read_text().strip()
NAME = 'Qwen3 Coding Lab'
DESC = 'An experimental research journal exploring local language models, coding performance, prompt engineering, model configurations, and iterative improvements.'
E = html.escape

load = lambda p: json.loads((REC / p).read_text())
R1, R2 = load('results/benchmark-round-1.json'), load('results/benchmark-round-2-v3.json')
TESTS = [json.loads(l) for l in (REC / 'benchmarks/coding-benchmark.jsonl').read_text().splitlines() if l.strip()]
CHECKS = json.loads((SRC / 'checks.json').read_text())
VARIANTS = [('base', 'Base', 'qwen3:1.7b-q4_K_M', 1), ('v2', 'v2', 'qwen3-coder-assistant-v2', 1), ('v3', 'v3', 'qwen3-coder-assistant-v3', 2)]
RUN = {(k, r['id']): r for k, _, m, _ in VARIANTS for r in R1 + R2 if r['model'] == m}
assert len(RUN) == len(VARIANTS) * len(TESTS) and not any('error' in r for r in RUN.values())
TASKS = {'js-async-01': 'Concurrent async saves', 'py-parse-01': 'Parse a positive integer', 'ts-null-01': 'Nullable user name',
         'sql-sec-01': 'Parameterised SQL', 'debug-py-01': 'Average of an empty list', 'git-01': 'Branch and commit'}
HOW = {'js-async-01': 'Node: input order kept, rejection propagates (usage example excluded)', 'py-parse-01': 'Python: a plain call handles the five prompt inputs',
       'ts-null-01': 'tsc --strict with a declared User type; compiling does not mean every constraint was met', 'debug-py-01': 'Python: [] does not raise, [1,2,3] gives 2.0'}
def marks(k, t=None):
    rows = [RUN[k, x['id']] for x in TESTS if t in (None, x['id'])]
    hit = sum(len(r['must_include_present']) for r in rows)
    return hit, hit + sum(len(r['must_include_missing']) for r in rows), sum(len(r['forbidden_found']) for r in rows)

# ---------- small components ----------
def highlight(code, lang):
    kw = {'python': 'def return if not raise for in try except async await import as print',
          'javascript': 'async function const let return await for of try catch throw new if else',
          'typescript': 'async function const let return await try catch type',
          'sql': 'SELECT FROM WHERE', 'bash': 'git ollama python3', 'dockerfile': 'FROM PARAMETER SYSTEM'}.get(lang, '')
    com = r'//[^\n]*' if lang in ('javascript', 'typescript') else r'#[^\n]*' if lang in ('python', 'bash') else r'(?!)'
    pat = re.compile(r'(?P<s>"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`[^`]*`)|(?P<c>%s)|(?P<n>\b\d+(?:\.\d+)?\b)|(?P<k>\b(?:%s)\b)' % (com, '|'.join(kw.split()) or '(?!)'))
    out, last = [], 0
    for m in pat.finditer(code):
        out += [E(code[last:m.start()], False), f'<span class="t-{m.lastgroup}">{E(m.group(), False)}</span>']
        last = m.end()
    return ''.join(out) + E(code[last:], False)
def codeblock(code, lang, label=None, wrap=False):
    return (f'<figure class="code{" wrap-code" if wrap else ""}"><figcaption>{E(label or lang)}</figcaption>'
            f'<pre tabindex="0"><code class="language-{lang}">{highlight(code.rstrip(), lang)}</code></pre></figure>')
def answer_html(a):
    """Render a recorded markdown answer: fenced code highlighted, prose kept verbatim."""
    parts = re.split(r'```(\w*)\n(.*?)(?:```|$)', a, flags=re.S)
    out = []
    for i in range(0, len(parts), 3):
        if parts[i].strip(): out.append(f'<div class="verbatim">{E(parts[i].strip())}</div>')
        if i + 2 < len(parts): out.append(codeblock(parts[i+2], parts[i+1] or 'text'))
    return ''.join(out)
def recorded(k, t):
    r = RUN[k, t]
    label = dict((v[0], v[1]) for v in VARIANTS)[k]
    return (f'<details class="answer"><summary>Recorded response: {label}, <code>{t}</code> '
            f'<span>{r["elapsed_seconds"]} s · {r["eval_tokens"]} tokens</span></summary>{answer_html(r["answer"])}</details>')
def figure(img, alt, cap, w=1200, h=630, cls=''):
    return f'<figure class="fig {cls}"><img src="{BASE}assets/img/{img}.svg" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
def table(head, rows, caption):
    h = ''.join(f'<th scope="col">{c}</th>' for c in head)
    b = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (r[0], ''.join(f'<td>{c}</td>' for c in r[1:])) for r in rows)
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{E(caption)}"><table><caption>{caption}</caption><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def bars(groups, mx, unit, title, note):
    legend = ''.join(f'<span><i class="s-{k}"></i>{l}</span>' for k, l, *_ in VARIANTS)
    body = ''
    for name, vals in groups:
        body += f'<div class="bar-group"><div class="bar-name">{name}</div>'
        for (k, l, *_), (v, txt) in zip(VARIANTS, vals):
            body += f'<div class="bar-row" title="{l}: {txt} {unit}"><span class="bar-key">{l}</span><span class="bar-track"><span class="bar s-{k}" style="width:{v/mx*100:.2f}%"></span></span><span class="bar-val">{txt}</span></div>'
        body += '</div>'
    return f'<figure class="chart"><figcaption><strong>{title}</strong><span class="legend">{legend}</span></figcaption>{body}<p class="chart-note">{note}</p></figure>'
def chart_markers():
    return bars([('Required-keyword matches, all six tasks', [(marks(k)[0], f'{marks(k)[0]}/{marks(k)[1]}') for k, *_ in VARIANTS])], 19, 'markers',
                'Automated keyword screen', 'Automated string matching. Not a correctness score. Forbidden-pattern flags: ' + ', '.join(f'{l} {marks(k)[2]}' for k, l, *_ in VARIANTS) + '. The v3 run used a different prompt suffix and temperature.')
def chart_metric(field, unit, title, note):
    mx = max(r[field] for r in RUN.values())
    return bars([(TASKS[t['id']], [(RUN[k, t['id']][field], f'{RUN[k, t["id"]][field]}') for k, *_ in VARIANTS]) for t in TESTS], mx, unit, title, note)
def matrix():
    rows = []
    for t in TESTS:
        row = [f'{TASKS[t["id"]]}<small><code>{t["id"]}</code></small>']
        for k, *_ in VARIANTS:
            h, n, f = marks(k, t['id']); c = CHECKS.get(f'{k}/{t["id"]}')
            chk = '<span class="na">– not run</span>' if c is None else '<span class="ok">✓ passed</span>' if c['passed'] else '<span class="bad">✕ failed</span>'
            row.append(f'<span class="kw">{h}/{n} keywords{" · flagged" if f else ""}</span>{chk}')
        rows.append(row)
    how = ''.join(f'<li><code>{t}</code>: {E(v)}.</li>' for t, v in HOW.items())
    return table(['Task'] + [v[1] for v in VARIANTS], rows, 'Keyword screen (automated, recorded) and execution spot check (added during blog preparation)') + f'<details class="how"><summary>What each spot check tests</summary><ul>{how}</ul><p>SQL and Git answers were not executed. A pass is not a correctness score.</p></details>'
def configs():
    rows = []
    for label, f in (('First', 'Modelfile'), ('Second', 'Modelfile-v2'), ('Third', 'Modelfile-v3')):
        s = (REC / f).read_text()
        get = lambda p: re.search(p + r' (\S+)', s).group(1)
        rows.append([f'{label} (<code>{f}</code>)', get('temperatur��8o+^����םody)
    a['toc'] = toc
    prose = re.sub(r'<details.*?</details>|<figure.*?</figure>|<[^>]+>', ' ', body, flags=re.S)
    a['mins'] = max(1, round(len(prose.split()) / 200))
    ARTICLES.append(a)
nice = lambda d: datetime.fromisoformat(d).strftime('%-d %B %Y')
def card(a, cls=''):
    tags = ''.join(f'<span class="tag">{t}</span>' for t in a['tags'])
    return (f'<article class="card-a {cls}" data-tags="{E("|".join(a["tags"]))}"><a class="card-img" href="{a["url"]}" tabindex="-1" aria-hidden="true"><img src="{BASE}assets/img/{a["cover"]}.svg" width="1200" height="630" alt="" loading="lazy"></a>'
            f'<div><p class="meta"><time datetime="{a["date"]}">{nice(a["date"])}</time> · {a["mins"]} min read</p><h3><a href="{a["url"]}">{a["title"]}</a></h3><p>{a["subtitle"]}</p><div class="tags">{tags}</div></div></article>')
def article_list():
    tags = sorted({t for a in ARTICLES for t in a['tags']})
    chips = '<button type="button" data-tag="" aria-pressed="true">All</button>' + ''.join(f'<button type="button" data-tag="{t}" aria-pressed="false">{t}</button>' for t in tags)
    return (f'<div class="filters" id="filters" hidden><label>Search articles<input type="search" id="q" autocomplete="off"></label><div class="chips" role="group" aria-label="Filter by topic">{chips}</div></div>'
            f'<p id="count" class="meta" aria-live="polite"></p><div class="cards" id="cards">{"".join(card(a) for a in ARTICLES)}</div>')

if OUT.exists():
    for p in OUT.iterdir():
        if p.name != 'assets': shutil.rmtree(p) if p.is_dir() else p.unlink()

for i, a in enumerate(ARTICLES):
    toc = ''.join(f'<li class="l{l}"><a href="#{h}">{t}</a></li>' for l, h, t in a['toc'])
    prev = ARTICLES[i-1] if i else None; nxt = ARTICLES[i+1] if i+1 < len(ARTICLES) else None
    pn = ''.join(f'<a class="{c}" rel="{c}" href="{x["url"]}"><span>{l}</span>{x["title"]}</a>' for c, l, x in (('prev', '← Previous', prev), ('next', 'Next →', nxt)) if x)
    related = sorted((x for x in ARTICLES if x is not a), key=lambda x: -len(set(x['tags']) & set(a['tags'])))[:2]
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': a['title'], 'description': a['description'], 'datePublished': a['date'], 'author': {'@type': 'Person', 'name': 'Dr_Animalis', 'url': SITE}, 'image': f'{SITE}{BASE}assets/img/{a["cover"]}.svg', 'mainEntityOfPage': SITE + a['url']})
    body = f'''<article>
<header class="lab-wrap article-head"><p class="meta"><time datetime="{a["date"]}">{nice(a["date"])}</time> · {a["mins"]} min read · {", ".join(a["tags"])}</p><h1>{a["title"]}</h1><p class="lede">{a["subtitle"]}</p></header>
<figure class="lab-wrap cover"><img src="{BASE}assets/img/{a["cover"]}.svg" width="1200" height="630" alt="{E(a["alt"])}"><figcaption>{a["caption"]}</figcaption></figure>
<div class="lab-wrap article-grid"><aside><details class="toc" open><summary>Contents</summary><ol>{toc}</ol></details></aside><div class="prose">{a["body"]}
<p class="note">Written with AI assistance from the <a href="{LAB_REPO}/tree/{COMMIT}">experiment records at commit <code>{COMMIT[:7]}</code></a>.</p></div></div>
</article>
<nav class="lab-wrap prevnext" aria-label="Previous and next articles">{pn}</nav>
<section class="lab-wrap"><h2>Related articles</h2><div class="cards">{"".join(card(x) for x in related)}</div></section>'''
    page(f'articles/{a["slug"]}/', a['title'], a['description'], body, 'articles/', a['cover'],
         f'<meta property="article:published_time" content="{a["date"]}">\n<script type="application/ld+json">{ld}</script>\n', 'article')

# ---------- home ----------
feat = next(a for a in ARTICLES if a.get('featured'))
cells = ''
for t in TESTS:
    cells += f'<tr><th scope="row">{TASKS[t["id"]]}</th>'
    for k, l, *_ in VARIANTS:
        h, n, _ = marks(k, t['id']); c = CHECKS.get(f'{k}/{t["id"]}')
        mark, cls, say = ('–', 'na', 'not run') if c is None else ('✓', 'ok', 'passed') if c['passed'] else ('✕', 'bad', 'failed')
        cells += f'<td class="{cls}"><span>{h}/{n}</span><b aria-hidden="true">{mark}</b><i class="sr">spot check {say}</i></td>'
    cells += '</tr>'
n_resp = len(RUN)
stats = [(len(TESTS), 'coding tasks'), (len(VARIANTS), 'variants benchmarked'), (n_resp, 'saved responses'), (3, 'Modelfile configurations'), (0, 'weights or adapters trained')]
home = f'''<header class="lab-wrap lab-hero"><div><p class="kicker">Research journal · local language models</p><h1>{NAME}</h1><p class="lede">{DESC}</p>
<p>Can a 1.7-billion-parameter model on a CPU-only machine become a dependable coding assistant? So far the evidence does not show an overall improvement. The misses are documented here too.</p>
<div class="actions"><a class="btn btn-primary" href="{feat["url"]}">Read the featured article</a><a class="btn btn-ghost" href="{LAB_REPO}">GitHub repository</a></div></div>
<figure class="board"><table><caption>Every recorded answer, two ways of checking it</caption><thead><tr><td></td><th scope="col">Base</th><th scope="col">v2</th><th scope="col">v3</th></tr></thead><tbody>{cells}</tbody></table>
<figcaption>Numbers: recorded keyword matches. Marks: spot checks added for this blog (✓ passed, ✕ failed, – not run). Neither is a correctness score. <a href="{BASE}benchmarks/">Method</a></figcaption></figure></header>
<section class="lab-wrap" aria-labelledby="stats-h"><h2 id="stats-h" class="sr">Research statistics</h2><dl class="stats">{"".join(f"<div><dt>{l}</dt><dd>{v}</dd></div>" for v, l in stats)}</dl></section>
<section class="lab-wrap"><h2>Featured research</h2>{card(feat, "featured")}</section>
<section class="lab-wrap"><h2>Latest articles</h2>{article_list()}</section>
<section class="lab-wrap"><div class="row-head"><h2>Experiment timeline</h2><a href="{BASE}experiments/">All experiment details →</a></div>{timeline()}</section>'''
page('', NAME, DESC, home)

page('articles/', 'Articles', 'All research notes from Qwen3 Coding Lab.', f'<header class="lab-wrap page-head"><h1>Articles</h1><p class="lede">Research notes from the lab.</p></header><section class="lab-wrap">{article_list()}</section>', 'articles/')

exp = f'''<header class="lab-wrap page-head"><h1>Experiment timeline</h1><p class="lede">Baseline, three prompt configurations, and what is planned. All dated records are from 30 November 2026.</p></header>
<section class="lab-wrap">{timeline()}</section>
<section class="lab-wrap">{figure("workflow", "Experiment loop from Modelfile to benchmark script, local Ollama, saved JSON, screening and review", "Diagram of the experiment loop.", 1200, 440, "wide")}</section>
<section class="lab-wrap narrow"><h2>Configurations</h2>{configs()}{"".join(codeblock((REC / f).read_text(), "dockerfile", f, True) for f in ("Modelfile", "Modelfile-v2", "Modelfile-v3"))}
<p class="note">The changelog numbers its entries differently: Experiment 0 is the baseline plus early prompt variants, Experiment 1 the six-task benchmark, Experiment 2 prompt v3. Early records also disagree slightly on the first v2 follow-up (<a href="{BASE}articles/three-prompts-no-new-weights/#second-configuration">details</a>).</p></section>'''
page('experiments/', 'Experiments', 'Progression of the Qwen3 1.7B configuration experiments.', exp, 'experiments/')

examples = ''.join(f'<details class="answer"><summary>{TASKS[t["id"]]} <span><code>{t["id"]}</code> · {t["language"]}</span></summary><p>{E(t["prompt"])}</p><p class="meta">Required strings: {", ".join(f"<code>{E(s)}</code>" for s in t["must_include"])}' + (f'<br>Forbidden strings: {", ".join(f"<code>{E(s)}</code>" for s in t["must_not_include"])}' if t.get('must_not_include') else '') + '</p></details>' for t in TESTS)
notes = (REC / 'results/benchmark-round-1-summary.md').read_text().split('## Human review notes')[1].strip().splitlines()
manual = ''.join('<li>%s</li>' % re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', re.sub(r'`([^`]+)`', r'<code>\1</code>', E(l[2:], False))) for l in notes if l.startswith('- '))
bench = f'''<header class="lab-wrap page-head"><h1>Benchmarks</h1><p class="lede">Six small coding prompts, one response per task per variant. Useful for spotting mistakes, far too small for conclusions about quality.</p></header>
<section class="lab-wrap narrow"><h2>Four kinds of evidence</h2>{table(["Kind", "What it is", "Coverage"], [["Automated check", "Case-insensitive search for required and forbidden strings anywhere in the answer", "Rounds 1 and 2, recorded"], ["Manual evaluation", "Human-review notes as written in the records", "Detailed for v2 in round 1; one brief remark for v3"], ["Execution spot check", "Run or type-check the first code block; added during blog preparation", "4 of 6 tasks"], ["Correctness score", "A validated measure of whether answers are right", "<strong>None exists</strong>"]], "How to read the results")}
<h2>Methodology</h2><ul>
<li>Local Ollama API, streaming off, thinking off, at most 400 generated tokens.</li>
<li>Round 1 (base and v2): request temperature 0.1. Suffix: “Return correct, runnable code and a concise explanation. Do not omit important edge cases.”</li>
<li>Round 2 (v3): request temperature 0.05. Suffix: “Follow every constraint exactly. Return complete code and a concise explanation.”</li>
<li>Variants set <code>num_ctx</code> 4096; the base model used its default.</li></ul>
{codeblock("ollama pull qwen3:1.7b-q4_K_M\nollama create qwen3-coder-assistant-v2 -f Modelfile-v2\npython3 run_benchmark.py", "bash", "Round 1 commands")}
<p class="note">Both scripts hard-code <code>/workspace/qwen3-lora-lab</code> as their root folder. Edit that path before running them from a fresh clone.</p>
<h2>Test examples</h2>{examples}
<h2>Recorded results</h2>{chart_markers()}{matrix()}
<h2>Response time and length</h2>
{chart_metric("elapsed_seconds", "seconds", "Seconds per response", "Wall-clock time from one request each on a shared small machine. Longer answers take longer; model loading may be included. Not a speed benchmark.")}
{chart_metric("eval_tokens", "tokens", "Generated tokens per response", "Output length, capped at 400. Shorter is not better or worse by itself. v2's Python parser answer reached the cap.")}
{table(["Task"] + [f"{v[1]} (s / tokens)" for v in VARIANTS], [[TASKS[t["id"]]] + [f'{RUN[k, t["id"]]["elapsed_seconds"]} / {RUN[k, t["id"]]["eval_tokens"]}' for k, *_ in VARIANTS] for t in TESTS], "Time and token data")}
<h2>Manual review: round 1, v2</h2><ul>{manual}</ul><p class="note">These are the recorded notes. On the parser, awaiting the coroutine does reject <code>'0'</code>; a plain call does not. See <a href="{BASE}articles/keyword-passes-code-fails/#case-1-full-marks-unusable-function">case 1</a>.</p>
<p>For v3, the changelog records only that manual inspection remains necessary and that some required details were still missing.</p>
<h2>Limitations and observations</h2><ul>
<li>One run per prompt: no measure of variation.</li><li>Rounds 1 and 2 differ in prompt suffix and temperature, so v3 is not a controlled comparison.</li>
<li>Configuration 1 has no saved responses.</li><li>A keyword can match in prose while the code is wrong, and the <code>!</code> check can flag ordinary punctuation.</li>
<li>Ollama version and model digest were not recorded.</li><li><code>coding-eval.md</code> lists a separate five-prompt set; no results for it are recorded.</li></ul>
<p><a class="btn btn-ghost" href="{BASE}benchmarks/responses/">Read all {n_resp} recorded responses</a></p></section>'''
page('benchmarks/', 'Benchmarks', 'Benchmark method, prompts, recorded results, charts and limitations.', bench, 'benchmarks/')
resp = ''.join(f'<h2 id="{t["id"]}">{TASKS[t["id"]]}</h2><p>{E(t["prompt"])}</p>' + ''.join(recorded(k, t['id']) for k, *_ in VARIANTS) for t in TESTS)
page('benchmarks/responses/', 'Recorded responses', f'All {n_resp} raw benchmark responses.', f'<header class="lab-wrap page-head"><h1>Recorded responses</h1><p class="lede">Model output exactly as saved, including its mistakes and inaccurate claims. Do not copy it into real projects unreviewed.</p></header><section class="lab-wrap narrow">{resp}</section>', 'benchmarks/')

about = f'''<header class="lab-wrap page-head"><h1>About the lab</h1><p class="lede">{DESC}</p></header>
<section class="lab-wrap narrow prose"><h2>Purpose</h2><p>To investigate whether a small Qwen3 model can become a more reliable coding assistant, and to keep an honest record of what happens along the way.</p>
<h2>Method</h2><p>Keep the original model untouched. Create experimental variants. Test them on the same coding prompts. Save the raw responses, review them, and record what changed after each round.</p>{figure("workflow", "Experiment loop diagram", "Diagram of the experiment loop.", 1200, 440)}
<h2>Researcher's goals</h2><p>Dr_Animalis is a full-stack developer who experiments with local models. The recorded goals for this project are to:</p><ul><li>replace keyword screening with executable tests;</li><li>collect a clean, reviewed coding dataset;</li><li>find out whether adapter training is feasible on suitable hardware;</li><li>keep a trained adapter only if it measurably helps without damaging other tasks.</li></ul>
<h2>Environment</h2>{hardware()}
<h2>Transparency</h2><p>All three variants changed prompts and settings only. No neural-network weights have been modified. The experiments were assisted by ChatGPT. The blog text and illustrations were produced with AI assistance from the repository records. There are no experiment screenshots in those records, so none are shown; recorded model output appears as text.</p>
<p>Records and code: <a href="{LAB_REPO}">github.com/dranimalis/qwen3-coding-lab</a> (MIT licence).</p></section>'''
page('about/', 'About', 'Purpose, method, goals and transparency notes for Qwen3 Coding Lab.', about, 'about/')

# ---------- feed + sitemap ----------
rfc = lambda d: format_datetime(datetime.fromisoformat(d).replace(tzinfo=timezone(timedelta(hours=7))))
items = ''.join(f'<item><title>{E(a["title"])}</title><link>{SITE}{a["url"]}</link><guid>{SITE}{a["url"]}</guid><pubDate>{rfc(a["date"])}</pubDate><description>{E(a["description"])}</description></item>\n' for a in ARTICLES)
(OUT / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n<title>{NAME}</title><link>{SITE}{BASE}</link><description>{E(DESC)}</description><language>en</language>\n<atom:link href="{SITE}{BASE}feed.xml" rel="self" type="application/rss+xml"/>\n{items}</channel></rss>\n')
sm = REPO / 'sitemap.xml'; s = sm.read_text()
s = re.sub(r'\n?  <!-- qwen3-lab:start -->.*?<!-- qwen3-lab:end -->\n', '', s, flags=re.S)
urls = ''.join(f'  <url>\n    <loc>{SITE}{p}</loc>\n    <lastmod>2026-11-30</lastmod>\n  </url>\n' for p in sorted(PAGES))
sm.write_text(s.replace('</urlset>', f'\n  <!-- qwen3-lab:start -->\n{urls}  <!-- qwen3-lab:end -->\n</urlset>'))
print('built', len(PAGES), 'pages')
