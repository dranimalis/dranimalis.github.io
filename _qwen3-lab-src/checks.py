"""Spot checks on recorded answers. Added during blog preparation; NOT part of the original records.
Executes model-written code from records/ - review it first. Needs python3, node and tsc.
Run: python3 checks.py   (writes checks.json)"""
import json, re, subprocess, sys, tempfile, pathlib
ROOT = pathlib.Path(__file__).parent
rows = [r for f in ('benchmark-round-1.json', 'benchmark-round-2-v3.json')
        for r in json.loads((ROOT / 'records/results' / f).read_text())]
def key(m): return 'base' if m.startswith('qwen3:') else m.rsplit('-', 1)[1]
def block(a): return re.search(r'```\w*\n(.*?)(?:```|$)', a, re.S).group(1)
def run(cmd, name, src):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / name).write_text(src)
        return subprocess.run(cmd + [name], cwd=d, capture_output=True, text=True, timeout=60)
PY_PARSE = """
for v in ['42','0','-2','3.5','abc']:
    try: r = parse_positive_int(v)
    except ValueError: r = 'ValueError'
    if r != (42 if v == '42' else 'ValueError'): raise SystemExit('input %r gave %s' % (v, type(r).__name__))
"""
PY_AVG = "\nassert average([1,2,3]) == 2.0\naverage([])\n"
JS = """
const wait=(ms,v,bad)=>new Promise((ok,no)=>setTimeout(()=>bad?no(new Error('x')):ok(v),ms));
process.on('unhandledRejection',()=>{});
(async()=>{const r=await saveAll([30,10,20],x=>wait(x,x));
if(String(r)!=='30,10,20')process.exit(1);
try{await saveAll([60,10],x=>wait(x,x,x===10));process.exit(1)}catch(e){}})();
"""
out = {}
for r in rows:
    m, t, a = key(r['model']), r['id'], r['answer']
    if t == 'py-parse-01': p = run([sys.executable, '-I'], 't.py', block(a).split('# Test')[0] + PY_PARSE)
    elif t == 'debug-py-01': p = run([sys.executable, '-I'], 't.py', block(a) + PY_AVG)
    elif t == 'js-async-01': p = run(['node'], 't.js', block(a).split('// Example usage')[0] + JS)
    elif t == 'ts-null-01':
        src = 'type User={name:string};\ndeclare function getUser(): Promise<User|null>;\n' + block(a) + '\nexport {};\n'
        p = run(['tsc', '--strict', '--noEmit', '--target', 'es2022'], 't.ts', src)
    else: continue
    out[f'{m}/{t}'] = {'passed': p.returncode == 0}
    print(m, t, 'pass' if p.returncode == 0 else 'FAIL', (p.stderr or p.stdout).strip()[-160:] if p.returncode else '')
(ROOT / 'checks.json').write_text(json.dumps(out, indent=2) + '\n')
