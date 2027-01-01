# ---- the rest of the room (desk top is z=0, floor z=FL)
FL=-.74; RW=2.30
paint,t,b=mat('paint',Base_Color=(.17,.20,.205),Roughness=.82)
n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=55; n.inputs['Detail'].default_value=6; co=t.nodes.new('ShaderNodeTexCoord'); t.links.new(co.outputs['Object'],n.inputs[0]); bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.002; t.links.new(n.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
white,_,_=mat('white',Base_Color=(.42,.41,.38),Roughness=.6)
steel,_,_=mat('steel',Base_Color=(.035,.036,.038),Roughness=.38,Metallic=.6)
alu,_,_=mat('alu',Base_Color=(.62,.63,.65),Roughness=.3,Metallic=1.0)
floorw=wood('floor',(.07,.040,.022),(.125,.072,.040),(.17,.105,.06),9,.42,True)
def ybox(name,x0,x1,y0,y1,z0,z1,m,r=.003): return rbox(name,(y1-y0,x1-x0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),m,r,3,rz=math.radians(90))  # grain along y
def box(name,x0,x1,y0,y1,z0,z1,m,r=.002,seg=3): return rbox(name,(x1-x0,y1-y0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),m,r,seg)
# shell
box('wallR',RW,RW+.1,-3.4,.7,FL,1.92,paint); box('wallW',.98,RW+.1,.46,.62,FL,1.92,paint); box('under',-1.7,.98,.47,.62,FL,-.001,paint); box('over',-1.7,.98,.46,.62,1.55,1.92,paint); box('wallL',-3.0,-1.7,.46,.62,FL,1.92,paint)
box('ceil',-3,RW+.1,-3.4,.7,1.92,2.0,white); box('bbR',RW-.014,RW,-3.4,.46,FL,FL+.09,white); box('bbW',.98,RW,.446,.46,FL,FL+.09,white)
for i in range(38):
    x=-2.9+i*.14; y=-3.4-(i*.618%1)*1.5
    while y<.6:
        o=rbox('plank',(1.9,.1385,.02),(x,y+.95,FL-.01),floorw,.0015,2,rz=math.radians(90)); y+=1.902
# desk legs, curtain rod
for x in (-1.45,1.04):
    for y in (-.42,.38): box('leg',x-.022,x+.022,y-.022,y+.022,FL,-.035,walnut,.003)
box('apron',-1.45,1.04,-.43,-.41,-.095,-.035,walnut)
def cyl(name,r1,r2,h,loc,m,seg=48,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=add(bpy.data.objects.new(name,me),m,True); o.location=loc
    if rot: o.rotation_euler=rot
    b=o.modifiers.new('b','BEVEL'); b.width=min(.002,h*.2,max(r1,r2)*.3); b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); o.modifiers.new('w','WEIGHTED_NORMAL'); return o
cyl('rod',.009,.009,2.9,(-.36,.40,1.655),steel,24,(0,math.radians(90),0))
# floor lamp: the warm light in the room
LX,LY,LZ=1.36,-.02,.66
cyl('lbase',.14,.14,.018,(LX,LY,FL+.009),steel,96); cyl('lpole',.0075,.0075,1.42,(LX,LY,FL+.72),steel,24)
sh,t,b=cloth('shade',(.62,.54,.42),(.66,.58,.46),30); tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.40,.24,.12,1); ms=t.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value=.4; ou=t.nodes['Material Output']; t.links.new(b.outputs[0],ms.inputs[1]); t.links.new(tl.outputs[0],ms.inputs[2]); t.links.new(ms.outputs[0],ou.inputs[0])
o=grid('shade',96,8,lambda u,v:(LX+(.185-.045*v)*math.cos(6.28318*u),LY+(.185-.045*v)*math.sin(6.28318*u),LZ-.12+.25*v),sh)
l=bpy.data.lights.new('bulb','POINT'); l.energy=26; l.color=(1,.62,.32); l.shadow_soft_size=.035; bulb=o=add(bpy.data.objects.new('bulb',l)); o.location=(LX,LY,LZ-.01); o.visible_camera=False
# second table along the right wall
TY0,TY1=-2.25,-.42; TX0=1.66
ybox('table',TX0,RW-.005,TY0,TY1,-.038,0,oak2,.003)
for y in (TY0+.05,TY1-.05):
    for x in (TX0+.05,RW-.06): box('tleg',x-.02,x+.02,y-.02,y+.02,FL,-.038,oak,.003)
box('drawers',TX0+.06,RW-.02,-.92,-.50,-.62,-.05,walnut,.003)
for i in range(3): box('drw',TX0+.046,TX0+.062,-.915,-.505,-.612+i*.188,-.612+i*.188+.182,walnut,.0025); box('pull',TX0+.030,TX0+.047,-.77,-.65,-.612+i*.188+.125,-.612+i*.188+.135,steel,.002)
# display
DX,DY,DZ=2.02,-1.18,.345; DW,DH=.56,.35; DR=math.radians(-90+(4 if DEV=='D' else 0))
dm=Matrix.Translation((DX,DY,DZ))@Matrix.Rotation(DR,4,'Z')   # local: x right, -y towards the viewer, z up
def put(o,m): o.matrix_world=m@Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4(); return o
bez,_,_=mat('bez',Base_Color=(.003,.003,.004),Roughness=.08)
def rslab(name,w,h,r_,y0,y1,m,bev):
    global base,PH; sb,sp_=base,PH; base=dm@Matrix.Translation((0,0,-h/2)); PH=h; o=slab(name,w,h,r_,y0,y1,m,bev); base,PH=sb,sp_; return o
rslab('dback',DW+.026,DH+.026,.013,-.006,.014,alu,.002); rslab('dfront',DW+.022,DH+.022,.011,-.0072,-.0055,bez,.0004)
SD=[dm@Vector((x*DW/2,-.0075,z*DH/2)) for x,z in ((-1,1),(1,1),(1,-1),(-1,-1))]
put(rbox('neck',(.17,.008,.272),(0,.03,-.206),alu,.002),dm); put(rbox('foot',(.19,.17,.006),(0,.0,-DZ+.003),alu,.002),dm)
# keyboard with blank keys, trackpad
km=Matrix.Translation((TX0+.13,DY+.0,0))@Matrix.Rotation(math.radians(-90),4,'Z'); keyc,_,_=mat('key',Base_Color=(.55,.55,.54),Roughness=.5)
put(rbox('kb',(.279,.114,.008),(0,0,.005),alu,.003,rcorner=.008),km)
for j,wds in enumerate(((1.3,1.3,1.3,4.6,1.3,1.3,1,1,1),(1.8,)+(1,)*10+(2.3,),(1.5,)+(1,)*11+(1.5,),(1.2,)+(1,)*12+(.8,),(1,)*14)):
    x=-.1345; u=.269/sum(wds)
    for w_ in wds: put(rbox('k',(w_*u-.0025,.0168,.0022),(x+w_*u/2,-.043+j*.0197,.0098),keyc,.0007,2),km); x+=w_*u
put(rbox('pad',(.15,.105,.007),(.24,0,.0045),alu,.003,rcorner=.008),km)
# shelf with books (blank spines)
ybox('shelf',RW-.20,RW-.002,-2.1,-.55,.685,.712,oak2,.002)
bc=[(.05,.07,.075),(.16,.055,.035),(.22,.20,.16),(.03,.05,.09),(.10,.12,.09),(.28,.17,.07),(.045,.04,.04),(.17,.17,.17)]
bm_=[cloth(f'bk{i}',tuple(v*2.2 for v in c),tuple(v*2.7 for v in c),40)[0] for i,c in enumerate(bc)]
def books(y,n,seed,z0=.712,xb=RW-.03):
    g=np.random.default_rng(seed)
    for i in range(n):
        w_=g.uniform(.014,.036); h_=g.uniform(.17,.235); d_=g.uniform(.125,.155); m=bm_[g.integers(len(bm_))]
        box('book',xb-d_,xb,y,y+w_,z0,z0+h_,m,.0025); box('bpg',xb-d_+.004,xb-.003,y+.0025,y+w_-.0025,z0+h_-.0008,z0+h_+.0002,edge,.0001,1); y+=w_+.0008
    return y
books(-1.98,11,3); books(-.98,9,8)
# a bowl on the shelf
bw=[(0,.004),(.03,.0),(.034,.004),(.07,.03),(.088,.062),(.0875,.0645),(.085,.063),(.066,.034),(.03,.012),(0,.011)]
vs=[(r_*math.cos(6.28318*i/96),r_*math.sin(6.28318*i/96),z) for r_,z in bw for i in range(96)]; fs=[(j*96+i,j*96+(i+1)%96,(j+1)*96+(i+1)%96,(j+1)*96+i) for j in range(len(bw)-1) for i in range(96)]
me=bpy.data.meshes.new('bowl'); me.from_pydata(vs,[],fs); o=add(bpy.data.objects.new('bowl',me),mg,True); o.location=(RW-.11,-1.40,.712); o.modifiers.new('s','SUBSURF').render_levels=2
# warm strip under the shelf washes the wall behind the display
l=bpy.data.lights.new('strip','AREA'); l.shape='RECTANGLE'; l.size=1.35; l.size_y=.012; l.energy=9; l.color=(1,.66,.38); o=add(bpy.data.objects.new('strip',l)); o.visible_glossy=False; o.location=(RW-.17,-1.35,.678); o.rotation_euler=(Vector((.12,0,-.5))).to_track_quat('-Z','X').to_euler(); o.visible_camera=False
l=bpy.data.lights.new('low','AREA'); l.size=1.2; l.energy=1.6; l.color=(1,.70,.46); o=add(bpy.data.objects.new('low',l)); o.location=(.9,-1.5,.15); o.rotation_euler=Vector((1,.1,-.75)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False
# stools
def stool(x,y):
    cyl('seat',.165,.165,.03,(x,y,-.29),oak,96)
    for a in range(4):
        q=math.radians(45+90*a); p0=Vector((x+.11*math.cos(q),y+.11*math.sin(q),-.305)); p1=Vector((x+.165*math.cos(q),y+.165*math.sin(q),FL)); d=p1-p0
        o=cyl('sl',.015,.011,d.length,(p0+p1)/2,oak,24); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
stool(.72,-.52); stool(1.42,-1.72)
# rug
rug,_,_=cloth('rug',(.10,.085,.07),(.15,.13,.105),160); grid('rug',60,60,lambda u,v:(-.9+2.3*u,-2.7+1.9*v,FL+.008+.0012*math.sin(u*40)*math.sin(v*31)),rug)
# screens glow with the real pictures (texture pre-inverted for the view transform by lut.py)
def screen(name,file,quad,strength=1):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in quad],[],[(3,2,1,0)]); u=me.uv_layers.new(); 
    for l in me.loops: u.data[l.index].uv=((0,1),(1,1),(1,0),(0,0))[l.vertex_index]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); i=t.nodes.new('ShaderNodeTexImage'); a_=np.load(file); im_=bpy.data.images.new(name,a_.shape[1],a_.shape[0],float_buffer=True,alpha=True); im_.colorspace_settings.name='Linear Rec.709'; im_.pixels.foreach_set(a_[::-1].astype(np.float32).ravel()); im_.update(); i.image=im_; i.extension='EXTEND'
    tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(i.outputs[0],e.inputs[0]); t.links.new(i.outputs[1],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    return add(bpy.data.objects.new(name,me),m)
off=(base.to_3x3()@Vector((0,-1,0)))*.00025
if os.path.exists('scr-phone.npy'):
    screen('scr-phone','scr-phone.npy',[p+off for p in SC]); screen('scr-mac','scr-mac.npy',[p+Vector((-.0003,0,0)) for p in SD])
