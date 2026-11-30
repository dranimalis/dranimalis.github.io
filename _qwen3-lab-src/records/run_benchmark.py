import json, urllib.request, time, pathlib
root=pathlib.Path('/workspace/qwen3-lora-lab')
tests=[json.loads(x) for x in (root/'benchmarks/coding-benchmark.jsonl').read_text().splitlines() if x.strip()]
models=['qwen3:1.7b-q4_K_M','qwen3-coder-assistant-v2']
results=[]
for model in models:
  for t in tests:
    prompt=t['prompt']+'\nReturn correct, runnable code and a concise explanation. Do not omit important edge cases.'
    payload=json.dumps({'model':model,'prompt':prompt,'stream':False,'think':False,'options':{'num_predict':400,'temperature':0.1}}).encode()
    req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=payload,headers={'Content-Type':'application/json'})
    start=time.time()
    try:
      with urllib.request.urlopen(req,timeout=180) as resp: d=json.load(resp)
      answer=d.get('response','')
      low=answer.lower()
      present=[s for s in t.get('must_include',[]) if s.lower() in low]
      absent=[s for s in t.get('must_include',[]) if s.lower() not in low]
      forbidden=[s for s in t.get('must_not_include',[]) if s.lower() in low]
      results.append({'model':model,'id':t['id'],'answer':answer,'must_include_present':present,'must_include_missing':absent,'forbidden_found':forbidden,'elapsed_seconds':round(time.time()-start,2),'eval_tokens':d.get('eval_count')})
      print(f"{model} | {t['id']} | present {len(present)}/{len(t.get('must_include',[]))} | forbidden {len(forbidden)} | {time.time()-start:.1f}s",flush=True)
    except Exception as e:
      results.append({'model':model,'id':t['id'],'error':str(e)})
      print(f"ERROR {model} {t['id']}: {e}",flush=True)
(root/'results/benchmark-round-1.json').write_text(json.dumps(results,indent=2))
print('Saved results/benchmark-round-1.json')