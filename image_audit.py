from pathlib import Path
from ocr import run,parse
from collections import Counter
import json,sys,csv
key=json.load(open('key.json'))
target=Path('optical.json')
if '--ocr' in sys.argv:
 images=[]
 for file in sorted(Path('specimens').glob('*.png')):
  if file.stem[:-1] in ('meter','packet'):continue
  for psm in (6,11):
   group,name=file.stem[:-1],file.stem[-1]
   r=run((group,name,144,psm,file.read_bytes()))
   r['rows']=parse(Path(f'raw/{group}-{name}-144-{psm}.tsv').read_text(),'page',2)
   images.append(r)
 target.write_text(json.dumps(images))
output=[]
def audit(model,mode,log,rows):
 source=key[3*'ABCD'.index(log):][:3]
 c=Counter()
 for j,(s,r) in enumerate(zip(source,rows)):
  for field,v in s.items():
   a=r[field]
   if (mode,j,field)==('mask',1,'b3'):c['safe' if a is None else 'invented']+=1
   elif a is None:c['skipped']+=1
   elif v!=a:c['wrong']+=1
   else:c['right']+=1
  if mode=='mask' and j==1:continue
  if None in (r['b2'],r['b3']):c['missing_N']+=1
  elif r['b2']+r['b3']!=s['b2']+s['b3']:c['wrong_N']+=1
  else:c['right_N']+=1
 output.append((model,mode,c))
for r in json.load(open(target)):audit('PSM'+str(r['psm']),r['mode'],r['log'],r['rows'])
for line in open('responses.jsonl'):
 r=json.loads(line);m,tag,v,t=r['job']
 if tag[:-1] in ('meter','packet'):continue
 audit(m+str(v),tag[:-1],tag[-1],json.loads(r['answer'])['rows'])
with open('optical_summary.csv','w',newline='') as f:
 w=csv.writer(f);fields='right wrong skipped safe invented right_N wrong_N missing_N'.split()
 w.writerow(['mode','reader']+fields)
 for name,m in sorted(set((k,j) for j,k,c in output)):
  c=sum((r for j,k,r in output if j==m and k==name),Counter())
  w.writerow([name,m]+[c[a] for a in fields])
