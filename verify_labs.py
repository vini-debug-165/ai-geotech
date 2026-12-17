"""Check published findings without API calls. Run after the README scoring commands."""
import json,csv,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
def read(name):
 with open(name+'.csv') as f:return list(csv.DictReader(f))
assert len(read('field_audit'))==2592
s=read('trial_summary')
assert sum(int(r['calls']) for r in s)==240
assert [sum(int(r['exact']) for r in s if r['group']==g) for g in ['grid','tilt','ink','mask','noise','meter','packet']]==[32,32,32,32,0,25,46]
assert Counter(r['outcome'] for r in read('field_audit') if r['image'].startswith('noise'))==Counter(match=339,wrong=135,omission=6)
assert sum(int(r['wrong']) for r in read('vision_metrics') if r['engine'].startswith('gpt') and r['condition']=='stream' and r['field']=='N')==100
for r in json.load(open('optical.json')):
 im=Path('specimens',r['mode']+r['log']+'.png')
 assert hashlib.sha256(im.read_bytes()).hexdigest()==r['sha256']
assert len(read('optical_summary'))==30
assert [sum(x[k]==x['key'] for x in read('retrieval')) for k in ['top1','filtered']]==[5,6]
a=read('replications')
assert len(a)==80
assert [sum(float(x['all'])<float(x['six_m']) for x in a if x['scenario']==g) for g in ['base','shifted']]==[0,39]
assert np.median([int(x['abs_steps_earliest']) for x in read('contacts')])==15.5
assert sum(r['label']!=r['pred'] and r['votes']=='5' for r in read('block_votes'))==364
print('Published lab checks passed.')
