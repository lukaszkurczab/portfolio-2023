# finished travel frames take a fraction of the disk as WebP of near original quality; each PNG goes once its copy can be read back
import glob,os
from PIL import Image
for f in sorted(glob.glob('out/?-t?-???.png')):
    o=f[:-3]+'webp'; i=Image.open(f).convert('RGB'); i.save(o+'.part','WEBP',quality=96,method=4)
    with Image.open(o+'.part') as c: c.load(); assert c.size==i.size
    os.replace(o+'.part',o); os.remove(f)
