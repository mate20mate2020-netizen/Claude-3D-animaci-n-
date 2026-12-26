# recorta un clip con fondo casi negro -> PNG con transparencia (2x)
import sys,glob,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
from concurrent.futures import ProcessPoolExecutor
I,O=sys.argv[1:3]
def go(f):
    im=Image.open(f).convert("RGB");im=im.resize((im.width*2,im.height*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,70,2))
    a=np.asarray(im,np.float32);v=N.gaussian_filter(a.max(2),1.1)
    m=v>29;m=N.binary_closing(np.pad(m,8),iterations=5)[8:-8,8:-8]
    l,n=N.label(~m);s=N.sum(~m,l,range(1,n+1));small=[i+1 for i in range(n) if s[i]<900];m|=np.isin(l,small)   # ojos, muescas del escudo
    l,n=N.label(m);s=N.sum(m,l,range(1,n+1));m=np.isin(l,[i+1 for i in range(n) if s[i]>700])
    al=N.gaussian_filter(m.astype(np.float32),1.0);al=np.clip((al-.25)/.6,0,1)
    c=255*np.clip(a*1.12/255,0,1)**.8
    Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype("uint8"),"RGBA").save(O+"/"+os.path.basename(f))
    d=np.asarray(Image.open(f).convert("L").resize((60,46)),np.float32);return d
if __name__=="__main__":
    fs=sorted(glob.glob(I+"/*.png"))
    with ProcessPoolExecutor(4) as e:D=list(e.map(go,fs))
    print("se parece a 0:",[(i,round(float(np.abs(D[i]-D[0]).mean()),1)) for i in range(80,len(D))])
