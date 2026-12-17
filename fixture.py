import csv
expected=[(False,16,None),(True,15,None),(True,None,None),(True,20,97.9),(True,20,None),(True,20,None)]
with open('fixture.csv') as f:
 rows=list(csv.DictReader(f))
assert len(rows)==6
for r,want in zip(rows,expected):
 current=r['rev']=='02'
 n=sum(int(r[k]) for k in ('b2','b3')) if all(r[k]=='150' for k in ['p1','p2','p3']) and all(r[k].isdigit() for k in ['b1','b2','b3']) else None
 z=round(float(r['ground'])-float(r['depth']),2) if current and r['datum']=='SITE-A' and 'NULL' not in (r['ground'],r['depth']) else None
 assert (current,n,z)==want
 print(r['case_id'],current,n,z)
assert 30*10-180-3*45==-15
