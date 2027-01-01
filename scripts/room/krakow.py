# the evening city outside the window, built once, a strip at a time: python krakow.py <name> <left> <right> <top> <bottom> <pixels per 1 of slope> <samples> -> out/krakow-<name>.npy (linear light, clear sky), out/krakow.json (street lamps, and dark windows that may light up)
# metres, the eye at (0,0,0), y into the town; the edges are slopes: metres aside or up for every metre ahead
import bpy, math, sys, json, os, numpy as np
from mathutils import Vector, Matrix
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NAME=sys.argv[1]; L_,R_,T,B,PPU=map(float,sys.argv[2:7]); SPP=int(sys.argv[7]); K=R_-L_; W,H=round(PPU*K),round(PPU*(T-B)); GZ=-54; HAZE=1050
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rng=np.random.default_rng(4)
def mat(name,c,rough=.85,em=None,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Specular IOR Level'].default_value=.25
    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='tone'; n=t.nodes.new('ShaderNodeTexNoise'); g=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'],n.inputs[0]); n.inputs['Scale'].default_value=noise or .25; n.inputs['Detail'].default_value=6
    r=t.nodes.new('ShaderNodeMapRange'); t.links.new(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.25; r.inputs[2].default_value=.75; r.inputs[3].default_value=.55; r.inputs[4].default_value=1.35
    x=t.nodes.new('ShaderNodeVectorMath'); x.operation='MULTIPLY'; t.links.new(a.outputs['Color'],x.inputs[0]); t.links.new(r.outputs[0],x.inputs[1]); t.links.new(x.outputs[0],b.inputs['Base Color'])
    if name in('roof','brick'): # rows of tiles or stone
        v=t.nodes.new('ShaderNodeTexWave'); v.bands_direction='Z'; v.inputs['Scale'].default_value=.75 if name=='roof' else 1.2; v.inputs['Distortion'].default_value=1.2; v.inputs['Detail Scale'].default_value=3; t.links.new(g.outputs['Position'],v.inputs[0])
        q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.5 if name=='roof' else .12; q.inputs[2].default_value=.75 if name=='roof' else .94; t.links.new(v.outputs[1],q.inputs[0]); y=t.nodes.new('ShaderNodeVectorMath'); y.operation='SCALE'; t.links.new(x.outputs[0],y.inputs[0]); t.links.new(q.outputs[0],y.inputs['Scale']); t.links.new(y.outputs[0],b.inputs['Base Color'])
    return m
M={k:mat(k,(.3,.3,.3),r,noise=n) for k,r,n in (('wall',.9,.3),('roof',.75,.9),('brick',.9,1.2),('metal',.5,.5),('gold',.35,.5),('tree',1,.6))}
Q={k:([],[],[]) for k in M}                                  # points, faces, tone of every face
def poly(k,pts,tone): v,f,c=Q[k]; n=len(v); v.extend(map(tuple,pts)); f.append(tuple(range(n,n+len(pts)))); c.append(tone)
def xf(o,a): c,s=math.cos(a),math.sin(a); return lambda x,y,z:(o[0]+x*c-y*s,o[1]+x*s+y*c,o[2]+z)
def loft(k,P,rings,n,tone,rot=0,cap=True): # rings: (z, radius) of an n-sided solid
    R=[[P(r*math.cos(rot+2*math.pi*i/n),r*math.sin(rot+2*math.pi*i/n),z) for i in range(n)] for z,r in rings]
    for a,b in zip(R,R[1:]):
        for i in range(n): poly(k,(a[i],a[(i+1)%n],b[(i+1)%n],b[i]),tone)
    if cap: poly(k,R[-1],tone)
def sq(k,P,rings,tone): loft(k,P,[(z,r*math.sqrt(2)) for z,r in rings],4,tone,math.pi/4)
def block(k,P,x0,x1,y0,y1,z0,z1,tone):
    for a,b in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): poly(k,(P(*a,z0),P(*b,z0),P(*b,z1),P(*a,z1)),tone)
    poly(k,(P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1)),tone)
def roof(P,x0,x1,y0,y1,z,h,tone,hip=0,e=.5,wall=None,k='roof'): # the ridge runs along x
    x0-=e*(hip>0);x1+=e*(hip>0);y0-=e;y1+=e;ym=(y0+y1)/2; a,b=P(x0+hip,ym,z+h),P(x1-hip,ym,z+h)
    poly(k,(P(x0,y0,z),P(x1,y0,z),b,a),tone); poly(k,(P(x1,y1,z),P(x0,y1,z),a,b),tone)
    for q in ((P(x0,y1,z),P(x0,y0,z),a),(P(x1,y0,z),P(x1,y1,z),b)): poly(k if hip else 'wall',q,tone if hip else wall)
# windows: one mesh, a small picture for each of 16 kinds (curtain, blind, half lit, cross bars)
WV,WF,WU,WC=[],[],[],[]; DARK=[]; wr=np.random.default_rng(8)
warm=[(1,.50,.19),(1,.58,.27),(1,.43,.13),(1,.68,.38),(1,.62,.30)]; cool=[(.66,.80,1),(.92,.95,1)]
def window(P,x,z,w,h,lit,y=-.06,side=False,g=None,hide=False):
    was=lit; q=[P(*((x+dx,y) if not side else (y,x+dx)),z+dz) for dx,dz in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))]
    near=q[0][1]; quarter=.5+.5*math.sin(q[0][0]/37+1)*math.sin(near/29)   # more people at home in the middle distance, in some quarters more than in others
    if not lit and not hide and wr.random()<.62*quarter*math.exp(-((near-420)/260)**2): lit=True; g=min(3,wr.lognormal(-.3,.7)); c=tuple(v*g for v in warm[wr.integers(5)])
    elif lit: c=warm[rng.integers(5)] if rng.random()<.93 else cool[rng.integers(2)]; g=g or min(3.2,rng.lognormal(-.25,.75)); c=tuple(v*g for v in c)
    else: c=(.012,.017,.026)
    n=len(WV); WV.extend(q); WF.append((n,n+1,n+2,n+3)); i=(int(wr.integers(15)) if was!=lit else int(rng.integers(16))) if lit else 15; WU.append(i); WC.append(c)
    if not lit and not hide: DARK.append([sum(p[i] for p in q)/4 for i in range(3)]+[w,h])
plaster=[(.34,.27,.18),(.30,.25,.20),(.36,.32,.26),(.28,.22,.15),(.25,.24,.22),(.33,.24,.17),(.38,.34,.27)]; tiles=[(.16,.065,.035),(.13,.055,.035),(.10,.05,.04),(.06,.066,.075),(.085,.08,.08),(.19,.08,.04)]
def jit(c,a=.18): k=1+rng.normal(0,a); return tuple(max(.01,v*k) for v in c)
def house(x,y,a,w,d,h,rh,far=0,p=.36):
    P=xf((x,y,GZ),a); wt,rt=jit(plaster[rng.integers(7)]),jit(tiles[rng.integers(6)]); flip=rng.random()<.28
    block('wall',P,-w/2,w/2,0,d,0,h,wt)
    if flip: # the gable looks at the street
        P2=lambda u,v,z,P=P:P(v-w/2,u,z); roof(P2,0,d,0,w,h,rh*1.15,rt,0,.3,wt)
    else: roof(P,-w/2,w/2,0,d,h,rh,rt,rng.choice([0,0,2.5]),.5,wt)
    if far: 
        for i in range(rng.integers(2,8)): window(P,rng.uniform(-w/2+1,w/2-1),rng.uniform(h*.5,h-2.5),1.3,1.7,True)
        return
    block('wall',P,-w/2-.1,w/2+.1,-.35,0,h-.55,h,tuple(v*1.15 for v in wt))
    for i in range(rng.integers(1,4)): # chimneys
        cx,cy=rng.uniform(-w/2+.8,w/2-.8),d*rng.uniform(.3,.7); t=h+rh*(.9+.35*rng.random()); block('wall',P,cx-.55,cx+.55,cy-.4,cy+.4,h,t,jit((.17,.11,.08))); block('wall',P,cx-.7,cx+.7,cy-.55,cy+.55,t-.3,t,(.10,.09,.08))
    pale=tuple(q*1.45 for q in wt); fl=max(2,int(h/3.7)); n=max(2,int(w/2.7)); off=rng.random()<.12; home=rng.random(n*fl+99)
    for j in range(fl):
        for i in range(n):
            u,v,t=(i-(n-1)/2)*(w-2.2)/max(1,n-1)*.94,(j+.36)*h/fl,2.0 if j<fl-1 else 1.6; window(P,u,v,1.15,t,home[j*n+i]<(0 if off else p))
            if y<700: block('wall',P,u-.8,u+.8,-.16,0,v-.3,v-.08,pale); [block('wall',P,a,b,-.045,0,c,e,pale) for a,b,c,e in ((u-.8,u-.58,v-.08,v+t+.22),(u+.58,u+.8,v-.08,v+t+.22),(u-.58,u+.58,v+t,v+t+.22))]
    for i in range(int(d/3.6)):
        for j in range(fl):
            if rng.random()<.6:
                for s in (-w/2-.06,w/2+.06): window(P,2+i*3.5,(j+.36)*h/fl,1.1,1.8,rng.random()<p*.8,s,True)
    if not flip and rng.random()<.6: # lit attic: dormers
        for i in range(rng.integers(1,4)):
            cx=rng.uniform(-w/2+1.6,w/2-1.6); y0=d*.11; z0=h+.5; block('wall',P,cx-.8,cx+.8,y0,y0+2.2,z0,z0+1.7,wt); roof(lambda u,v,z,P=P:P(cx-.95+v,u,z),y0-.2,y0+2.6,.3,1.6,z0+1.7,.8,rt,0,.3,wt); window(P,cx,z0+.25,.9,1.2,rng.random()<.6,y0-.05)
def tree(x,y,r,z=0):
    n=7
    for i in range(3):
        o=(x+rng.normal(0,r*.5),y+rng.normal(0,r*.5),GZ+z+r*rng.uniform(.9,1.5)); q=r*rng.uniform(.6,1); P=xf(o,rng.uniform(0,6)); J=rng.uniform(.78,1.2,(6,n))
        R=[[P(q*math.sin(math.pi*(j+.5)/6)*math.cos(6.2832*i/n)*J[j,i],q*math.sin(math.pi*(j+.5)/6)*math.sin(6.2832*i/n)*J[j,i],q*1.15*-math.cos(math.pi*(j+.5)/6)) for i in range(n)] for j in range(6)]
        for a,b in zip(R,R[1:]):
            for i in range(n):
                c=jit((.022,.032,.020),.3)
                if y>300: poly('tree',(a[i],a[(i+1)%n],b[(i+1)%n],b[i]),c)   # close by they would look like balloons
LAMPS=[]
def lamp(x,y,z=GZ+6.5,g=1):
    LAMPS.append((x,y,z,g)); s=.22+y/1900; P=xf((x,y,z),0)
    poly_=[P(s*math.cos(a),0,s*math.sin(a)) for a in np.linspace(0,6.2832,8,False)]; n=len(WV); WV.extend(poly_)
    for q in ((0,1,2,3),(0,3,4,7),(4,5,6,7)): WF.append(tuple(n+i for i in q)); WU.append(15); WC.append((9*g,5.2*g,2.2*g))
# ---- St Mary's: two uneven towers, the taller on the left with its needle and a ring of turrets
MX,MY,MA=17,425,math.radians(14); P=xf((MX,MY,GZ),MA); br,st,cu=(.25,.135,.092),(.36,.29,.20),(.12,.20,.17)
def lancets(P,x,y,z,w,h,n,step,lit=.0):
    for i in range(n): window(P,x+(i-(n-1)/2)*step,z,w,h,rng.random()<lit,y,hide=True)
def tower(cx,half,top,stages):
    Pt=lambda x,y,z:P(x+cx,y,z); sq('brick',Pt,[(0,half),(top,half)],br)
    for sx in (-1,1): # pale corner stones
        for z in np.arange(1,top-1,.95): block('brick',Pt,sx*half-.2,sx*half+.2,-half-.06,-half+.3,z,z+.42,(.27,.165,.11))
    for z in stages: sq('brick',Pt,[(z-.45,half+.35),(z+.25,half+.35)],st)
    for a,b in zip(stages,stages[1:]): lancets(Pt,0,-half-.1,a+1.4,1.5,(b-a)-2.8,2,half*.95); [window(Pt,v,a+1.4,1.5,(b-a)-2.8,False,s,True,hide=True) for v in (-half*.47,half*.47) for s in (-half-.1,half+.1)]
    return Pt
N_=tower(-10.5,5.1,50,(12,20,28.5,37,45,50))
loft('brick',N_,[(50,5.5),(61,5.5)],8,br,math.pi/8); loft('brick',N_,[(60.6,6.1),(61.6,6.1)],8,st,math.pi/8)
for i in range(8):
    a=i*math.pi/4; Pf=lambda x,y,z,a=a:N_(x*math.cos(a)+(5.12+y)*math.sin(a),x*math.sin(a)-(5.12+y)*math.cos(a),z); q=[Pf(x,.06,z) for x,z in ((-.9,52),(.9,52),(.9,57.5),(0,59.3),(-.9,57.5))]; poly('metal',q,(.02,.02,.025))
loft('metal',N_,[(61.6,4.6),(66,2.5),(72,1.5),(82.5,.10)],8,cu,math.pi/8)
loft('gold',N_,[(69.5,1.6),(70.2,2.4),(71.3,2.5),(71.4,1.5)],12,(.85,.50,.14)); loft('gold',N_,[(82.2,.1),(82.6,.55),(83.1,.5),(83.4,.05)],8,(.85,.5,.14))
for i in range(8): a=math.pi/8+i*math.pi/4; Pi=lambda x,y,z,a=a:N_(x+5.0*math.cos(a),y+5.0*math.sin(a),z); loft('metal',Pi,[(61.6,.85),(64.8,.85)],6,cu); loft('metal',Pi,[(64.8,1.05),(70.2,.05)],6,cu)
S_=tower(10.5,5.1,53,(12,20,28.5,37,45,53))
loft('metal',S_,[(53,5.6),(54.2,5.7),(56.5,5.0),(58.6,3.3),(59.3,2.3)],12,cu); loft('metal',S_,[(59.3,1.9),(63,1.9)],8,cu); loft('metal',S_,[(63,2.3),(64.4,2.1),(65.8,1.0),(66.6,.35),(70,.08)],8,cu)
for sx in(-1,1):
    for sy in (-1,1): Pi=lambda x,y,z,sx=sx,sy=sy:S_(x+sx*4.3,y+sy*4.3,z); loft('metal',Pi,[(53,.95),(56,.95)],6,cu); loft('metal',Pi,[(56,1.25),(57,1.1),(58,.5),(60,.05)],8,cu)
block('brick',P,-5.5,5.5,-3.5,66,0,27,br); gab=lambda u,v,z:P(v-6,u,z); roof(gab,-3.5,66,0,12,27,17,(.15,.065,.04),0,.4,br); block('brick',P,-5.6,5.6,-3.9,-3.4,26.4,27.2,st)
poly('metal',[P(x,-3.7,z) for x,z in ((-2.6,10),(2.6,10),(2.6,21),(1.4,24.2),(0,25.4),(-1.4,24.2),(-2.6,21))],(.03,.028,.03)); block('brick',P,-16,16,5,48,0,15,br); roof(P,-16,16,3,30,15,6,(.15,.065,.04),3)
loft('metal',lambda x,y,z:P(x,y+34,z),[(42,1.1),(47,1.0),(56,.05)],6,cu)
# ---- Wawel: the hill with its walls, the cathedral and the castle
VX,VY=222,720; R=xf((VX,VY,GZ),math.radians(-7)); HZ=25; ls,rd=(.44,.37,.27),(.17,.07,.04)
hill=[[(-150,-30),(-128,-52),(-60,-66),(20,-62),(90,-58),(138,-34),(152,20)],[(-132,-14),(-112,-36),(-54,-48),(20,-46),(84,-42),(122,-22),(134,20)]]
for a,b in zip(zip(hill[0],hill[0][1:]),zip(hill[1],hill[1][1:])): poly('tree',(R(*a[0],0),R(*a[1],0),R(*b[1],15),R(*b[0],15)),(.030,.036,.020)); poly('brick',(R(*b[0],13),R(*b[1],13),R(*b[1],HZ+1.5),R(*b[0],HZ+1.5)),(.34,.18,.11))
poly('tree',[R(x,y,HZ-.5) for x,y in hill[1]]+[R(134,120,HZ-.5),R(-132,120,HZ-.5)],(.03,.03,.02))
for i in range(34): u=rng.uniform(-150,150); x,y,_=R(u,-62+abs(u)**2*.0016+rng.uniform(-10,2),0); tree(x,y,rng.uniform(3.5,6.5),rng.uniform(0,6))
def wing(x0,x1,y0,y1,h,rh,hip=4,fl=3,p=.22,tone=ls,rt=rd):
    block('brick',R,x0,x1,y0,y1,HZ-4,HZ+h,tone); roof(R,x0,x1,y0,y1,HZ+h,rh,rt,hip,.8,tone); n=int((x1-x0)/4.6)
    for j in range(fl):
        for i in range(n): window(R,x0+(i+.5)*(x1-x0)/n,HZ+(j+.3)*h/fl,1.5,2.5 if j<2 else 1.7,rng.random()<p,y0-.1)
def round_tower(x,y,r,h,rh,n=4,tone=(.36,.17,.095)):
    Pi=lambda u,v,z:R(u+x,v+y,z); rot=math.pi/4 if n==4 else 0; loft('brick',Pi,[(6,r),(HZ+h,r)],n,tone,rot); loft('roof',Pi,[(HZ+h,r*1.12),(HZ+h+rh,r*.18)],n,rd,rot)
    for j in range(3): window(Pi,0,HZ+h*(.1+.28*j),1.1,1.9,rng.random()<.4,-r*(.71 if n==4 else 1)-.1)
# castle round its court, to the right of the cathedral
wing(18,92,-6,8,19,8,5,3,.30); wing(74,90,8,64,20,8,4,3); wing(18,90,50,64,19,8,5,3); wing(96,124,-20,-8,10,6,4,2,.3,(.40,.31,.21)); wing(-118,-86,-26,-14,9,6,4,2,.3,(.38,.30,.20)); wing(-80,-62,-34,-24,8,5,3,2,.25,(.38,.28,.2))
round_tower(95,-2,8.5,25,12); round_tower(126,-26,8,17,11); round_tower(52,-44,7,9,9,12); round_tower(-58,-46,6.5,8,9,12); round_tower(22,-9,6,26,9)
# cathedral: a long steep nave, three unlike towers, the gold dome of the chapel
CS=1.22   # the cathedral stands a little taller than life, as it does in memory
block('brick',R,-62,2,2,18,HZ-3,HZ+17,ls); roof(R,-62,2,2,18,HZ+17,13,(.10,.085,.075),1,.5,ls); block('brick',R,-58,-4,-6,2,HZ-3,HZ+9,ls); roof(R,-58,-4,-7,3,HZ+9,4,(.10,.085,.075),2)
for i in range(7): window(R,-54+i*7.6,HZ+10.5,1.8,5,rng.random()<.5,1.9,g=.55,hide=True); window(R,-54+i*7.6,HZ+2.5,1.6,4,rng.random()<.4,-6.1,g=.5,hide=True)
def ct(x,y): return lambda u,v,z:R(u*1.12+x,v*1.12+y,HZ+z*CS)
C1=ct(-22,-3); sq('brick',C1,[(-4,5.2),(34,5.2)],ls); [sq('brick',C1,[(z-.4,5.6),(z+.3,5.6)],st) for z in (14,24,34)]; loft('brick',C1,[(34,5.0),(40,5.0)],8,ls,math.pi/8); loft('metal',C1,[(40,5.7),(42.5,5.5),(45,4.2),(47,2.4),(48,2.0),(51.5,2.0)],8,cu,math.pi/8); loft('metal',C1,[(51.5,2.6),(53,2.3),(54.6,1.1),(55.6,.5),(62,.08)],8,cu,math.pi/8)
for sx in (-1,1): Pi=lambda u,v,z,sx=sx:C1(u+sx*4.4,v-4.4,z); loft('metal',Pi,[(34,.9),(37,.9),(37.1,1.15),(38.5,.8),(42,.05)],6,cu)
poly('gold',[C1(1.9*math.cos(a),-5.35,29+1.9*math.sin(a)) for a in np.linspace(0,6.283,24,False)],(.9,.62,.25))
C2=ct(-50,-2); sq('brick',C2,[(-4,6.3),(29,6.3)],br); [sq('brick',C2,[(z-.4,6.7),(z+.3,6.7)],st) for z in (12,21,29)]; sq('metal',C2,[(29,6.9),(31.5,6.2),(34.5,3.6),(36,2.3)],cu); loft('metal',C2,[(36,2.0),(39,2.0),(39.1,2.5),(41,1.3),(47,.08)],8,cu,math.pi/8)
C3=ct(-71,-6); sq('brick',C3,[(-10,4.9),(22,4.9)],(.38,.22,.13)); sq('metal',C3,[(22,5.5),(24.5,4.6),(28,2.0),(29.5,1.5),(32,1.5),(32.1,2.0),(33.5,1.0),(38.5,.06)],cu)
for Cx,hw,zs in ((C1,5.2,(4,16,26)),(C2,6.3,(3,14,23)),(C3,4.9,(3,12,16.5))):
    for z in zs: lancets(Cx,0,-hw-.1,z,1.3,4.6,2,3.2)
D1=ct(-6,-15); sq('brick',D1,[(-4,5),(9,5)],st); loft('brick',D1,[(9,4.4),(12.5,4.4)],16,st); loft('gold',D1,[(12.5,4.8)]+[(12.5+4.8*math.sin(a),4.8*math.cos(a)) for a in np.linspace(.2,1.35,6)],20,(.88,.55,.17)); loft('gold',D1,[(17,1),(19.5,1),(21,.6),(23.5,.05)],8,(.88,.55,.17))
D2=ct(-35,-14); sq('brick',D2,[(-4,4.6),(8,4.6)],ls); loft('metal',D2,[(8,4.8)]+[(9+4.6*math.sin(a),4.6*math.cos(a)) for a in np.linspace(.2,1.35,6)],20,cu); loft('metal',D2,[(13.4,.9),(15.5,.9),(19,.05)],8,cu)
# ---- other churches, smaller
def spire(x,y,w,h,s,kind,tone=ls,twin=0):
    for q in ((0,) if not twin else (-twin,twin)):
        Pi=xf((x+q,y,GZ),rng.uniform(-.3,.3)); sq('brick',Pi,[(0,w),(h,w)],tone); sq('brick',Pi,[(h-.8,w*1.1),(h,w*1.1)],st); [window(Pi,0,h-9,1.3,4,False,-w-.1,hide=True) for _ in (0,)]
        if kind=='needle': loft('metal',Pi,[(h,w*1.2),(h+s*.25,w*.55),(h+s,.06)],8,cu,math.pi/8)
        else: loft('metal',Pi,[(h,w*1.3),(h+s*.16,w*1.2),(h+s*.34,w*.55),(h+s*.38,w*.42),(h+s*.55,w*.42),(h+s*.56,w*.6),(h+s*.7,w*.2),(h+s,.05)],8,cu,math.pi/8)
    Pi=xf((x,y+4,GZ),math.radians(80)); block('brick',Pi,0,38,-8,8,0,17,tone); roof(Pi,0,38,-8,8,17,10,rd,1,.5,tone)
spire(96,505,3.2,30,17,'helm',(.50,.46,.38),7.5); spire(-96,520,3.6,34,24,'needle',br); spire(-205,640,4,32,20,'helm'); spire(-330,760,4,38,30,'needle',br); spire(560,980,4,42,30,'needle',br); spire(-560,1050,4.2,40,24,'helm'); spire(430,700,3.6,30,17,'helm'); spire(-20,900,4.5,40,26,'needle',br,8); spire(860,1250,4.5,46,36,'needle',br,8)
Pi=xf((128,560,GZ),0); loft('brick',Pi,[(0,9),(30,9)],12,ls); loft('metal',Pi,[(30,9.6)]+[(31+9.5*math.sin(a),9.5*math.cos(a)) for a in np.linspace(.15,1.35,7)],16,cu); loft('metal',Pi,[(40,2),(44,2),(45,1.2),(50,.06)],8,cu)
# ---- streets of houses. A street runs across, broken into short rows that each turn a little
def free(x,y,m=0):
    if abs(x-MX)<24+m and MY-34<y<MY+74: return False
    u,v=x-VX,y-VY
    return not (abs(u)<165+m and -84<v<125)
y=98
while y<1500:
    g=14 if y<700 else 20; half=y*1.42+40; x=-half+rng.uniform(0,12); a=rng.normal(0,.10); row=0; lift=rng.normal(0,1.5)
    while x<half:
        w=rng.uniform(9,19) if y<900 else rng.uniform(14,30)
        if row<=0: a=rng.normal(0,.16); row=rng.integers(3,9); x+=rng.choice([0,0,7,10]); lift=rng.normal(0,1.8); dy=rng.normal(0,5)
        row-=1; yy=y+dy+(x%60)*math.sin(a)*.4
        if free(x+w/2,yy,w/2): house(x+w/2,yy,a,w,rng.uniform(10,14),max(9,rng.normal(15.5,2.4)+lift),rng.uniform(4,7.5),y>1000)
        elif rng.random()<.5 and not(abs(x-MX)<60 and yy<MY+80): tree(x,yy,rng.uniform(3,5))
        if rng.random()<.75 and y<1300: lamp(x+rng.uniform(0,w),yy-rng.uniform(5,9),GZ+rng.uniform(6,10),g=rng.uniform(.5,1))
        x+=w+rng.choice([0,0,0,.6,3])
    for i in range(int(3+y/90)): tree(rng.uniform(-half,half),y-rng.uniform(7,11),rng.uniform(2.5,4.6)) if rng.random()<.8 else 0
    y+=g+(14 if y<300 else 24)+rng.uniform(0,10)+(18 if rng.random()<.25 else 0)
for i in range(900): # blocks of flats and far houses
    y=rng.uniform(1100,3600); x=rng.uniform(-1.4,1.4)*y; w,h=rng.uniform(25,90),rng.choice([12,16,33,36]) if y>2000 else 15
    if not free(x,y,60): continue
    P=xf((x,y,GZ),rng.normal(0,.3)); block('wall',P,-w/2,w/2,0,12,0,h,(.2,.2,.2))
    for j in range(int(w*h/70)): window(P,rng.uniform(-w/2+1,w/2-1),rng.integers(1,max(2,h//3))*3-1,2,1.7,True,g=rng.uniform(.4,1.6))
# far hills, with the mound of Kosciuszko on one of them
for d,zb,am,seed in ((4200,26,26,1),(6000,84,40,2)):
    r_=np.random.default_rng(seed); ph=r_.uniform(0,6,5); xs=np.linspace(-1.5*d,1.5*d,500); z=[GZ+zb+am*sum(math.sin(x/d*f+p)/f**.7 for f,p in zip((2.2,4.1,7.3,15,31),ph))*.5+r_.normal(0,d/3500)+(62*math.exp(-abs((x/d+.335)/.0095)**2.2) if seed==1 else 0) for x in xs]
    for i in range(499): poly('tree',((xs[i],d,GZ-20),(xs[i+1],d,GZ-20),(xs[i+1],d,z[i+1]),(xs[i],d,z[i])),(.03,.036,.035))
# ---- meshes
for k,(v,f,c) in Q.items():
    me=bpy.data.meshes.new(k); me.from_pydata(v,[],f); at=me.attributes.new('tone','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.array([(*q,1) for q in c],np.float32).ravel()); me.materials.append(M[k]); sc.collection.objects.link(bpy.data.objects.new(k,me))
TW,TH=40,64; atl=np.zeros((TH,TW*16,4),np.float32); yy,xx=np.mgrid[0:TH,0:TW]; u,v=xx/TW,yy/TH    # v=0 at the sill
for i in range(16):
    a=(.55+.6*np.exp(-((u-rng.uniform(.2,.8))/.5)**2-((v-rng.uniform(.4,1))/.5)**2)); q=rng.random()
    if q<.35: c_=rng.uniform(.16,.34); a*=np.where((u<c_)|(u>1-c_),.45+.12*np.sin(u*60),1)
    elif q<.55: a*=np.where(v>rng.uniform(.35,.75),.45,1)
    elif q<.7: a*=.55
    if i==15: a=np.ones_like(u)
    bar=(abs(u-.5)<.045)|(abs(v-.66)<.03)|(u<.07)|(u>.93)|(v<.04)|(v>.96); a=np.where(bar,.10,a); atl[:,i*TW:(i+1)*TW]=np.stack([a,a,a,np.ones_like(a)],-1)
im=bpy.data.images.new('atlas',TW*16,TH,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(atl.ravel()); im.update()
me=bpy.data.meshes.new('win'); me.from_pydata(WV,[],WF); uv=me.uv_layers.new(); uv.data.foreach_set('uv',np.array([((i+a)/16,b) for i in WU for a,b in ((0.01,0),(.99,0),(.99,1),(.01,1))],np.float32).ravel()); at=me.attributes.new('tone','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.array([(*q,1) for q in WC],np.float32).ravel())
m=bpy.data.materials.new('win'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='tone'; x=t.nodes.new('ShaderNodeVectorMath'); x.operation='MULTIPLY'; t.links.new(ti.outputs[0],x.inputs[0]); t.links.new(a.outputs[0],x.inputs[1]); t.links.new(x.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; me.materials.append(m); w_=bpy.data.objects.new('win',me); sc.collection.objects.link(w_); w_.visible_diffuse=False
# streets shine: the ground gives the warm light from below, in patches
me=bpy.data.meshes.new('g'); me.from_pydata([(-3000,60,GZ),(3000,60,GZ),(5000,3600,GZ),(-5000,3600,GZ)],[],[(0,1,2,3)]); m=bpy.data.materials.new('g'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.05,.045,.04,1); n=t.nodes.new('ShaderNodeTexNoise'); g=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'],n.inputs[0]); n.inputs['Scale'].default_value=.022; n.inputs['Detail'].default_value=2
r=t.nodes.new('ShaderNodeMapRange'); t.links.new(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.38; r.inputs[2].default_value=.72; r.inputs[3].default_value=.15; r.inputs[4].default_value=1.7; lp=t.nodes.new('ShaderNodeLightPath'); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; t.links.new(lp.outputs['Is Camera Ray'],mu.inputs[0]); mu.inputs[1].default_value=-.75; mu.inputs[2].default_value=1; m2=t.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; t.links.new(mu.outputs[0],m2.inputs[0]); t.links.new(r.outputs[0],m2.inputs[1]); t.links.new(m2.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,.47,.17,1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g',me))
def flood(p,to,size,e,c=(1,.74,.46)):
    l=bpy.data.lights.new('f','AREA'); l.size=size; l.energy=e; l.color=c; o=bpy.data.objects.new('f',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
flood((MX-20,MY-28,GZ+17),(MX-10,MY,GZ+48),5,34000); flood((MX+24,MY-26,GZ+17),(MX+10,MY,GZ+44),5,27000)   # inside the square, so no house is in the beam
for x,y,z,tx,ty,tz,e in ((-66,-36,4,-58,0,40,52000),(-22,-37,4,-22,-3,50,42000),(-4,-38,2,-5,-14,16,7000),(56,-70,20,50,0,22,90000),(112,-90,8,112,-20,14,20000),(-110,-130,-4,-90,-30,16,13000),(-40,-135,-4,-30,-50,16,13000),(20,-135,-4,10,-50,16,13000),(85,-130,-4,80,-50,16,11000)): flood(R(x,y,HZ+z-22*(y<-50)),R(tx,ty,HZ+tz),8,e)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.066,.098,.165,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
# ---- haze: the further and the lower, the more; a little warm from the street lamps near the ground
for m in bpy.data.materials:
    t=m.node_tree; o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); src=o.inputs[0].links[0].from_socket; N=t.nodes.new; L=t.links.new
    cd=N('ShaderNodeCameraData'); ge=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(ge.outputs['Position'],sp.inputs[0]); lp=N('ShaderNodeLightPath')
    def ma(op,a,b=0,c=0):
        n=N('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,b,c)): L(q,n.inputs[i]) if hasattr(q,'node') else setattr(n.inputs[i],'default_value',q)
        return n.outputs[0]
    low=ma('EXPONENT',ma('MULTIPLY',ma('SUBTRACT',sp.outputs[2],GZ),-1/22)); d=ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',cd.outputs['View Distance'],90),0),-1/HAZE)
    k=ma('SUBTRACT',1,ma('EXPONENT',ma('MULTIPLY',d,ma('MULTIPLY_ADD',low,1.1,.75)))); k=ma('MULTIPLY',k,lp.outputs['Is Camera Ray'])
    cx=N('ShaderNodeMix'); cx.data_type='RGBA'; L(ma('MULTIPLY',low,ma('EXPONENT',ma('MULTIPLY',d,1.1))),cx.inputs[0]); cx.inputs[6].default_value=(.072,.102,.160,1); cx.inputs[7].default_value=(.135,.112,.110,1); e=N('ShaderNodeEmission'); L(cx.outputs[2],e.inputs[0]); mx=N('ShaderNodeMixShader'); L(k,mx.inputs[0]); L(src,mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
# ---- picture
c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); sc.collection.objects.link(cam); sc.camera=cam; cam.rotation_euler=(math.radians(90),0,0); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36/K; c.shift_x=(L_+R_)/2/K; c.shift_y=(T+B)/2/K; c.clip_start=1; c.clip_end=9000
sc.render.resolution_x,sc.render.resolution_y=W,H; sc.render.film_transparent=True; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=3; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
cy.device='GPU'; cy.use_auto_tile=False; f=sc.render.image_settings
f.file_format='OPEN_EXR'; f.color_mode='RGBA'; f.color_depth='32'; sc.render.filepath=os.path.abspath(f'out/krakow-{NAME}.exr'); bpy.ops.render.render(write_still=True)
def pr(x,y,z): return x/y,z/y
i=bpy.data.images.load(sc.render.filepath); i.alpha_mode='CHANNEL_PACKED'; a=np.empty(W*H*4,np.float32); i.pixels.foreach_get(a); os.remove(sc.render.filepath); np.save(f'out/krakow-{NAME}.npy',a.reshape(H,W,4)[::-1].astype(np.float16))
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def seen(p): v=Vector(p); hit,at,*_=sc.ray_cast(dg,(0,0,0),v.normalized()); return hit and abs(at.length-v.length)<.8
json.dump({'dark':[[round(q,5) for q in (*pr(*d[:3]),d[3]/d[1],d[4]/d[1],d[1])] for d in DARK if d[1]<900 and seen(d[:3])],'lamps':[[round(q,5) for q in (*pr(*l[:3]),l[1],l[3])] for l in LAMPS]},open('out/krakow.json','w')); print('faces',sum(len(q[1]) for q in Q.values()),'windows',len(WF))
