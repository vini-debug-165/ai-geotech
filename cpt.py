"""Teaching simulation. Run from lab/. No field observations."""
import numpy as np, sklearn
from sklearn.model_selection import StratifiedKFold, GroupKFold, LeaveOneGroupOut
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix,balanced_accuracy_score
rng=np.random.default_rng(603)
rows=[]
for block in range(6):
    bias=rng.normal(0,1.3)
    for i in range(5):
        hole=block*5+i
        contact=rng.uniform(3,9)
        offset=rng.normal(0,0.8)
        for j in range(1,61):
            z=j/5
            y=int(z>=contact)
            qc=8+bias+offset+1.3*y+0.5*np.sin(z)+rng.normal(0,0.18)
            fs=95+8*bias+12*offset-9*y+4*np.cos(z)+rng.normal(0,3)
            rows.append([block,hole,100*block+i*5,z,qc,fs,y])
a=np.array(rows)
np.savetxt('cpt.csv',a,delimiter=',',header='block,hole,x_m,z_m,qc_MPa,fs_kPa,class',comments='')
for scenario in ['base','shifted']:
    if scenario=='shifted':
        a[:,4]+=np.array([0,2,-1,3,-2,1])[a[:,0].astype(int)]
    np.savetxt(scenario+".csv",a,delimiter=",",header="block,hole,x_m,z_m,qc_MPa,fs_kPa,class",comments="")
    X=a[:,2:6]; y=a[:,-1].astype(int)
    print(sklearn.__version__,np.__version__)
    for name,folds in [('row',StratifiedKFold(6,shuffle=True,random_state=39).split(X,y)),('hole',GroupKFold(6).split(X,y,a[:,1])),('block',LeaveOneGroupOut().split(X,y,a[:,0]))]:
        pred=np.full_like(y,-1)
        scores=[]
        for train,test in folds:
            clf=make_pipeline(StandardScaler(),KNeighborsClassifier(5))
            pred[test]=clf.fit(X[train],y[train]).predict(X[test])
            scores.append(round(100*balanced_accuracy_score(y[test],pred[test]),1))
        assert min(pred)>=0
        print(name,confusion_matrix(y,pred),balanced_accuracy_score(y,pred),scores)
        np.savetxt(scenario+name+'.csv',pred,fmt='%d')
