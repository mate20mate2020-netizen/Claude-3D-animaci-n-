import cv2,numpy as np
from scipy import ndimage as N
n=108;F=[cv2.imread("gat/f/%04d.png"%(i+1)) for i in range(n)]
wm=np.zeros((780,576),np.uint8)
mn=np.min([f.max(2) for f in F[:82]],axis=0);wm[335:445,0:128]=(mn[335:445,0:128]>112)*255
print("marca",int((wm>0).sum()));wm=cv2.dilate(wm,np.ones((5,5),np.uint8))
A=[];C=[]
for i in range(n):
    f=cv2.inpaint(F[i],wm,4,cv2.INPAINT_TELEA);C.append(f)
    g=cv2.GaussianBlur(f,(0,0),1.0).max(2).astype(np.float32);ai=cv2.imread("gat/c/%04d.png"%(i+1),0)>215
    m=g<118;m[722:]&=g[722:]<78;m=N.binary_opening(m,iterations=1)
    l,c=N.label(~m);
    for k,s in enumerate(N.find_objects(l),1):
        h=l[s]==k;a=h.sum();e=s[0].start==0 or s[1].start==0 or s[0].stop==780 or s[1].stop==576
        if not e and (a<700 or ai[s][h].mean()>.6 and a<6000): m[s]|=h
    l,c=N.label(m);m=l==1+np.argmax(N.sum(m,l,range(1,c+1)));A.append(m)
for i in range(n):
    m=A[i];al=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)-.45)/.45,0,1)
    inn=N.binary_erosion(m,iterations=5).astype(np.float32);w=cv2.GaussianBlur(inn,(0,0),5)[...,None]
    fc=C[i].astype(np.float32);sm=cv2.GaussianBlur(fc*inn[...,None],(0,0),5)/np.maximum(w,1e-3)
    ed=np.clip(1-N.distance_transform_edt(m)/5,0,1)[...,None]*(w>.02);fc=fc*(1-ed)+np.minimum(fc,sm)*ed
    c=255*(fc/255)**.95
    H=44;c=np.vstack([np.repeat(c[2:3],H,0),c]);al=np.vstack([np.zeros((H,576),np.float32),al])
    row=al[H+2]>.5;l,k=N.label(row)
    for s in N.find_objects(l):
        x0,x1=s[0].start,s[0].stop;w=x1-x0
        if w<6 or w>140: continue
        ri=x0>330 or (x0+x1)/2>300;h=min(H-3,w*.62);ax=x1-w*.22 if ri else x0+w*.22
        tr=np.zeros(al.shape,np.uint8);cv2.fillPoly(tr,[np.int32([(x0*8,(H+4)*8),(x1*8,(H+4)*8),((ax+3)*8,(H-h)*8),((ax-3)*8,(H-h)*8)])],255,cv2.LINE_AA,3)
        tr=cv2.GaussianBlur(tr.astype(np.float32)/255,(0,0),1.0);al=np.maximum(al,np.where(np.arange(al.shape[0])[:,None]<H+3,tr,0))
        c[:H]=np.where(tr[:H,:,None]>.02,np.median(c[H+2,x0+2:max(x1-2,x0+3)],axis=0),c[:H])
    c=cv2.GaussianBlur(c,(0,0),.01) if 0 else c;o=np.dstack([c,al*255]).clip(0,255).astype(np.uint8);cv2.imwrite("gat/o/%04d.png"%(i+1),cv2.resize(o,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC))
W=np.full((1180,2000,3),(150,60,170),np.uint8)
for j,i in enumerate((1,4,8,16,20,22,26,30,40,42,60,64,70,76,80,86,92,98,104,107,108)):
    o=cv2.resize(cv2.imread("gat/o/%04d.png"%i,-1),(284,385));a=o[...,3:]/255.;x,y=j%7*285,j//7*390
    W[y:y+385,x:x+284]=(o[...,:3]*a+W[y:y+385,x:x+284]*(1-a)).astype(np.uint8)
cv2.imwrite("gat/t2.png",W)
