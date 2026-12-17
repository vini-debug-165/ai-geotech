"""Fixed six-packet retrieval stress test. No API required."""
import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from ast import literal_eval
from pathlib import Path
cases=literal_eval(Path('specimens.py').read_text().split('cases=')[1].split('for k,pair')[0].strip())
query='B-12 toe level issued revision 02'
with open('retrieval.csv','w',newline='') as out:
 w=csv.writer(out);w.writerow(['packet','first','second','third','top1','filtered','key'])
 for tag,rows,expected in zip('ABCDEF',cases,['P2','hold','hold','hold','hold','P1']):
  docs=rows+['Note I remember the B-12 toe being -26.0 m.']
  vec=TfidfVectorizer()
  matrix=vec.fit_transform(docs)
  scores=(matrix@vec.transform([query]).T).toarray().ravel()
  order=sorted(range(3),key=lambda j:-scores[j])
  def eligible(j):
   return docs[j].split()[1:7]==['B-12','Rev','02','ISSUED','toe','level']
  candidates=[j for j in order if eligible(j)]
  def id_or_hold(js):
   return docs[js[0]].split()[0] if len(js)==1 else 'hold'
  result=[tag,*[docs[j].split()[0]+' %.4f'%scores[j] for j in order],id_or_hold([j for j in order[:1] if eligible(j)]),id_or_hold(candidates),expected]
  w.writerow(result);print(result)
