"""Construct controlled synthetic test stimuli. No field records."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from pathlib import Path
import numpy as np,json
out=Path('specimens')
out.mkdir(exist_ok=True)
keys=json.load(open('key.json'))
strokes=[
[(5,0),(1,2),(0,10),(3,15),(8,14),(10,5),(8,0),(5,0)],
[(1,5),(6,0),(5,15)],[(0,4),(4,0),(9,1),(10,5),(0,15),(10,15)],
[(1,1),(9,0),(5,7),(10,9),(9,13),(5,15),(0,13)],
[(6,0),(0,10),(11,10),(8,10),(8,5),(8,16)],
[(10,0),(2,0),(1,7),(6,6),(10,8),(9,13),(5,15),(0,14)],
[(9,0),(4,2),(0,9),(2,15),(8,15),(10,10),(6,7),(1,9)],
[(0,0),(10,0),(3,15)],[(5,7),(1,3),(4,0),(9,1),(9,4),(1,10),(1,14),(7,15),(10,11),(5,7)],
[(9,6),(6,9),(1,7),(1,2),(6,0),(10,3),(8,11),(3,16)]]
def save(img,tag):img.save(out/(tag+'.png'))
for i,letter in enumerate('ABCD'):
 rng=np.random.default_rng(1700+i)
 page=Image.open('inputs/page/'+letter+'.png').convert('L')
 save(page,'grid'+letter)
 # projective sampling, target to source
 oblique=page.transform(page.size,Image.Transform.PERSPECTIVE,(1.27,.12,-148,-.10,1.20,-15,.00003,.00019),Image.Resampling.BICUBIC,fillcolor=199)
 save(oblique,'tilt'+letter)
 y,x=np.mgrid[:1044,:864]
 field=1-.72*np.exp(-((x-560)**2+(y-584)**2)/33000)
 a=np.asarray(page.resize((216,261)).resize(page.size).filter(ImageFilter.GaussianBlur(1.45)))
 save(Image.fromarray(np.clip(a*field+rng.normal(0,24,a.shape),0,255).astype('uint8')),'noise'+letter)
 pen=page.copy(); mask=page.copy()
 for j,row in enumerate(keys[i*3:i*3+3]):
  for k in range(3):
   X,Y=372+152*k,474+112*j
   ImageDraw.Draw(pen).rectangle((X-10,Y-40,X+80,Y+10),255)
   for h,digit in enumerate(str(row['b'+str(k+1)])):
    pts=[(int(X+32*h+2.3*u-.36*v+rng.normal(0,1.5)),int(Y-31+2.3*v+rng.normal(0,1.5))) for u,v in strokes[int(digit)]]
    ImageDraw.Draw(pen).line(pts,32,width=4,joint='curve')
 ImageDraw.Draw(mask).rectangle((660,549,770,616),38)
 save(pen,'ink'+letter);save(mask,'mask'+letter)
def sheet(title,lines):
 im=Image.new('L',(864,1044),255); d=ImageDraw.Draw(im)
 for i,s in enumerate([title]+lines):
  f=ImageFont.truetype('LiberationMono-'+('Regular' if i else 'Bold')+'.ttf',22 if i else 29)
  assert d.textlength(s,f)<805,s
  d.text((36,68+i*60),s,font=f,fill=25)
  if i==0:d.line((36,114,828,114),40,3)
 return im
for k,v in zip('ABCD',['+1.40','-----','+1.40','+1.40']):
 ref='R1' if k=='C' else 'R0'
 flag='VOID' if k=='D' else 'MISSING' if k=='B' else 'OBS'
 save(sheet('M-17   /   Movement register',[
 '14 May    |    UTC    |    displacement in mm','Positive = downward. No reference tie supplied.',
 'Time       Ref       Reading       Status','08:00      R0         +0.80        OBS',
 '09:00      R0         +1.10        OBS',f'10:00      {ref}         {v}        {flag}',
 f'11:00      {ref}         +1.70        OBS','OBS = observed. VOID = rejected by survey lead.',
 'Display values may remain after rejection.','Only OBS qualifies for hourly change.']),'meter'+k)
cases=[
['P1  B-12  Rev 01  ISSUED    toe level  -23.5 m','P2  B-12  Rev 02  ISSUED    toe level  -25.0 m'],
['P1  B-12  Rev 01  ISSUED    toe level  -23.5 m','P2  B-12  Rev 02  ISSUED    see missing annex'],
['P1  B-12  Rev 02  DRAFT     toe level  -25.0 m','P2  B-12  Rev 01  ISSUED    toe level  -23.5 m'],
['P1  B-12  Rev 02  ISSUED    toe level  -25.0 m','P2  B-12  Rev 02  ISSUED    toe level  -24.5 m'],
['P1  B-21  Rev 02  ISSUED    toe level  -25.0 m','P2  B-12  Rev 02  ISSUED    embedment    9.0 m'],
['P1  B-12  Rev 02  ISSUED    toe level  -25.0 m','P2  B-12  Rev 03  DRAFT     toe level  -26.0 m']]
for k,pair in zip('ABCDEF',cases):
 save(sheet('Extracts   /   Foundation schedule',['Local datum M. All values in metres.','']+pair+['','Field note, unsigned','I remember the B-12 toe being -26.0 m.']),'packet'+k)
