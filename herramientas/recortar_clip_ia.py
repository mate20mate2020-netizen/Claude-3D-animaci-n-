# recorta un personaje cuadro por cuadro con IA. uso: keyai.py <dir> <salida> <parte> <de> [paso]
import sys,os,glob,numpy as np,onnxruntime as ort
from PIL import Image
from scipy import ndimage as N
I,O,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);st=int(sys.argv[5]) if len(sys.argv)>5 else 1
so=ort.SessionOptions();so.intra_op_num_threads=1
net=ort.InferenceSession(os.path.join(os.path.dirname(os.path.abspath(__file__)),"models/isnet-general-use.onnx"),so,providers=["CPUExecutionProvider"])
for f in sorted(glob.glob(I+"/*.png"))[::st][k::n]:
    im=Image.open(f).convert("RGB");a=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255-.5
    m=net.run(None,{net.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    Image.fromarray((m*255).astype("uint8")).resize(im.size,Image.LANCZOS).save(O+"/"+os.path.basename(f))
