# Screens for the travel frames: finds the light that the AgX view transform turns back into the exact PNG colours.
import bpy, numpy as np, os, tempfile
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sc=bpy.context.scene; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
T=tempfile.mkdtemp()
def fwd(x):
    h,w=x.shape[:2]; i=bpy.data.images.new('t',w,h,float_buffer=True); i.colorspace_settings.name='Linear Rec.709'
    i.pixels.foreach_set(np.dstack([x,np.ones((h,w))])[::-1].astype(np.float32).ravel()); i.update(); i.save_render(T+'/t.png',scene=sc); bpy.data.images.remove(i)
    j=bpy.data.images.load(T+'/t.png'); j.colorspace_settings.name='Non-Color'; b=np.empty(w*h*4,np.float32); j.pixels.foreach_get(b); bpy.data.images.remove(j); return b.reshape(h,w,4)[::-1,:,:3]
for name,src,w,r in (('phone','screens/p-practice.png',603,.125),('mac','screens/cc-today.png',1440,.0)):
    im=Image.open(src).convert('RGB'); h=round(w*im.height/im.width); im=im.resize((w,h),Image.LANCZOS)
    y=lin(np.asarray(im)/255.); x=np.clip(y,.0005,None)
    for k in range(40): x=np.clip(x*(np.clip(y,.0004,.97)/np.clip(lin(fwd(x)),.0002,None))**.7,1e-5,30)
    print(name,'max error /255', np.percentile(np.abs(fwd(x)*255-np.asarray(im)),[50,95,99.5]))
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*w*2,fill=255); a=np.asarray(m.resize((w,h)))/255.
    np.save(f'scr-{name}.npy',np.dstack([x,a]).astype(np.float32))
