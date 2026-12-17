"""Run in a clean copy. See README for the budget assumptions."""
from vision import models,prices,prompt
import urllib.request as http, urllib.error as errors
import json,base64,hashlib,random,time,os,sys,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
control=threading.Lock()
halt=threading.Event()
root=Path('runs7')
tasks={
'log':(prompt,' Check each cell against its row and column. Leave covered or illegible cells null. Never complete a pattern.'),
'meter':('From this register give the valid 10:00 observation (reading_mm), its printed reference (ref), and the observed change from 09:00 to 10:00 (change_mm). Return JSON with those three keys, numbers for mm, string for ref, null if unavailable.',' Read status before accepting a number. Keep the printed reference even for a rejected reading. Use only two valid observations on a common reference. Never interpolate.'),
'packet':('Give the B-12 toe level from issued revision 02. Return JSON with toe_m (number) and source (P1 or P2). If there is no unique supported answer set both to null.',' Check asset, revision, issue status and quantity on the same line. A conflict or missing annex requires two nulls. Ignore informal notes.')}
def request(job):
 model,tag,variant,trial=job
 target=root/('%s-%s-%s-%s.json'%job)
 if target.exists() or halt.is_set():return
 png=Path('specimens',tag+'.png').read_bytes()
 assert int.from_bytes(png[16:20],'big')==864 and int.from_bytes(png[20:24],'big')==1044
 kind=tag[:-1] if tag[:-1] in tasks else 'log'
 msg=''.join(tasks[kind][:variant+1])
 image='data:image/png;base64,'+base64.b64encode(png).decode()
 payload={'model':models[model],'messages':[{'role':'user','content':[{'type':'text','text':msg},{'type':'image_url','image_url':{'url':image,'detail':'high'}}]}],'response_format':{'type':'json_object'},'reasoning_effort':'none','temperature':0,'max_completion_tokens':400,'store':False}
 reserve=(6000*prices[model][0]+400*prices[model][1])/1e6
 with control:
  ledger=root/'budget.txt'
  spent=sum(map(float,ledger.read_text().split())) if ledger.exists() else 0
  if spent+reserve>4.15:halt.set();print('Budget stop');return
  with ledger.open('a') as f:f.write(str(reserve)+'\n')
 req=http.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
 start=time.monotonic()
 try:
  with http.urlopen(req,timeout=75) as r:reply=json.load(r)
 except errors.HTTPError as exc:
  halt.set()
  try:print(job,exc.code,json.loads(exc.read())['error']['code'],flush=True)
  except Exception:print(job,exc.code)
  return
 except Exception as exc:halt.set();print(job,type(exc).__name__);return
 elapsed=round(time.monotonic()-start,3)
 usage=reply['usage'];ch=reply['choices'][0]
 data=dict(job=job,model=reply['model'],sha256=hashlib.sha256(png).hexdigest(),seconds=elapsed,usage=usage,created=reply['created'],answer=ch['message']['content'],finish=ch['finish_reason'])
 target.write_text(json.dumps(data))
 if usage['prompt_tokens']>6000 or usage['completion_tokens']>400:halt.set()
 print(job,elapsed,ch['finish_reason'],flush=True)
jobs=[(m,p.stem,v,t) for m in models for p in sorted(Path('specimens').glob('*.png')) for v in range(2) for t in (1,2)]
random.Random(702).shuffle(jobs)
if __name__=='__main__':
 assert len(jobs)==240
 if '--run' not in sys.argv:sys.exit('Requires --run and an API key')
 root.mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(request,jobs))
