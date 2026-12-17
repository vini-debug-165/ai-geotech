"""Audit the six supplied out-of-fold prediction files."""
import numpy as np
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
base=np.loadtxt('base.csv',delimiter=',',skiprows=1)
for scene,expected in [('base',[100.,98.54,98.68]),('shifted',[99.83,96.36,74.32])]:
    data=np.loadtxt(scene+'.csv',delimiter=',',skiprows=1)
    assert data.shape==(1800,7)
    if scene=='shifted':
        assert np.allclose(data[:,4]-base[:,4],np.repeat([0,2,-1,3,-2,1],300))
        assert np.array_equal(np.delete(data,4,1),np.delete(base,4,1))
    for mode,ref in zip(['row','hole','block'],expected):
        p=np.loadtxt(scene+mode+'.csv')
        y=data[:,-1]
        ba=round(100*balanced_accuracy_score(y,p),2)
        assert ba==ref
        print(scene,mode,ba,int((p!=y).sum()),confusion_matrix(y,p).tolist())
