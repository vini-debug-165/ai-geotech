"""Local OCR, no access to the answer key. Fixed layout training fixture."""
from pathlib import Path
import os,subprocess,fitz,csv,io,json,re,random,hashlib
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
keys=['sample','top_ft','b1','b2','b3']
def parse(raw,mode,scale):
    groups=defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw),delimiter='\t',quoting=csv.QUOTE_NONE):
        t=(row.get('text') or '').strip()
        if not t or row['level']!='5':continue
        x=(int(row['left'])+int(row['width'])/2)/scale
        y=(int(row['top'])+int(row['height'])/2)/scale
        if mode=='page':
            if 24<=x<404 and 210<=y<378:
                groups[int((y-210)//56),int((x-24)//76)].append(t)
        elif x>76 and 165<=y<365:
            groups[int((y-165)//40)].append((x,t))
    out=[{} for _ in range(3)]
    for j,k in enumerate(keys):
        values=sorted(groups[j])
        for i in range(3):
            data=groups[i,j] if mode=='page' else ([values[i][1]] if len(values)==3 else [])
            t=data[0] if len(data)==1 else ''
            out[i][k]=(t if j==0 else int(t)) if re.fullmatch(r'S[0-9]{2}' if j==0 else r'[0-9]+',t) else None
    return out
def run(task):
    mode,name,dpi,psm,image=task
    raw=subprocess.run(['tesseract','stdin','stdout','-l','eng','--dpi',str(dpi),'--psm',str(psm),'tsv'],input=image,capture_output=True,check=True,env=dict(os.environ,OMP_THREAD_LIMIT='1')).stdout.decode()
    uid=f'{mode}-{name}-{dpi}-{psm}'
    Path('raw',uid+'.tsv').write_text(raw)
    return dict(mode=mode,log=name,dpi=dpi,psm=psm,sha256=hashlib.sha256(image).hexdigest(),rows=parse(raw,mode,dpi/72))
if __name__=='__main__':
    Path('raw').mkdir(exist_ok=True)
    jobs=[]
    for mode in ['page','ordered','stream']:
        for name in 'ABCD':
            with fitz.open(f'inputs/{mode}/{name}.pdf') as d:
                for dpi in range(120,301,20):
                    data=d[0].get_pixmap(dpi=dpi).tobytes('png')
                    for psm in [6,11]:jobs.append((mode,name,dpi,psm,data))
    random.Random(3927).shuffle(jobs)
    with ThreadPoolExecutor(max_workers=5) as pool:
        Path('ocr.json').write_text(json.dumps(list(pool.map(run,jobs)),indent=2))
