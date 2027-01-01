# ---- the town outside: one sharp picture from krakow.py, thrown out of focus here (radius in metres on the plane at y=3)
def disc(n,m,r): # round lens, a little brighter at the rim
    y,x=np.minimum(np.arange(n),n-np.arange(n))[:,None],np.minimum(np.arange(m),m-np.arange(m))[None]; d=np.hypot(x,y); k=np.clip(r-d+.5,0,1)*(.8+.2*np.minimum(1,d/max(r,1e-6))**5); return k.astype(np.float32)
def conv(a,ks): # sum of a*k
    K_=sum(np.fft.rfft2(k) for k in ks); return np.stack([np.fft.irfft2(np.fft.rfft2(a[...,i])*K_,s=a.shape[:2]) for i in range(a.shape[-1])],-1).astype(np.float32)
def gauss(n,m,s,g): y,x=np.minimum(np.arange(n),n-np.arange(n))[:,None],np.minimum(np.arange(m),m-np.arange(m))[None]; k=np.exp(-(x*x+y*y)/2/s/s); return k/k.sum()*g
CP=3.6; CK,CT,CB=2.56,.56,-.48   # the plane is the picture seen from 3.6 m; its width, top and bottom slope
_st=[(-.5,(.02,.028,.045)),(-.1,(.075,.10,.15)),(.0,(.078,.110,.172)),(.07,(.05,.085,.15)),(.17,(.026,.052,.105)),(.56,(.012,.026,.06))]   # the evening sky
def sky(ppu,top,rows): s_=top-(np.arange(rows)+.5)/ppu; return np.stack([np.interp(s_,[q[0] for q in _st],[q[1][i] for q in _st]) for i in range(3)],-1)[:,None].astype(np.float32)
def town(a,ppu,top): # a strip over the sky, with the glow round every lamp
    a=a.astype(np.float32); a=a[...,:3]+sky(ppu,top,len(a))*(1-a[...,3:]); n=round(.07*ppu); b=np.pad(np.maximum(a-.35,0),((n,n),(n,n),(0,0))); h,w,_=b.shape
    return a+conv(b,[gauss(h,w,s*ppu/2300,g) for s,g in ((5,.16),(24,.10),(75,.05))])[n:-n,n:-n]
_l=np.load('out/krakow-low.npy'); LP=_l.shape[1]/CK; LOW=town(np.concatenate([np.zeros((round((CT-CB)*LP)-len(_l),*_l.shape[1:]),_l.dtype),_l]),LP,CT)
HX0,HX1,HT,HP=-.33,.45,.085,3500; _p,_q=np.load('out/krakow-a.npy'),np.load('out/krakow-b.npy'); _n=round(.02*HP); HI=town(np.concatenate([_p[:,:-_n],_q[:,_n:]],1),HP,HT); del _l,_p,_q   # the two strips meet in the middle of their overlap
# the lights that turn into discs when the window is out of focus: street lamps near and far, some windows
_r=np.random.default_rng(3); _L=json.load(open('out/krakow.json'))['lamps']; _L=[_L[i] for i in _r.permutation(len(_L))]; DISCS=[]
for x,z,y,g in _L:
    if abs(x)<1.25 and all(math.hypot(x-d[0],z-d[1])>.011 for d in DISCS): DISCS.append((x,z,*[(1,.48,.16),(1,.56,.24),(1,.40,.11),(1,.68,.38)][_r.integers(4)],_r.uniform(.25,.95) if _r.random()<.45 else _r.uniform(.05,.22)))
    if len(DISCS)>=230: break
for i in range(34): DISCS.append((_r.uniform(-1.2,1.2),_r.uniform(-.16,-.05),*[(.65,.82,1),(.85,.92,1),(1,.12,.06),(.95,.9,.8)][_r.integers(4)],_r.uniform(.08,.32)))
CX_=-.47 if DEV=='D' else -.64   # where the town stands to the side, so that the last stop has its landmarks beside the text (wide) or straight ahead (portrait)
quiet=lambda x:.4+.6*min(1,max(0,(x*CP+CX_+.3)/.7)) if x*CP+CX_>-1.8 else .4   # calmer behind the name
R0=.064
def blurred(a,ppu,x0,top,r):
    pr=r*ppu/CP; h,w,_=a.shape
    if pr<.6: return a
    k=disc(h,w,pr); pts=np.zeros((h,w,3),np.float32); g=min(5/.95,(R0/r)**2)*min(1,r/.006)
    for x,z,*c,b in DISCS:
        i,j=int((top-z)*ppu),int((x-x0)*ppu)
        if 0<=i<h and 0<=j<w: pts[i,j]+=np.array(c)*b*g*quiet(x)
    a=conv(a,[k/k.sum()])+np.maximum(conv(pts,[k]),0); e=int(pr)+2; a[:e]=a[e:e+1]; a[-e:]=a[-e-1:-e]; return a
def faded(a): # fades out at its border into the small picture
    f=lambda n:np.clip((np.minimum(np.arange(n),np.arange(n)[::-1])-20)/70,0,1); return (f(a.shape[0])[:,None]*f(a.shape[1])[None])[...,None].astype(np.float32)
cm=bpy.data.materials.new('city'); cm.use_nodes=True; t=cm.node_tree; t.nodes.clear()
o=t.nodes.new('ShaderNodeOutputMaterial'); em=t.nodes.new('ShaderNodeEmission'); ti_city=t.nodes.new('ShaderNodeTexImage'); t.links.new(em.outputs[0],o.inputs[0]); ti_city.extension='EXTEND'
ti_hi=t.nodes.new('ShaderNodeTexImage'); ti_hi.extension='CLIP'; _u=t.nodes.new('ShaderNodeUVMap'); _m=t.nodes.new('ShaderNodeMapping'); _h=HI.shape[0]/HP; _w=HI.shape[1]/HP
_m.inputs['Scale'].default_value=(CK/_w,(CT-CB)/_h,1); _m.inputs['Location'].default_value=((-CK/2-HX0)/_w,(CB-HT+_h)/_h,0); t.links.new(_u.outputs[0],_m.inputs[0]); t.links.new(_m.outputs[0],ti_hi.inputs[0])
_x=t.nodes.new('ShaderNodeMix'); _x.data_type='RGBA'; t.links.new(ti_hi.outputs[1],_x.inputs[0]); t.links.new(ti_city.outputs[0],_x.inputs[6]); t.links.new(ti_hi.outputs[0],_x.inputs[7]); t.links.new(_x.outputs[2],em.inputs[0])
city=grid('city',1,1,lambda u,v:((u-.5)*CK*CP,0,(CB+v*(CT-CB)*1.4)*CP),cm)   # the sky goes on above the picture
for q in city.data.uv_layers[0].data: q.uv.y*=1.4; city.visible_shadow=False; city.location=(CX_,3,.4)
_now=[None]
def focus(r):
    r=0 if r<.0005 else r; key=round(r,4)
    if _now[0]==key: return
    _now[0]=key
    for ti,im,al in ((ti_city,blurred(LOW,LP,-CK/2,CT,r),1),(ti_hi,*((lambda q:(q,faded(q)))(blurred(HI,HP,HX0,HT,r)) if r<.02 else (np.zeros((2,2,3),np.float32),0)))):   # far out of focus the small picture is enough
        h,w,_=im.shape; old=ti.image; bi=bpy.data.images.new('city',w,h,alpha=True,float_buffer=True); bi.colorspace_settings.name='Linear Rec.709'; bi.alpha_mode='CHANNEL_PACKED'
        bi.pixels.foreach_set(np.concatenate([im,np.broadcast_to(np.float32(al),(h,w,1))],-1)[::-1].astype(np.float32).ravel()); bi.update(); ti.image=bi
        if old: bpy.data.images.remove(old)
