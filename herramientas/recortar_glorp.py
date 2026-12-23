# Glorp: fondo blanco -> transparente. 3 clips, solo la vuelta que no se repite, a 24 fps
import cv2,numpy as np,os
from scipy import ndimage as N
CL=dict(glorp_repitan=(1,96,(80,495)),glorp_golpe=(290,69,(121,454)),glorp_tranqui=(497,124,(92,482)))
T=[]
import sys
for name,(a,n,(y0,y1)) in CL.items():
    if len(sys.argv)>1 and name!=sys.argv[1]: continue
    os.makedirs("v4/"+name,exist_ok=True);k=int(n*24/30)
    for j in range(k):
        f=cv2.imread("v4/f/%04d.png"%(a+int(j*30/24)))[y0+2:y1-2]
        f=cv2.resize(f,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);f=cv2.bilateralFilter(f,7,28,5)
        g=f.astype(np.float32);mx=g.max(2);mn=g.min(2);bg=mn>214
        m=N.binary_closing(np.pad(~bg,16,mode="edge"),iterations=7)[16:-16,16:-16];l,c=N.label(m);m=l==1+np.argmax(N.sum(m,l,range(1,c+1)))
        l,c=N.label(~m);s=N.sum(~m,l,range(1,c+1));sm=np.isin(l,[i+1 for i in range(c) if s[i]<260]);m|=sm
        sp=(sm|((mn>165)&N.binary_erosion(m,iterations=10))).astype(np.uint8)*255                      # chispitas blancas
        if sp.any(): f=cv2.inpaint(f,cv2.dilate(sp,np.ones((5,5))),4,cv2.INPAINT_TELEA);g=f.astype(np.float32)
        p=np.pad(m.astype(np.float32),((0,20),(0,0)),mode="edge");al=cv2.GaussianBlur(p,(0,0),4)[:-20];al=np.clip((al-.55)/.28,0,1)
        inn=N.binary_erosion(m,iterations=7,border_value=1).astype(np.float32);w=cv2.GaussianBlur(inn,(0,0),6)[...,None];b=cv2.GaussianBlur(g*inn[...,None],(0,0),6)/np.maximum(w,1e-3)
        ed=np.clip(1-N.distance_transform_edt(m)/9,0,1)[...,None]*(w>.02);g=g*(1-ed)+np.minimum(g,b)*ed
        h=cv2.cvtColor(np.clip(g,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.35,0,255);g=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR)
        o=np.dstack([g,(al*255).astype(np.uint8)]);cv2.imwrite("v4/%s/%04d.png"%(name,j+1),o)
        if j%max(1,k//7)==0:T.append((o,name))
    print(name,k,o.shape)
W=np.full((900,2100,3),(150,60,170),np.uint8);row={};
for o,name in T:
    r=list(CL).index(name);c=row.get(r,0);row[r]=c+1
    if c>6:continue
    q=cv2.resize(o,(298,int(298*o.shape[0]/o.shape[1])))[:290];a=q[...,3:]/255.;y,x=r*300,c*300;W[y:y+q.shape[0],x:x+298]=(q[...,:3]*a+W[y:y+q.shape[0],x:x+298]*(1-a)).astype(np.uint8)
cv2.imwrite("v4/t_%s.png"%sys.argv[1],W)
