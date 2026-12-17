"""Matched image-only trials, no answer key. Requires an explicitly funded API key."""
from pathlib import Path
import urllib.request as http, urllib.error as errors
import json, base64, hashlib, random, time, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
models={'mini':'gpt-5.4-mini-2026-03-17','full':'gpt-5.4-2026-03-05'}
prices={'mini':(.75,4.50),'full':(2.50,15.00)}
prompt='Transcribe the visible sample records. For each sample return sample, top_ft, b1, b2 and b3 in JSON. Use null for any value whose reading or association with a sample lacks support. Preserve the displayed sample order. Report only the records. Return an object with one key "rows" containing the array of records. Use strings for sample identifiers and integers for numbers.'
control=threading.Lock()
halt=threading.Event()
root=Path('vision_runs')
def read_one(job):
    model,mode,page,trial=job
    uid=f'{model}-{mode}-{page}-{trial:02}'
    target=root/(uid+'.json')
    if target.exists() or halt.is_set():return
    png=Path('inputs',mode,page+'.png').read_bytes()
    assert int.from_bytes(png[16:20],'big')==864 and int.from_bytes(png[20:24],'big')==1044
    digest=hashlib.sha256(png).hexdigest()
    image='data:image/png;base64,'+base64.b64encode(png).decode()
    payload={'model':models[model],'messages':[{'role':'user','content':[{'type':'text','text':prompt},{'type':'image_url','image_url':{'url':image,'detail':'high'}}]}],'response_format':{'type':'json_object'},'reasoning_effort':'none','temperature':0,'max_completion_tokens':400,'store':False}
    # Reserve 6000 input and 400 output tokens at full price per attempt, including failed requests.
    reserve=(6000*prices[model][0]+400*prices[model][1])/1e6
    with control:
        ledger=root/'budget.txt'
        spent=sum(map(float,ledger.read_text().split())) if ledger.exists() else 0
        if spent+reserve>4.95:halt.set();print('Budget stop');return
        with ledger.open('a') as f:f.write(str(reserve)+'\n')
    req=http.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
    try:
        with http.urlopen(req,timeout=65) as r:reply=json.load(r)
    except errors.HTTPError as exc:
        halt.set()
        try:e=json.loads(exc.read())['error'];print(uid,exc.code,e.get('code'),e.get('type'),e.get('param'),flush=True)
        except Exception:print(uid,exc.code)
        return
    except Exception as exc:halt.set();print(uid,type(exc).__name__);return
    usage=reply['usage'];ch=reply['choices'][0]
    data=dict(model=reply['model'],condition=mode,log=page,trial=trial,sha256=digest,usage=usage,created=reply['created'],answer=ch['message']['content'],finish=ch['finish_reason'],fingerprint=reply.get('system_fingerprint'))
    target.write_text(json.dumps(data,indent=2))
    if usage['prompt_tokens']>6000 or usage['completion_tokens']>400:halt.set()
    print(uid,usage['prompt_tokens'],usage['completion_tokens'],ch['finish_reason'],flush=True)
if __name__=='__main__':
    root.mkdir(exist_ok=True)
    jobs=[(m,s,p,i) for m in models for s in ['page','ordered','stream'] for p in 'ABCD' for i in range(1,11)]
    random.Random(3927).shuffle(jobs)
    if '--run' not in sys.argv:sys.exit('Supply --run to make paid calls, or --run --pilot for the first trial per model.')
    if '--pilot' in sys.argv:
        for m in models:read_one(next(j for j in jobs if j[0]==m))
    else:
        with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(read_one,jobs))
