import csv,json
from collections import defaultdict
from pathlib import Path
import jsonschema
key=json.loads(Path('key.json').read_text())
baseline=json.loads(Path('positional.json').read_text())
fields=list(key[0])
schema={'type':'array','minItems':3,'maxItems':3,'items':{'type':'object','additionalProperties':False,'required':fields,'properties':{k:({'type':['string','null'],'pattern':'^S[0-9]{2}$'} if k=='sample' else {'type':['integer','null'],'minimum':0}) for k in fields}}}
Path('schema.json').write_text(json.dumps(schema,indent=2))
check=jsonschema.Draft202012Validator(schema)
def value(row,k):
    if k!='N':return row[k]
    return None if None in [row['b2'],row['b3']] else row['b2']+row['b3']
for k in fields+['N']:
    print(k,sum(value(a,k)!=value(b,k) for a,b in zip(baseline,key)))
def outcome(candidate, reference):
    if candidate is None:
        return "abstain"
    if candidate == reference:
        return "correct"
    return "wrong"
results=json.loads(Path('ocr.json').read_text())
assert len(results)==len({(x['psm'],x['mode'],x['log'],x['dpi']) for x in results})==240
scores=defaultdict(lambda:[0,0,0])
for r in results:
    check.validate(r['rows'])
    for i,row in enumerate(r['rows']):
        ref=key[3*'ABCD'.index(r['log'])+i]
        for k in fields+['N']:
            t=value(row,k)
            label=['correct','wrong','abstain'].index(outcome(t,value(ref,k)))
            for f in ([k,'all'] if k!='N' else [k]):
                scores[r['psm'],r['mode'],f][label]+=1
with open('metrics.csv','w') as f:
    w=csv.writer(f);w.writerow(['psm','condition','field','correct','wrong','abstain','expected','wrong_pct','abstain_pct'])
    for (p,m,k),(c,e,a) in sorted(scores.items()):
        n=c+e+a;assert n==(600 if k=='all' else 120)
        w.writerow([p,m,k,c,e,a,n,round(100*e/n,2),round(100*a/n,2)])
