# One continuous evening room, path-traced.
# python room.py <D|M> <width> <samples> <job>...
#   job: hero|phone|mac|exp|door|end (stills), mask-<still>, t1:0-35 or t1:0-35/8 (travel frames)
#   frames that already exist in out/ are skipped, so an interrupted run simply starts again
import bpy, bmesh, math, sys, json, os
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DEV,WID,SPP,JOBS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
FRAMES=dict(zip(('t1','t2','t3','t4','t5'),(36,58,27,31,35) if DEV=='D' else (31,50,24,28,32)))   # per travel
REST=any(j.replace('mask-','')[:2] in ('me','t3','t4','t5','ex','do','en') for j in JOBS)   # the second half of the room
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; rng=np.random.default_rng(5)

def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v if not isinstance(v,tuple) else (*v,1)
    return m,m.node_tree,b
def add(o,m=None,smooth=False):
    sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if smooth: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def rbox(name,size,loc,m,r=.002,seg=4,rz=0,rcorner=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if rcorner:
        e=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>size[2]*.9 and abs(e.verts[0].co.x-e.verts[1].co.x)<1e-6 and abs(e.verts[0].co.y-e.verts[1].co.y)<1e-6]
        bmesh.ops.bevel(bm,geom=e,offset=rcorner,segments=16,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=add(bpy.data.objects.new(name,me),m,True); o.location=loc; o.rotation_euler=(0,0,rz)
    b=o.modifiers.new('b','BEVEL'); b.width=r; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(50)
    o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def grid(name,nx,ny,f,m,uv=True):
    vs=[f(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs)
    u=me.uv_layers.new()
    for l in me.loops:
        v=l.vertex_index; u.data[l.index].uv=((v%(nx+1))/nx,(v//(nx+1))/ny)
    return add(bpy.data.objects.new(name,me),m,True)

# ---- materials
def wood(name,c0,c1,c2,scale,rough,swap=False):
    m,t,b=mat(name); N=t.nodes; L=t.links
    co=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(co.outputs['Object'],mp.inputs[0])
    if swap: # planks: every board gets its own piece of the grain, running along y
        oi=N.new('ShaderNodeObjectInfo'); cx=N.new('ShaderNodeCombineXYZ'); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=60; L.new(oi.outputs['Random'],mm.inputs[0]); L.new(mm.outputs[0],cx.inputs[0]); L.new(mm.outputs[0],cx.inputs[1]); L.new(cx.outputs[0],mp.inputs['Location'])
    mp.inputs['Scale'].default_value=(scale*.09,scale,scale)
    warp=N.new('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value=2.2; warp.inputs['Detail'].default_value=3; L.new(mp.outputs[0],warp.inputs[0])
    mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY_ADD'; L.new(warp.outputs['Color'],mx.inputs[0]); mx.inputs[1].default_value=(.35,.35,.35); L.new(mp.outputs[0],mx.inputs[2])
    broad=N.new('ShaderNodeTexNoise'); broad.inputs['Scale'].default_value=6; broad.inputs['Detail'].default_value=8; broad.inputs['Roughness'].default_value=.68; L.new(mx.outputs[0],broad.inputs[0])
    mp2=N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(scale*1.6,scale*60,scale*60); L.new(co.outputs['Object'],mp2.inputs[0])
    pore=N.new('ShaderNodeTexNoise'); pore.inputs['Scale'].default_value=1; pore.inputs['Detail'].default_value=4; L.new(mp2.outputs[0],pore.inputs[0])
    r=N.new('ShaderNodeValToRGB'); L.new(broad.outputs[0],r.inputs[0]); e=r.color_ramp.elements
    e[0].position=.33; e[0].color=(*c0,1); e[1].position=.68; e[1].color=(*c2,1); k=e.new(.5); k.color=(*c1,1)
    pr=N.new('ShaderNodeValToRGB'); L.new(pore.outputs[0],pr.inputs[0]); pe=pr.color_ramp.elements; pe[0].position=.36; pe[0].color=(.35,.3,.28,1); pe[1].position=.5; pe[1].color=(1,1,1,1)
    mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=.8; L.new(r.outputs[0],mu.inputs[6]); L.new(pr.outputs[0],mu.inputs[7]); L.new(mu.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0004; L.new(pr.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    mr=N.new('ShaderNodeMapRange'); L.new(broad.outputs[0],mr.inputs[0]); mr.inputs[3].default_value=rough-.07; mr.inputs[4].default_value=rough+.1; L.new(mr.outputs[0],b.inputs['Roughness'])
    return m
walnut=wood('desk',(.045,.022,.012),(.10,.05,.026),(.17,.09,.048),7,.36)
oak=wood('oak',(.24,.14,.07),(.36,.22,.115),(.46,.30,.17),16,.5)
oak2=wood('oak2',(.24,.14,.07),(.34,.21,.11),(.42,.27,.15),6.5,.5)
def cloth(name,c,c2,sc_):
    m,t,b=mat(name,Roughness=.9,Sheen_Weight=.25); N=t.nodes;L=t.links
    co=N.new('ShaderNodeTexCoord'); hs=[]
    for d in ('X','Y'):
        w=N.new('ShaderNodeTexWave'); w.bands_direction=d; w.inputs['Scale'].default_value=sc_; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail'].default_value=2; L.new(co.outputs['UV'],w.inputs[0]); hs.append(w)
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(hs[0].outputs[1],a.inputs[0]); L.new(hs[1].outputs[1],a.inputs[1])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_*.4; L.new(co.outputs['UV'],n.inputs[0])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(n.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.7; L.new(a.outputs[0],ad.inputs[2])
    r=N.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(*c,1); r.inputs[7].default_value=(*c2,1); L.new(ad.outputs[0],r.inputs[0]); L.new(r.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.0005; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m,t,b

# ---- desk, window
D=rbox('desk',(2.62,.98,.035),(-.21,.0,-.0175),walnut,.003)
frame,_,_=mat('frame',Base_Color=(.32,.31,.29),Roughness=.42)
rbox('rail',(2.8,.06,.045),(-.3,.50,.022),frame,.005); rbox('rail2',(2.8,.035,.018),(-.3,.49,.052),frame,.004)
POST=.40 if DEV=='D' else .47
for px in (POST,POST-1.30): rbox('post',(.046,.06,1.5),(px,.50,.75),frame,.005); rbox('post2',(.024,.085,1.5),(px,.50,.75),frame,.004)
rbox('head',(2.68,.08,.06),(-.36,.50,1.52),frame,.005)
exec(open('city.py').read())

_n0=len(sc.objects)
# ---- phone in an oak dock
PX,PY=.262,.27; TILT=math.radians(-9); RZ=math.radians(-5 if DEV=='D' else -1.5)
PW,PH,PT=.0715,.1495,.0082; SW=.0662; SH=SW*2622/1206
root=bpy.data.objects.new('phone',None); sc.collection.objects.link(root)
base=Matrix.Translation((PX,PY,.011))@Matrix.Rotation(RZ,4,'Z')@Matrix.Rotation(TILT,4,'X')
def rr(w,h,r,n=14):
    return [(sx_*(w/2-r)+r*math.cos(a),sy_*(h/2-r)+r*math.sin(a)) for sx_,sy_,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [math.radians(a0+90*i/n) for i in range(n+1)]]
def slab(name,w,h,r,y0,y1,m,bev):
    pts=rr(w,h,r); n=len(pts); vs=[(x,y0,z+PH/2) for x,z in pts]+[(x,y1,z+PH/2) for x,z in pts]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=add(bpy.data.objects.new(name,me),m,True); o.matrix_world=base
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=5; b.limit_method='ANGLE'; b.angle_limit=math.radians(60); o.modifiers.new('w','WEIGHTED_NORMAL'); return o
metal,_,_=mat('metal',Base_Color=(.20,.205,.22),Metallic=1.0,Roughness=.28)
glass,_,_=mat('glass',Base_Color=(.002,.002,.003),Roughness=.05,Specular_IOR_Level=.45)
slab('body',PW,PH,.0115,-PT/2,PT/2,metal,.0016)
slab('front',PW-.0022,PH-.0022,.0106,-PT/2-.0004,-PT/2+.0006,glass,.0003)
SC=[base@Vector((x,-PT/2-.0004,PH/2+z)) for x,z in ((-SW/2,SH/2),(SW/2,SH/2),(SW/2,-SH/2),(-SW/2,-SH/2))]
def dock(dy,h,d):
    c=Matrix.Translation((PX,PY,0))@Matrix.Rotation(RZ,4,'Z')@Vector((0,dy,h/2)); rbox('dock',(.092,d,h),c,oak,.0022,rz=RZ)
dock(-.0225,.0135,.030); dock(.036,.030,.052); dock(0,.009,.05)

# ---- mug
mg,t,b=mat('mug',Base_Color=(.42,.44,.44),Roughness=.32,Coat_Weight=.4)
N=t.nodes; n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; co=N.new('ShaderNodeTexCoord'); t.links.new(co.outputs['Object'],n.inputs[0]); r=N.new('ShaderNodeValToRGB'); t.links.new(n.outputs[0],r.inputs[0])
r.color_ramp.elements[0].position=.31; r.color_ramp.elements[0].color=(.07,.06,.05,1); r.color_ramp.elements[1].position=.36; r.color_ramp.elements[1].color=(.50,.50,.47,1); t.links.new(r.outputs[0],b.inputs['Base Color'])
tea,_,_=mat('tea',Base_Color=(.06,.018,.005),Roughness=.04)
MX,MY=(.435,.27) if DEV=='D' else (.10,.36)
prof=[(0,.002),(.030,.002),(.034,.0),(.037,.003),(.040,.012),(.0415,.03),(.0415,.075),(.0412,.088),(.0402,.0898),(.0388,.0885),(.0383,.075),(.038,.02),(.034,.008),(0,.007)]
nseg=96; vs=[(r_*math.cos(6.28318*i/nseg),r_*math.sin(6.28318*i/nseg),z) for r_,z in prof for i in range(nseg)]
fs=[(j*nseg+i,j*nseg+(i+1)%nseg,(j+1)*nseg+(i+1)%nseg,(j+1)*nseg+i) for j in range(len(prof)-1) for i in range(nseg)]
me=bpy.data.meshes.new('mug'); me.from_pydata(vs,[],fs); m_=add(bpy.data.objects.new('mug',me),mg,True); m_.location=(MX,MY,0); s=m_.modifiers.new('s','SUBSURF'); s.render_levels=2
cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0052; cu.bevel_resolution=8; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for p,(x,z,hx,hz) in zip(sp.bezier_points,((.040,.072,.018,.006),(.069,.046,0,-.018),(.040,.021,-.018,-.004))):
    p.co=(x,0,z); p.handle_right=(x+hx,0,z+hz); p.handle_left=(x-hx,0,z-hz)
h=bpy.data.objects.new('h',cu); sc.collection.objects.link(h); cu.materials.append(mg); h.location=(MX,MY,0); h.scale=(1,1.35,1); h.rotation_euler=(0,0,math.radians(-35 if DEV=='D' else 200))
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,radius=.0384,segments=64); me=bpy.data.meshes.new('tea'); bm.to_mesh(me); bm.free(); add(bpy.data.objects.new('tea',me),tea).location=(MX,MY,.074)

# ---- open notebook and pencil
NB=(.08,.205,9) if DEV=='D' else (-.03,.14,8)
nr=bpy.data.objects.new('nb',None); sc.collection.objects.link(nr); nr.location=(NB[0],NB[1],0); nr.rotation_euler=(0,0,math.radians(NB[2]))
pg,t,b=mat('page',Roughness=.8); ti=t.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(os.path.abspath('page.png')); t.links.new(ti.outputs[0],b.inputs['Base Color'])
edge,t,b=mat('edge',Roughness=.85); w=t.nodes.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=260; co=t.nodes.new('ShaderNodeTexCoord'); t.links.new(co.outputs['Object'],w.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.45,.42,.36,1); r.color_ramp.elements[1].color=(.8,.77,.69,1); t.links.new(w.outputs[1],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
cover,_,_=cloth('cover',(.03,.045,.06),(.07,.095,.12),70)
NW,ND=.27,.188
def hz(u): d=abs(u-.5)*2; return .0035+.0085*(1-math.exp(-d*9))*(1-.35*d*d)-.0012*math.exp(-d*30)
def par(o): o.parent=nr; return o
par(grid('page',80,1,lambda u,v:((u-.5)*NW,(v-.5)*ND,hz(u)),pg))
par(grid('front',80,1,lambda u,v:((u-.5)*NW,-ND/2,.002+v*(hz(u)-.002)),edge)); 
par(grid('sideR',1,1,lambda u,v:(NW/2,(u-.5)*ND,.002+v*(hz(1)-.002)),edge)); par(grid('sideL',1,1,lambda u,v:(-NW/2,(.5-u)*ND,.002+v*(hz(0)-.002)),edge))
par(rbox('cover',(NW+.008,ND+.008,.0022),(0,0,.0012),cover,.0008))
yel,_,_=mat('pencil',Base_Color=(.035,.07,.075),Roughness=.35,Coat_Weight=.5); wd,_,_=mat('pw',Base_Color=(.55,.36,.2),Roughness=.7); gr,_,_=mat('gr',Base_Color=(.03,.03,.032),Roughness=.4,Metallic=.4)
pr_=bpy.data.objects.new('pen',None); sc.collection.objects.link(pr_); pr_.parent=nr; pr_.location=(.012,-.035,.0165); pr_.rotation_euler=(0,math.radians(1.0),math.radians(28))
def cone(r1,r2,L_,x,m,seg):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=L_); me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o=add(bpy.data.objects.new('c',me),m); o.rotation_euler=(0,math.radians(90),0); o.location=(x,0,0); o.parent=pr_
cone(.0037,.0037,.135,0,yel,6); cone(.0008,.0036,.018,-.0765,wd,24); cone(.0001,.0009,.005,-.088,gr,16); cone(.0036,.0036,.004,.0695,gr,24)

BEFORE=list(sc.objects)[_n0:]   # phone, mug, open notebook: put away for the last stop
# ---- linen curtain on the right, lit by the lamp
lin,t,b=cloth('linen',(.50,.46,.39),(.53,.49,.42),9)
tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.5,.46,.4,1); ms=t.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value=.3
ou=t.nodes['Material Output']; t.links.new(b.outputs[0],ms.inputs[1]); t.links.new(tl.outputs[0],ms.inputs[2]); t.links.new(ms.outputs[0],ou.inputs[0])
f=lambda u,v:(.56+.5*u+.012*math.sin(v*5+u*9), .425+.030*math.sin(u*34+.7*math.sin(v*2.2+u*5))*(.75+.25*v)+.010*math.sin(u*77+v*3), -.72+2.38*v)
grid('curtain',500,80,f,lin)
exec(open('furniture.py').read())

# ---- light
def area(name,loc,to,size,e,c,sh='DISK',sy_=None,spread=None):
    l=bpy.data.lights.new(name,'AREA'); l.shape=sh; l.size=size; l.energy=e; l.color=c
    if sy_: l.size_y=sy_
    if spread: l.spread=math.radians(spread)
    o=add(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
k=1
lamp=area('lamp',(.78,-.12,.62),(.30,.24,0),.13,3.4*k,(1,.60,.30),spread=100)

win=area('window',(0,.47,.55),(0,-.6,.15),2.4,3.2,(.36,.56,1),'RECTANGLE',1.0)
# that light ends halfway up the curtain and drew a torn edge on it: the curtain has the same sky behind its whole height instead
sky=area('sky',(.81,.60,.47),(.81,-.6,.47),.9,3.2*.9*2.8/2.4,(.36,.56,1),'RECTANGLE',2.8)
for l_,state in ((win,'EXCLUDE'),(sky,'INCLUDE')):
    g_=bpy.data.collections.new(l_.name); g_.objects.link(sc.objects['curtain']); l_.light_linking.receiver_collection=g_
    g_.collection_objects[0].light_linking.link_state=state
area('fill',(-.9,-1.6,1.4),(0,.2,0),1.6,1.1,(1,.74,.5)).visible_glossy=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.012,.018,1)

if REST: exec(open('rest.py').read())
exec(open('shots.py').read())
