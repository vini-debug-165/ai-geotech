"""Sensitivity to the generator. Independent RNG streams, same equations as cpt.py."""
import csv,numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score as ba
from sklearn.model_selection import LeaveOneGroupOut

def make(seed,shift):
 rng=np.random.default_rng(seed)
 rows=[]
 for b in range(6):
  bias=rng.normal(0,1.3)
  for i in range(5):
   contact=rng.uniform(3,9);offset=rng.normal(0,.8)
   for j in range(1,61):
    z=j/5; y=int(z>=contact)
    q=8+bias+offset+1.3*y+.5*np.sin(z)+rng.normal(0,.18)
    f=95+8*bias+12*offset-9*y+4*np.cos(z)+rng.normal(0,3)
    rows.append([b,5*b+i,100*b+5*i,z,q+shift*[0,2,-1,3,-2,1][b],f,y])
 return np.array(rows)
assert np.array_equal(make(603,1),np.loadtxt('shifted.csv',delimiter=',',skiprows=1))
with open('replications.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow(['seed','scenario','six_m','depth','all'])
 for seed in range(701,741):
  for shift in (0,1):
   a=make(seed,shift);y=a[:,-1].astype(int)
   scores=[ba(y,a[:,3]>=6)]
   for cols in [[3],[2,3,4,5]]:
    X=a[:,cols];pred=np.full_like(y,-1)
    for train,test in LeaveOneGroupOut().split(X,y,a[:,0]):
     clf=make_pipeline(StandardScaler(),KNeighborsClassifier(5))
     pred[test]=clf.fit(X[train],y[train]).predict(X[test])
    scores.append(ba(y,pred))
   w.writerow([seed,['base','shifted'][shift],*scores])
