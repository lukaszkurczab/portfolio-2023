# ---- second half of the room: end of the table, low shelf on the back wall, door
BY=-3.4; LXW=-2.35
box('wallB',LXW-.1,RW+.1,BY-.1,BY,FL,1.92,paint); box('bbB',LXW,RW,BY,BY+.014,FL,FL+.09,white)
def picture(name,file,m_rough=.8):
    m,t,b=mat(name,Roughness=m_rough); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(file)); i.extension='EXTEND'; t.links.new(i.outputs[0],b.inputs['Base Color']); return m
def quad(name,m,a,b,c,d): # corners: top left, top right, bottom right, bottom left
    me=bpy.data.meshes.new(name); me.from_pydata([a,b,c,d],[],[(3,2,1,0)]); u=me.uv_layers.new()
    for l in me.loops: u.data[l.index].uv=((0,1),(1,1),(1,0),(0,0))[l.vertex_index]
    return add(bpy.data.objects.new(name,me),m)
# Experience: low shelf, ring binders, a small lamp
SZ=-.10
box('lowtop',-.22,1.55,BY+.005,BY+.36,SZ-.03,SZ,oak2,.003); box('lowbot',-.22,1.55,BY+.005,BY+.36,FL+.08,FL+.105,oak2,.003)
for x in (-.22,.36,.94,1.528): box('lowside',x,x+.022,BY+.005,BY+.355,FL,SZ-.03,oak2,.002)
def shelfbooks(x,n,seed,z):
    g=np.random.default_rng(seed)
    for i in range(n):
        w_=g.uniform(.018,.04); h_=g.uniform(.2,.30); d_=g.uniform(.16,.22); m=bm_[g.integers(len(bm_))]; box('lbook',x,x+w_,BY+.04,BY+.04+d_,z,z+h_,m,.0025); x+=w_+.001
shelfbooks(-.17,13,5,FL+.106); shelfbooks(.42,9,9,FL+.106); shelfbooks(1.0,14,2,FL+.106)
lab,_,_=mat('label',Base_Color=(.62,.60,.54),Roughness=.7)
bc2=[cloth(f'bind{i}',c,tuple(v*1.25 for v in c),60)[0] for i,c in enumerate(((.055,.13,.15),(.34,.16,.06),(.05,.06,.075)))]
def binder(x,m,word=None): # spine towards the room
    H,Wb,Db=.318,.072,.285; M=Matrix.Translation((x,BY+.035,SZ)); y=Db
    for o in (box('b1',0,.0035,0,Db,0,H,m,.0012),box('b2',Wb-.0035,Wb,0,Db,0,H,m,.0012),box('b3',0,Wb,y-.0035,y,0,H,m,.0014),box('b4',.006,Wb-.006,.01,y-.012,.006,H-.012,edge,.0006),box('b5',.012,Wb-.012,y,y+.0008,.118,.292,lab,.0003)): put(o,M)
    bpy.ops.mesh.primitive_torus_add(major_radius=.0125,minor_radius=.0022,major_segments=40,minor_segments=10); r=bpy.context.object; r.data.materials.append(alu); r.location=(Wb/2,y+.0008,.075); r.rotation_euler=(math.radians(90),0,0); put(r,M)
    h=cyl('hole',.0115,.0115,.0012,(Wb/2,y+.0006,.075),bez,40,(math.radians(90),0,0)); put(h,M)
    if word: p=quad('word',picture('word',f'screens/binder-{word}.png',.7),(Wb-.0125,y+.0011,.119),(Wb-.0125,y+.0011,.291),(.0125,y+.0011,.291),(.0125,y+.0011,.119)); p.data.uv_layers[0].data.foreach_set('uv',[q for l in p.data.loops for q in ((0,1),(1,1),(1,0),(0,0))[l.vertex_index]]); put(p,M)
binder(.208,bc2[2],1); binder(.131,bc2[0],2)
GX,GY,GZ=-.10,BY+.19,SZ+.135   # the lamp: a milk-glass globe on a turned foot
cyl('gfoot',.052,.030,.05,(GX,GY,SZ+.025),oak,64); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=.09); me=bpy.data.meshes.new('globe'); bm.to_mesh(me); bm.free()
gm=bpy.data.materials.new('globe'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.8,.7,.55,1); b.inputs['Emission Color'].default_value=(1,.62,.30,1); b.inputs['Roughness'].default_value=.25
# brightest round the bulb, warmer and darker towards the rim and the top: a ball, not a disc
t=gm.node_tree; lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; ge_=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(ge_.outputs['Object'],sx.inputs[0])
def rm(i,*v): n=t.nodes.new('ShaderNodeMapRange'); t.links.new(i,n.inputs[0]); [setattr(n.inputs[k+1],'default_value',q) for k,q in enumerate(v)]; n.interpolation_type='SMOOTHSTEP'; return n.outputs[0]
mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; t.links.new(rm(lw.outputs['Facing'],.0,.95,.62,.05),mu.inputs[0]); t.links.new(rm(sx.outputs[2],-.06,.09,1,.45),mu.inputs[1]); t.links.new(mu.outputs[0],b.inputs['Emission Strength'])
rc=t.nodes.new('ShaderNodeValToRGB'); rc.color_ramp.elements[0].color=(1,.30,.07,1); rc.color_ramp.elements[1].color=(1,.60,.27,1); rc.color_ramp.elements[1].position=.8; t.links.new(mu.outputs[0],rc.inputs[0]); t.links.new(rc.outputs[0],b.inputs['Emission Color'])
o=add(bpy.data.objects.new('globe',me),gm,True); o.location=(GX,GY,GZ); o.visible_shadow=False
l=bpy.data.lights.new('globel','POINT'); l.energy=5.5; l.color=(1,.62,.32); l.shadow_soft_size=.088; o=add(bpy.data.objects.new('globel',l)); o.location=(GX,GY,GZ); o.visible_camera=False; o.visible_glossy=False
area('shelffill',(.9,-1.9,1.6),(.55,-3.3,.1),.6,5.5,(1,.72,.46),spread=120).visible_glossy=False
# Certificates and education: three plain frames, a ledge for the keys, the door left ajar
D0,D1,DT=-.86,.02,1.32                                # doorway in the left wall
box('wallD',LXW-.1,LXW,BY-.1,D0,FL,1.92,paint); box('wallD',LXW-.1,LXW,D1,.62,FL,1.92,paint); box('wallD',LXW-.1,LXW,D0,D1,DT,1.92,paint); box('bbD',LXW,LXW+.014,BY,D0-.07,FL,FL+.09,white)
for y in (D0-.07,D1): box('jamb',LXW-.1,LXW+.018,y,y+.07,FL,DT+.07,white,.003)
box('jamb',LXW-.1,LXW+.018,D0,D1,DT,DT+.07,white,.003)
leaf=[box('leaf',-.042,0,-.88,0,FL+.005,DT-.004,white,.003),*[box('panel',-.0,.006,-.76,-.12,a,b,white,.004) for a,b in ((FL+.2,.0),(.12,DT-.14))],cyl('knob',.011,.011,.05,(.025,-.81,.27),steel,32,(0,math.radians(90),0)),box('lever',.044,.056,-.82,-.70,.262,.278,steel,.004)]
for o in leaf: put(o,Matrix.Translation((LXW-.05,D1,0))@Matrix.Rotation(math.radians(-62),4,'Z'))
hall=bpy.data.materials.new('hall'); hall.use_nodes=True; b=hall.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.5,.38,.26,1)
box('hallf',LXW-1.3,LXW-.0,-2.4,1.4,FL-.02,FL-.001,oak2); box('hallw',LXW-1.3,LXW-1.2,-2.4,1.4,FL,1.92,hall)
l=bpy.data.lights.new('halll','AREA'); l.size=.5; l.energy=30; l.color=(1,.66,.36); o=add(bpy.data.objects.new('halll',l)); o.location=(LXW-.75,-.55,1.7); o.visible_camera=False
cert=[picture(f'cert{i}',f'screens/cert-{i}.png',.6) for i in (1,2,3)]; mount,_,_=mat('mount',Base_Color=(.60,.58,.53),Roughness=.85)
FY,FZ=-1.45,.67
for i,(w_,h_) in enumerate(((.27,.36),)*3):
    y=FY+(i-1)*.30; x=LXW; box('fr',x,x+.020,y-w_/2,y+w_/2,FZ-h_/2,FZ+h_/2,(walnut,oak,walnut)[i],.0015); box('mt',x+.012,x+.0208,y-w_/2+.013,y+w_/2-.013,FZ-h_/2+.013,FZ+h_/2-.013,mount,.0003)
    a,b=.1025,.1468; quad('ct',cert[i],(x+.0212,y-a,FZ+b),(x+.0212,y+a,FZ+b),(x+.0212,y+a,FZ-b),(x+.0212,y-a,FZ-b))
LZ=.30; ybox('ledge',LXW+.001,LXW+.15,FY-.42,FY+.42,LZ-.022,LZ,oak2,.002)
def ledgebooks(y,n,seed):
    g=np.random.default_rng(seed); z=LZ
    for i in range(n): h_=g.uniform(.016,.03); box('fb',LXW+.012,LXW+.135,y,y+g.uniform(.17,.21),z,z+h_,bm_[g.integers(len(bm_))],.0025); z+=h_+.0005
ledgebooks(FY-.36,3,21)
o=bpy.data.objects['bowl'].copy(); sc.collection.objects.link(o); o.location=(LXW+.078,FY+.25,LZ); o.scale=(.75,.75,.6)
area('doorfill',(-1.9,-1.25,1.8),(LXW,FY,.5),.4,7.5,(1,.72,.46),spread=125).visible_glossy=False
# bookcase from the low shelf to the corner
KX0,KX1,KT=-2.30,-.23,.86; Z=[FL+.06,-.28,.10,.48]
for x in (KX0,-1.625,-.93,KX1-.024): box('kside',x,x+.024,BY+.002,BY+.29,FL,KT,walnut,.003)
for z in Z+[KT]: box('kshelf',KX0,KX1,BY+.002,BY+.288,z-.024,z,walnut,.002)
def tall(x,x1,seed,z):
    g=np.random.default_rng(seed)
    while x<x1:
        w_=g.uniform(.016,.042); h_=g.uniform(.19,.29); d_=g.uniform(.15,.21); box('kbook',x,x+w_,BY+.04,BY+.04+d_,z,z+h_,bm_[g.integers(len(bm_))],.0025); x+=w_+.001
for i,(a,b) in enumerate(((.03,1.34),(1.40,1.98),(.03,.60),(.99,2.03),(.04,.64),(.96,1.34),(1.42,2.0),(.03,.50),(.72,1.33),(1.40,1.68))): tall(KX0+a,KX0+b,30+i,Z[(0,0,1,1,2,2,2,3,3,3)[i]])
o=bpy.data.objects['mug'].copy(); sc.collection.objects.link(o); o.location=(KX0+.80,BY+.17,Z[1])
o=bpy.data.objects['bowl'].copy(); sc.collection.objects.link(o); o.location=(KX0+.80,BY+.15,Z[2]); o.scale=(1.1,1.1,1.5)
# light from the ceiling lamps nobody sees: enough to read the far walls, not enough to end the evening
area('case',(-1.0,-1.7,1.8),(-1.3,-3.3,.3),.7,7,(1,.72,.46),spread=130).visible_glossy=False
area('corner',(1.0,-2.2,1.75),(2.05,-3.4,.55),.8,3.2,(1,.70,.44),spread=110).visible_glossy=False
area('corner3',(-.9,-.6,1.75),(-2.2,.3,.2),.6,5,(1,.72,.48),spread=120).visible_glossy=False
# the last stop: the work is over. The notebook is closed, the phone sleeps on it, the mug is nearer to the window
closed=[*[rbox('nbc',(.138,.192,.0022),(0,0,z),cover,.0008,rcorner=.007) for z in (.0011,.0139)],box('nbp',-.066,.066,-.093,.093,.0022,.0128,edge,.0006)]
NC=(-.02,.352) if DEV=='D' else (-.03,.352)
for o in closed: put(o,Matrix.Translation((*NC,0))@Matrix.Rotation(math.radians(-76),4,'Z'))
_L=Matrix.Translation((NC[0]-.02,NC[1]-PH/2+.002,.0151+PT/2))@Matrix.Translation((0,PH/2,0))@Matrix.Rotation(math.radians(-58),4,'Z')@Matrix.Translation((0,-PH/2,0))@Matrix.Rotation(math.radians(-90),4,'X')
asleep,_,_=mat('asleep',Base_Color=(.004,.004,.005),Roughness=.22,Specular_IOR_Level=.12)
def again(o,m): q=o.copy(); q.parent=None; sc.collection.objects.link(q); q.matrix_world=m; closed.append(q)
for o in BEFORE:
    if o.name in('body','front'): again(o,_L); closed[-1].data=o.data.copy(); closed[-1].data.materials[0]=asleep if o.name=='front' else metal
    if o.name in('mug','h','tea'): again(o,Matrix.Translation(((.165 if DEV=='D' else .125)-MX,.345-MY,0))@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale))
# what the glass gives back of the lit room
pane=bpy.data.materials.new('glass'); pane.use_nodes=True; t=pane.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); a=t.nodes.new('ShaderNodeBsdfTransparent'); b=t.nodes.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value=0; shine=t.nodes.new('ShaderNodeMixShader'); t.links.new(a.outputs[0],shine.inputs[1]); t.links.new(b.outputs[0],shine.inputs[2]); t.links.new(shine.outputs[0],o.inputs[0])
pane=quad('glasspane',pane,(-1.7,.5,1.5),(1.1,.5,1.5),(1.1,.5,.04),(-1.7,.5,.04)); pane.visible_shadow=pane.visible_diffuse=pane.visible_glossy=False
grid('curtain2',300,60,lambda u,v:(-1.84+.36*u+.010*math.sin(v*4+u*8),.425+.028*math.sin(u*26+.7*math.sin(v*2.2+u*5))*(.75+.25*v)+.009*math.sin(u*60+v*3),-.72+2.38*v),lin)
exec(open('things.py').read())
