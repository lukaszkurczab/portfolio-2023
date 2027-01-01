import sys,glob
from PIL import Image
out,w,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((w,round(w*i.height/i.width))) for i in ims]; h=max(i.height for i in ims)
s=Image.new('RGB',(w*cols,h*-(-len(ims)//cols)))
for k,i in enumerate(ims): s.paste(i,(k%cols*w,k//cols*h))
s.save(out,quality=88)
