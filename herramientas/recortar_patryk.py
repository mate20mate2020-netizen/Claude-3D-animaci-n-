import cv2,numpy as np,glob
from scipy import ndimage as N
K=61;n=120
EAR=[(274,345),(276,290),(299,235),(344,190),(404,150),(444,135),(467,147),(465,175),(439,225),(404,270),(354,302),(329,342),(312,405),(262,405)]
LEG=[(234,775),(286,775),(240,880),(207,940),(197,985),(180,1004),(110,1004),(150,965),(175,910),(205,830)]
FT=[(300,770),(372,780),(380,850),(357,905),(367,950),(347,1004),(288,1004),(300,940),(322,900)]
LP=[(90,985),(85,950),(105,900),(150,868),(185,870),(175,910),(150,965)]
F=[cv2.imread("pat/f/%04d.png"%(i+1)) for i in range(n)];G=[cv2.cvtColor(f,6) for f in F]
def pm(p):
    m=np.zeros((1004,540),np.uint8);cv2.fillPoly(m,[np.int32(np.round(p))],255);return m
ear={K-1:np.float32(EAR)}
for rng,s in((range(K-1,n-1),1),(range(K-1,0,-1),-1)):
    for i in rng:
        p=ear[i];q=cv2.goodFeaturesToTrack(G[i],120,.005,4,mask=cv2.erode(pm(p),np.ones((9,9))))
        r,st,_=cv2.calcOpticalFlowPyrLK(G[i],G[i+s],q,None,winSize=(31,31),maxLevel=3)
        b,st2,_=cv2.calcOpticalFlowPyrLK(G[i+s],G[i],r,None,winSize=(31,31),maxLevel=3)
        ok=(st[:,0]==1)&(np.abs(b-q).max((1,2))<1)
        M,_=cv2.estimateAffinePartial2D(q[ok],r[ok],ransacReprojThreshold=2);ear[i+s]=p@M[:,:2].T.astype(np.float32)+M[:,2].astype(np.float32)
base=pm(LEG)|pm(FT)|pm(LP);yy,xx=np.mgrid[:1004,:540]
A=[]
for i in range(n):
    m=cv2.imread("pat/c/%04d.png"%(i+1),0).astype(np.float32)/255
    m=np.clip((m-.35)/.4,0,1);m[yy>905]=0;m[(xx>385)]=0
    m=N.binary_fill_holes(N.binary_opening(m>.5,iterations=2));l,c=N.label(m)
    if c:m=l==1+np.argmax(N.sum(m,l,range(1,c+1)))
    A.append((m|(base>0)|(pm(ear[i])>0)).astype(np.float32))
A=np.stack(A);A=N.uniform_filter1d(A,3,axis=0)
for i in range(n):
    al=np.clip((cv2.GaussianBlur(A[i],(0,0),1.6)-.3)/.45,0,1)
    c=255*(F[i].astype(np.float32)/255)**.82
    o=np.dstack([c,al*255]).clip(0,255).astype(np.uint8);cv2.imwrite("pat/o/%04d.png"%(i+1),cv2.resize(o,(716,1332),interpolation=cv2.INTER_CUBIC))
W=np.full((1000,2000,3),(150,60,170),np.uint8)
for j,i in enumerate(range(0,120,12)):
    o=cv2.imread("pat/o/%04d.png"%(i+1),-1);o=cv2.resize(o,(266,495));a=o[...,3:]/255.;x,y=j%7*285,j//7*500
    W[y:y+495,x:x+266]=(o[...,:3]*a+W[y:y+495,x:x+266]*(1-a)).astype(np.uint8)
cv2.imwrite("pat/t2.png",W)
