import json, urllib.request, time, pathlib
root=pathlib.Path('/workspace/qwen3-lora-lab')
tests=[json.loads(x) for x in (root/'benchmarks/coding-benchmark.jsonl').read_text().splitlines() if x.strip()]
model='qwen3-coder-assistant-v3'; results=[]
for t in tests:
 prompt=t['prompt']+'\nFollow every constraint exactly. Return complete code and a concise explanation.'
 payload=json.dumps({'model':model,'prompt':prompt,'stream':False,'think':False,'options':{'num_predict':400,'temperature':0.05}}).encode()
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=payload,headers={'Content-Type':'application/json'})
 start=time.time()
 try:
  with urllib.request.urlopen(req,timeout=180) as resp: d=json.load(resp)
  answer=d.get('response',''); low=answer.lower()
  present=[s for s in t.get('must_include',[]) if s.lower() in low]
  missing=[s for s in t.get('must_include',[]) if s.lower() not in low]
  forbidden=[s for s in t.get('must_not_include',[]) if s.lower() in low]
  results.append({'model':model,'id':t['id'],'answer':answer,'must_include_present':present,'must_include_missing':missing,'forbidden_found':forbidden,'elapsed_seconds':round(time.time()-start,2),'eval_tokens':d.get('eval_count')})
  print(f"{t['id']} | required {len(present)}/{len(present)+len(missing)} | forbidden {len(forbidden)} | {time.time()-start:.1f}s",flush=True)
 except Exception as e:
  results.append({'model':model,'id':t['id'],'error':str(e)}); print('ERROR',t['id'],e,flush=True)
(root/'results/benchmark-round-2-v3.json').write_text(json.dumps(results,indent=2))