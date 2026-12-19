import sys, glob
from PIL import Image
d = sys.argv[1]; fs = sorted(glob.glob(d + '/[0-9]*.jpg')); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; cols = int(sys.argv[2]) if len(sys.argv) > 2 else len(ims); rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(d + '/sheet.jpg', quality=85)
