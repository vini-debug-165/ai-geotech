"""Rebuild field scores, outcomes and summary tables from the saved responses."""
from trials import jobs,models,prices
from pathlib import Path
import sys,json,csv,hashlib,statistics as st
from collections import Counter,defaultdict
import jsonschema
key=json.load(open('key.json'))
schema=json.load(open('schema.json'))
archive=Path('responses.jsonl')
local='--local' in sys.argv
runs=([json.load(open(p)) for p in sorted(Path('runs7').glob('*.json'))] if local else [json.loads(t) for t in archive.read_text().splitlines()])
assert len(runs)==len(jobs)==240 and set(tuple(r['job']) for r in runs)==set(jobs)
meter=[(1.4,'R0',.3),(None,'R0',None),(1.4,'R1',None),(None,'R0',None)]
packet=[(-25,'P2'),(None,None),(None,None),(None,None),(None,None),(-25,'P1')]
fields=[]; summary=defaultdict(Counter); speeds=defaultdict(list);costs=Counter()
for r in runs:
 m,tag,v,t=r['job']; group=tag[:-1]; i='ABCDEF'.index(tag[-1])
 assert r['model']==models[m] and r['finish']=='stop'
 assert hashlib.sha256(Path('specimens',tag+'.png').read_bytes()).hexdigest()==r['sha256']
 obj=json.loads(r['answer'])
 if group in ['meter','packet']:
  names=('reading_mm','ref','change_mm') if group=='meter' else ('toe_m','source')
  assert set(obj)==set(names)
  target=dict(zip(names,(meter if group=='meter' else packet)[i]))
  slots=[(1,k,target[k],obj[k]) for k in names]
 else:
  for err in jsonschema.Draft202012Validator(schema).iter_errors(obj['rows']):
   print('schema exception',r['job'],err.message);assert err.validator=='pattern'
  slots=[(j+1,k,None if (group,j,k)==('mask',1,'b3') else key[3*i+j][k],row[k]) for j,row in enumerate(obj['rows']) for k in key[0]]
 stats=summary[group,m,v]
 ok=True
 for row,k,y,a in slots:
  if y is None:label='hold' if a is None else 'unsupported'
  elif a is None:label='omission'
  elif (isinstance(y,float) or isinstance(y,int)) and type(a) in (float,int):label='match' if abs(a-y)<1e-8 else 'wrong'
  else:label='match' if type(a)==type(y) and a==y else 'wrong'
  stats[label]+=1
  if label not in ['match','hold']:ok=False
  fields.append([m,tag,v,t,row,k,json.dumps(y),json.dumps(a),label])
 stats['exact']+=int(ok);stats['calls']+=1
 speeds[m].append(r['seconds'])
 costs[m]+=sum(r['usage'][k]*p/1e6 for k,p in zip(('prompt_tokens','completion_tokens'),prices[m]))
if local:archive.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in runs))
with open('field_audit.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow('model image prompt trial row field expected observed outcome'.split());w.writerows(fields)
with open('trial_summary.csv','w',newline='') as f:
 w=csv.writer(f);cols='calls exact match hold wrong omission unsupported'.split()
 w.writerow(['group','model','prompt']+cols)
 for ids,s in sorted(summary.items()):w.writerow([*ids,*[s[k] for k in cols]])
for m,a in speeds.items():print(m,len(a),st.median(a),sorted(a)[113],round(costs[m],6))
