import random,json
r=random.Random(3927)
key=[]; streams=[]
for j in range(4):
 a=[dict(sample=f'S{j*3+i+1:02}',top_ft=5*(i+1),b1=r.randint(3,8),b2=r.randint(8,15),b3=r.randint(15,24)) for i in range(3)]
 key+=a
 streams.append(' / '.join(' '.join(str(z[k]) for z in (r.sample(a,3) if j>=2 and k.startswith('b') else a)) for k in a[0]))
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
import fitz,csv
def draw(name,rows,groups):
    title='Split-spoon record    /    '+name
    for mode in ['page','ordered','stream']:
        original=groups[:]
        path=Path('inputs')/mode
        path.mkdir(exist_ok=True,parents=True)
        base=path/name
        c=Canvas(str(base)+'.pdf',pagesize=(432,522),invariant=1)
        def text(x,y,s,size=12,font='Helvetica'):
            c.setFont(font,size)
            c.drawString(x,y,str(s))
        text(24,480,'GEOTECHNICAL INVESTIGATION     /     SYNTHETIC RECORD',10,'Helvetica-Bold')
        text(24,432,title,22,'Helvetica-Bold')
        text(24,400,'Depth to sample top in feet. Counts in blows per 6 in increment.')
        c.line(24,384,408,384)
        if mode=='page':
            for i,k in enumerate(rows[0]):
                x=24+76*i
                text(x+8,332,k,13,'Helvetica-Bold')
                c.line(x,356,x,144)
                for t,row in enumerate(rows):
                    text(x+10,285-56*t,row[k],16,'Courier')
            c.line(404,356,404,144)
            for y in [356,312,256,200,144]: c.line(24,y,404,y)
        else:
            if mode=='ordered': original=[' '.join(str(r[k]) for r in rows) for k in rows[0]]
            for i,(k,g) in enumerate(zip(rows[0],original)):
                text(24,332-i*40,k+'    '+g,16,'Courier')
        c.line(24,96,408,96)
        text(24,70,'Training record     /     Complete drives only     /     Sheet 1 of 1',11)
        c.save()
        with fitz.open(str(base)+'.pdf') as doc:
            doc[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(str(base)+'.png')
Path('key.json').write_text(json.dumps(key,indent=2))
with open('key.csv','w',newline='') as f:
    w=csv.DictWriter(f,key[0]);w.writeheader();w.writerows(key)
out=[]
for j,name in enumerate('ABCD'):
    groups=streams[j].split(' / ')
    draw(name,key[j*3:j*3+3],groups)
    for vals in zip(*(g.split() for g in groups)):
        out.append(dict(zip(key[0],[vals[0],*map(int,vals[1:])])))
Path('columns.txt').write_text('\n'.join(streams))
Path('positional.json').write_text(json.dumps(out,indent=2))
