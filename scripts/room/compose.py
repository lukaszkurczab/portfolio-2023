# out/*.png -> public/room and src/room/*.json: real screenshots on the sharp stills, travel frames, masks, scene data
import json,os,glob,shutil,base64,io,numpy as np
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__))); PUB='../../public/room/'; SRC='../../src/room/'; os.makedirs(PUB,exist_ok=True); os.makedirs(SRC,exist_ok=True)
SCREEN={'hero':'p-practice.png','phone':'p-practice.png','mac':'cc-today.png'}
def screen(a,shot,quad): # puts the exact screenshot into the four corners of the display
    H,W=a.shape[:2]; s=Image.open('screens/'+SCREEN[shot]).convert('RGB'); w,h=s.size; q=[(x*W,y*H) for x,y in quad]
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],radius=0 if shot=='mac' else 330,fill=255); m=m.resize((w,h),Image.LANCZOS)
    x0,y0=[int(min(p[i] for p in q))-4 for i in (0,1)]; x1,y1=[int(max(p[i] for p in q))+5 for i in (0,1)]; K=3; A=[];B=[]
    for (u,v),(x,y) in zip(((0,0),(w,0),(w,h),(0,h)),q):
        x=(x-x0)*K; y=(y-y0)*K; A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    c=tuple(np.linalg.solve(np.array(A),np.array(B))); n=(x1-x0,y1-y0)
    big=lambda i:np.asarray(i.transform((n[0]*K,n[1]*K),Image.PERSPECTIVE,c,Image.BICUBIC).resize(n,Image.LANCZOS),np.float32)
    S,M=big(s),big(m)[...,None]/255; p=a[y0:y1,x0:x1]; p[:]=p*(1-M)+S*M
def lively(shot,L): # the lights that move on the page: the brightest discs, or dark windows large enough to see and spread over the town
    if shot!='end': return sorted(L,key=lambda l:-l[6])[:48]
    L=[l for l in L if .003<l[2]<.011 and l[1]>.1]; np.random.default_rng(5).shuffle(L); K=[]
    for l in L:
        if all(np.hypot(l[0]-k[0],l[1]-k[1])>.05 for k in K): K.append(l)
    return K[:44]
scene,tiny={},{}
for dev in 'DM':
    stops={}; tiny[dev]={}; P=json.load(open(f'out/{dev}-path.json')); shutil.copy(f'out/{dev}-room.bin',PUB)
    for shot in ('hero','phone','mac','exp','door','end'):
        f=f'out/{dev}-{shot}.png'
        if not os.path.exists(f): print('missing',f); continue
        a=np.asarray(Image.open(f).convert('RGB'),np.float32).copy(); H,W=a.shape[:2]; J=json.load(open(f[:-3]+'json'))
        if J['quad']: screen(a,shot,J['quad'])
        a+=np.random.default_rng(1).normal(0,1.3,(H,W,1)); im=Image.fromarray(np.clip(a+.5,0,255).astype('uint8'))
        for t,q in ((1440,80),(2400,76)) if dev=='D' else ((780,80),(1170,76)): im.resize((t,round(t*H/W)),Image.LANCZOS).save(f'{PUB}{dev}-{shot}-{t}.webp',quality=q,method=6)
        if dev+shot=='Dhero': h=round(2400*630/1200); im.crop((0,H-h-60,W,H-60)).resize((1200,630),Image.LANCZOS).save('../../app/opengraph-image.jpg',quality=84)
        b=io.BytesIO(); im.resize((20,round(20*H/W)),Image.LANCZOS).save(b,'webp',quality=50,method=6); tiny[dev][shot]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
        k=Image.open(f'out/{dev}-mask-{shot}.png').convert('L').resize((640,410) if dev=='D' else (390,round(390*H/W)),Image.LANCZOS); z=Image.new('RGBA',k.size); z.putalpha(k); z.save(f'{PUB}{dev}-mask-{shot}.webp',quality=60,alpha_quality=60,method=6)
        stops[shot]={'asp':round(H/W,4),'cam':P['cam'][shot],'lights':[[round(v,4 if shot=='end' else 3) for v in l] for l in lively(shot,J['lights'])] if shot in ('hero','phone','end') else []}
    for f in sorted(glob.glob(f'out/{dev}-t?-*.webp')):
        o=PUB+os.path.basename(f)[:-4]+'avif'
        if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f): Image.open(f).convert('RGB').save(o,quality=40,speed=4)
    scene[dev]={'screens':P['screens'],'stops':stops,'path':[P[f't{i}'] for i in range(1,6)]}
# the right edge falls in the gap between two steps of the task: no word is cut and the text stays large; the size is also in app/page.tsx
Image.open('screens/cc-today.png').convert('RGB').crop((420,352,1242,907)).save(PUB+'command-center-closeup.webp',quality=82,method=6)
for n,f,w in (('phone','p-practice',900),('mac','cc-today',1920)): i=Image.open(f'screens/{f}.png').convert('RGB'); i.resize((w,round(w*i.height/i.width)),Image.LANCZOS).save(f'{PUB}screen-{n}.webp',quality=80,method=6)
json.dump(scene,open(SRC+'scene.json','w')); json.dump(tiny,open(SRC+'tiny.json','w'))
