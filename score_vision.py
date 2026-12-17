"""Score saved answers offline. Use --local to package and score a completed rerun."""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
import csv, hashlib, json, sys
import jsonschema
from vision import models

key = json.loads(Path('key.json').read_text())
schema = json.loads(Path('schema.json').read_text())
fields = list(key[0])
scores = defaultdict(Counter)
variants = defaultdict(set)
seen = set()
modes = ('page','ordered','stream')

def digest(mode, log):
    return hashlib.sha256(Path('inputs', mode, log + '.png').read_bytes()).hexdigest()

def score(engine, mode, log, trial, rows, sha):
    job = (engine,mode,log,trial)
    assert job not in seen and sha == digest(mode,log), job
    seen.add(job)
    # Audit failure on invalid envelopes or row counts. Never discard a trial silently.
    jsonschema.validate(rows, schema)
    variants[engine,mode,log].add(json.dumps(rows,sort_keys=True))
    def add_n(row):
        b,c = row['b2'], row['b3']
        return dict(row,N=None if None in (b,c) else b+c)
    for i,row in enumerate(rows):
        ref = add_n(key['ABCD'.index(log)*3+i])
        for field,value in add_n(row).items():
            label = 'abstain' if value is None else 'correct' if value == ref[field] else 'wrong'
            scores[engine,mode,field][label] += 1
            if field != 'N':
                scores[engine,mode,'all'][label] += 1

for r in json.loads(Path('matched_ocr.json').read_text()):
    assert r['dpi'] == 144
    score('PSM '+str(r['psm']),r['mode'],r['log'],1,r['rows'],r['sha256'])

archive = Path('vision_answers.jsonl')
if '--local' in sys.argv:
    results = [json.loads(p.read_text()) for p in sorted(Path('vision_runs').glob('*.json'))]
else:
    results = [json.loads(line) for line in archive.read_text().splitlines()]
for r in results:
    assert r['finish'] == 'stop'
    obj = json.loads(r['answer'])
    assert set(obj) == {'rows'}
    score(r['model'],r['condition'],r['log'],r['trial'],obj['rows'],r['sha256'])
expected = set(product(models.values(),modes,'ABCD',range(1,11)))
expected.update(product(['PSM 6','PSM 11'],modes,'ABCD',[1]))
if '--partial' not in sys.argv:
    assert seen == expected, (len(seen),len(expected))
    if '--local' in sys.argv:
        archive.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in results))
print('Distinct parsed outputs per engine/image',Counter(map(len,variants.values())))
with open('vision_metrics.csv','w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['engine','condition','field','correct','wrong','abstain','expected','wrong_pct','abstain_pct'])
    for (engine,mode,field),counts in sorted(scores.items()):
        n = sum(counts.values())
        c,e,a = (counts[k] for k in ('correct','wrong','abstain'))
        w.writerow([engine,mode,field,c,e,a,n,round(100*e/n,2),round(100*a/n,2)])
        if field in ('N','all'):
            print(engine,mode,field,c,e,a,n)
