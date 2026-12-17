"""Exploratory tests after viewing the original spatial results."""
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score as ba
import numpy as np,csv
a=np.loadtxt('shifted.csv',delimiter=',',skiprows=1)
y=a[:,-1].astype(int)
out=[]
for title,cols in [('depth',[3]),('position',[2,3]),('channels',[4,5]),('no_qc',[2,3,5]),('no_fs',[2,3,4]),('no_x',[3,4,5]),('all',[2,3,4,5])]:
 X=a[:,cols]
 pred=np.full_like(y,-1); votes=np.full_like(y,-1)
 for train,test in LeaveOneGroupOut().split(X,y,a[:,0]):
  model=make_pipeline(StandardScaler(),KNeighborsClassifier(5))
  model.fit(X[train],y[train]);pred[test]=model.predict(X[test])
  votes[test]=np.rint(model.predict_proba(X[test]).max(axis=1)*5)
 out.append([title,int(sum(pred!=y)),round(100*ba(y,pred),2)]+[round(100*ba(y[a[:,0]==i],pred[a[:,0]==i]),2) for i in range(6)])
 print(out[-1])
with open('ablation.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['features','errors','pooled_BA']+list(range(6)));w.writerows(out)
assert np.array_equal(pred,np.loadtxt('shiftedblock.csv'))
for k in [3,4,5]:
 keep=votes>=k
 print('votes',k,sum(keep),sum((pred!=y)&keep),np.round(100*np.mean(pred[keep]!=y[keep]),2))
np.savetxt('block_votes.csv',np.c_[a[:,:4],y,pred,votes],delimiter=',',header='block,hole,x,z,label,pred,votes',comments='',fmt='%g')
byhole=[]
for i in range(30):
 ix=a[:,1]==i; truth=y[ix]; yp=pred[ix];z=a[ix,3]
 transitions=np.sum(np.diff(yp)!=0)
 candidate=np.array([np.sum((np.arange(60)>=j)!=yp) for j in range(61)])
 best=np.where(candidate==candidate.min())[0]
 byhole.append([i,int(truth.argmax()),int(yp.sum()),int(transitions),int(sum(truth!=yp)),int(best.min()),int(best.max()),int(len(best)),int(abs(best.min()-truth.argmax()))])
with open('contacts.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('hole first_true_index positive_rows transitions errors earliest_index latest_index ties abs_steps_earliest'.split());w.writerows(byhole)
h=np.array(byhole)
print('transitions, ties, edge, median and max distance',np.unique(h[:,3],return_counts=True),sum(h[:,7]>1),sum(np.isin(h[:,5],[0,60])),np.median(h[:,-1]),max(h[:,-1]))
print(h[25:])
