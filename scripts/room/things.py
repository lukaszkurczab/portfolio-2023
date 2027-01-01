# ---- things of someone who lives here: books, photographs, a dumbbell, running shoes, a gamepad
def tint(name,h,rough=.8): c=[(int(h[i:i+2],16)/255) for i in (1,3,5)]; return mat(name,Base_Color=tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c),Roughness=rough)[0]
# books with a title: spine n is row n of screens/spines.png, 8 px per mm, 60 mm per row; the words run upwards
sp=picture('spines','screens/spines.png',.75); x=KX1-.024-.018-.350
for n,(h_,w_,c) in enumerate(((.205,.030,'#7a3f22'),(.208,.036,'#23262b'),(.238,.056,'#21443f'),(.204,.036,'#b9742f'),(.240,.058,'#2f4656'),(.236,.050,'#4a2a2c'),(.215,.038,'#d8cdb8'),(.222,.034,'#56604a'))):
    y=BY+(.226 if n==0 else .205+.006*(n%3)); z=Z[3]; box('tbook',x,x+w_,BY+.04,y,z,z+h_,tint('tb',c),.0022)
    o=quad('spine',sp,(x+w_-.001,y+.0003,z+.001),(x+w_-.001,y+.0003,z+h_-.001),(x+.001,y+.0003,z+h_-.001),(x+.001,y+.0003,z+.001)); u=o.data.uv_layers[0]
    for l in o.data.loops: a,b=((.001,.001),(h_-.001,.001),(h_-.001,w_-.001),(.001,w_-.001))[l.vertex_index]; u.data[l.index].uv=(a/.24,1-(n*.06+b)/.48)
    x+=w_+.0015
# two photographs from journeys, over the low shelf
frames_=(tint('fr1','#1d1b19',.5),oak)
def photo(n,f,w_,h_,cx,z):
    m=picture(f'photo{n}',f'screens/photo-{n}.jpg',.35)
    M=Matrix.Translation((cx,BY,z)); a,b,e=w_/2,h_/2,.011
    for o in (box('pf',-a-e,a+e,.001,.020,b,b+e,frames_[f],.0012),box('pf',-a-e,a+e,.001,.020,-b-e,-b,frames_[f],.0012),box('pf',-a-e,-a,.001,.020,-b,b,frames_[f],.0012),box('pf',a,a+e,.001,.020,-b,b,frames_[f],.0012),quad('ph',m,(a,.012,b),(-a,.012,b),(-a,.012,-b),(a,.012,-b))): put(o,M)
photo('teide',0,.34,.21,.085,.665); photo('levada',1,.17,.17,-.115,.40)
# a low bench for shoes under the certificates
BX,BZ=LXW+.03,-.16
for i in range(3): ybox('bench',BX+i*.098,BX+.090+i*.098,FY-.43,FY+.40,BZ-.024,BZ,oak,.003)
for y in (FY-.40,FY+.35):
    for x in (BX+.01,BX+.245): box('bleg',x,x+.03,y,y+.03,FL,BZ-.024,steel,.002)
# dumbbell
iron=tint('iron','#6f747a',.42); D_=Matrix.Translation((BX+.15,FY-.20,BZ+.058))@Matrix.Rotation(math.radians(72),4,'Z')
for o in (cyl('db',.067,.067,.085,(-.105,0,0),iron,6,(math.radians(90),math.radians(0),math.radians(90))),cyl('db',.067,.067,.085,(.105,0,0),iron,6,(math.radians(90),0,math.radians(90))),cyl('dh',.0155,.0155,.14,(0,0,0),alu,32,(0,math.radians(90),0))): put(o,D_)
# running shoes: a sole and an upper swept from heel (0) to toe (1)
mesh_,_,_=cloth('knit',(.10,.15,.17),(.15,.21,.23),160); rub=tint('rub','#3a3632',.8)
# suede round the toe, along the sole and at the heel: a weight on every point, so its edge is soft and does not follow the faces
t=mesh_.node_tree; b=t.nodes['Principled BSDF']; w_=t.nodes.new('ShaderNodeAttribute'); w_.attribute_name='worn'; x_=t.nodes.new('ShaderNodeMix'); x_.data_type='RGBA'; x_.inputs[7].default_value=(.07,.09,.095,1)
t.links.new(b.inputs['Base Color'].links[0].from_socket,x_.inputs[6]); t.links.new(w_.outputs['Fac'],x_.inputs[0]); t.links.new(x_.outputs[2],b.inputs['Base Color'])
foam,t,b=mat('foam',Roughness=.9); n_=t.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=38; n_.inputs['Detail'].default_value=8; g_=t.nodes.new('ShaderNodeValToRGB') # dirt on the sole
for e_,p_,c_ in zip((g_.color_ramp.elements[0],g_.color_ramp.elements[1]),(.30,.60),((.33,.29,.23,1),(.42,.37,.29,1))): e_.position=p_; e_.color=c_
co_=t.nodes.new('ShaderNodeTexCoord'); t.links.new(co_.outputs['Object'],n_.inputs[0]); t.links.new(n_.outputs[0],g_.inputs[0]); t.links.new(g_.outputs[0],b.inputs['Base Color']); creases=bpy.data.textures.new('creases','CLOUDS'); creases.noise_scale=.022; creases.noise_depth=3; lace=tint('lace','#b8b2a2',.9)
soft_=lambda x,y:lambda s:np.mean([np.interp(s+d,x,y) for d in (-.05,-.025,0,.025,.05)]); body_=soft_((.1,.35,.5,.72,.86),(.034,.032,.036,.046,.042)); wid=lambda s:body_(s)*math.sqrt(max(.03,1-max(0,(s-.84)/.16,(.12-s)/.12)**2)); side=lambda s:.010*math.sin(max(0,s-.3)*2.2)
top=soft_((0,.06,.2,.34,.5,.7,.88,1),(.080,.086,.070,.082,.074,.050,.034,.022)); low_=lambda s:np.interp(s,(0,.5,.8,1),(.004,.0,.002,.016))
def shoe(M):
    L_=.285; n=72; k=28; ends=.5-.5*np.cos(np.linspace(0,math.pi,40))
    def up(u,v): # v from one side over the instep to the other
        u=.5-.5*math.cos(math.pi*u); a=math.pi*(v-.5); w_=wid(u); c_=math.sin(a); r_=max(0,math.cos(a))**.62; return (side(u)+w_*math.copysign(abs(c_)**.8,c_),u*L_,.026+(top(u)-.026+.026)*r_*.94)
    o=grid('upper',n,k,up,mesh_); bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if ((f.calc_center_median().y/L_-.215)/.165)**2+((f.calc_center_median().x-side(.2))/.026)**2<1 and f.calc_center_median().z>.05],context='FACES')
    for v in bm.verts: # the opening gets a clean rim
        if v.is_boundary and v.co.z>.05: p=(v.co.y/L_-.215)/.165; q=(v.co.x-side(.2))/.026; r_=math.hypot(p,q); v.co.y=(.215+.165*p/r_)*L_; v.co.x=side(.2)+.026*q/r_; u=v.co.y/L_; v.co.z=.026+top(u)*max(0,1-abs((v.co.x-side(u))/wid(u))**2.5)**.31*.94
    bmesh.ops.contextual_create(bm,geom=[v for v in bm.verts if v.co.y<1e-5]) # the back of the heel
    bm.to_mesh(o.data); bm.free()
    k_=lambda a,b,x:smooth_(min(1,max(0,(x-a)/(b-a)))); smooth_=lambda q:q*q*(3-2*q)
    o.data.attributes.new('worn','FLOAT','POINT').data.foreach_set('value',[max(k_(.058,.046,v.co.z),k_(.80,.88,v.co.y/L_),k_(.11,.05,v.co.y/L_)) for v in o.data.vertices])
    m_=o.modifiers.new('c','DISPLACE'); m_.texture=creases; m_.texture_coords='LOCAL'; m_.strength=.004; m_.mid_level=.5
    m_=o.modifiers.new('s','SOLIDIFY'); m_.thickness=.005; m_.offset=-1; q=[o]
    for a,b,e,m in ((.008,.043,.009,foam),(0,.0090,.007,rub)):
        ring=[(side(u)+sg*(wid(u)+e),(u+(u-.5)*.05)*L_) for sg,us in ((1,ends),(-1,ends[::-1])) for u in us]; N_=len(ring); lv=lambda y:low_(y/L_); vs=[(x_,y_,lv(y_)+a) for x_,y_ in ring]+[(x_,y_,lv(y_)*.6+b) for x_,y_ in ring]
        me=bpy.data.meshes.new('sole'); me.from_pydata(vs,[],[(i,(i+1)%N_,(i+1)%N_+N_,i+N_) for i in range(N_)]+[(39-i,40+i-0,41+i,38-i) for i in range(39)]+[(N_+i,N_+i+1,N_+78-i,N_+79-i) for i in range(39)]); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0002); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); q.append(add(bpy.data.objects.new('sole',me),m,True)); b_=q[-1].modifiers.new('b','BEVEL'); b_.width=.003; b_.segments=3; b_.limit_method='ANGLE'
    for i in range(6):
        u=.41+i*.045; w_=.020; cu=bpy.data.curves.new('lace','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0021; s_=cu.splines.new('POLY'); s_.points.add(8)
        for j,pt in enumerate(s_.points): t=j/8-.5; x_=t*2*w_; r_=max(0,1-(abs(x_)/wid(u))**2.5)**.31; pt.co=(side(u)+x_,(u+.012*(1 if i%2 else -1)*t*2)*L_,.026+top(u)*r_*.94+.0045,1)
        c_=bpy.data.objects.new('lace',cu); sc.collection.objects.link(c_); cu.materials.append(lace); q.append(c_)
    for o in q: put(o,M)
shoe(Matrix.Translation((BX+.20,FY+.10,BZ))@Matrix.Rotation(math.radians(-14),4,'Z')); shoe(Matrix.Translation((BX+.075,FY+.09,BZ))@Matrix.Rotation(math.radians(-5),4,'Z')@Matrix.Scale(-1,4,(1,0,0)))
# gamepad on the ledge under the certificates
pad=tint('pad','#33373b',.5); dark=tint('padk','#131517',.45); M=Matrix.Translation((LXW+.034,FY+.02,LZ+.049))@Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Rotation(math.radians(-14),4,'X'); g_=[]
def ball(x,z,rx,ry,rz):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16); o=bpy.context.object; o.matrix_world=Matrix.Translation((x,0,z))@Matrix.Diagonal((rx,ry,rz,1)); return o
for s_ in (-1,1): g_+=[ball(s_*.046,.012,.031,.018,.031),ball(s_*.056,-.012,.022,.017,.034),ball(s_*.061,-.030,.016,.015,.024),ball(s_*.018,.012,.038,.015,.026)]
for o in g_: o.select_set(True)
bpy.context.view_layer.objects.active=g_[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.data.materials.append(pad); r_=o.modifiers.new('r','REMESH'); r_.mode='VOXEL'; r_.voxel_size=.002; r_.use_smooth_shade=True; s_=o.modifiers.new('s','SMOOTH'); s_.iterations=14; s_.factor=.6; put(o,M)
rx=(math.radians(90),0,0)
for x_,z_ in ((.046,.016),(-.020,-.008)): 
    for o in (cyl('st',.0105,.0105,.002,(x_,.0165,z_),dark,40,rx),cyl('st',.0045,.0045,.010,(x_,.020,z_),dark,24,rx),cyl('st',.0080,.0088,.004,(x_,.0265,z_),dark,40,rx)): put(o,M)
for a in range(4): put(cyl('bt',.0042,.0042,.004,(-.046+.0105*math.cos(a*math.pi/2),.0185,.016+.0105*math.sin(a*math.pi/2)),(tint('k','#8d8a80'),dark)[a%2],24,rx),M)
for a,b in ((.0185,.0058),(.0058,.0185)): put(box('dp',.020-a/2,.020+a/2,.014,.0178,-.008-b/2,-.008+b/2,dark,.0008),M)
# a rubber plant in the corner by the window: the way back to the desk passes it
leafm,t,b=mat('leaf',Base_Color=(.030,.075,.035),Roughness=.32,Coat_Weight=.3); stem=tint('stem','#5b4632'); g=np.random.default_rng(12); PLX,PLY=-2.0,.12
pot=cyl('pot',.105,.135,.24,(PLX,PLY,FL+.12),mg,64); cyl('soil',.120,.120,.004,(PLX,PLY,FL+.236),tint('soil','#2a1f18'),48)
def leaf_(M,L_): return put(grid('leafp',6,10,lambda u,v:((u-.5)*.50*L_*math.sin(math.pi*min(1,v*.97+.03))**.75,v*L_,-.55*L_*v*v*.5+.10*L_*abs(u-.5)*2*math.sin(math.pi*v)),leafm),M)
for k,(dx,dy,h_) in enumerate(((0,0,1.42),(.045,-.03,1.12),(-.04,-.045,.86))):
    cu=bpy.data.curves.new('stem','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.007-.001*k; s_=cu.splines.new('POLY'); s_.points.add(12); q=[]
    for j,pt in enumerate(s_.points): v=j/12; p_=(PLX+dx*(1+2.4*v)+.018*math.sin(v*5+k),PLY+dy*(1+2.4*v)+.014*math.cos(v*6+k),FL+.23+v*h_); pt.co=(*p_,1); q.append(p_)
    o=bpy.data.objects.new('stem',cu); sc.collection.objects.link(o); cu.materials.append(stem)
    n=int(h_*11)
    for i in range(n): v=.22+.78*i/(n-1); p_=[np.interp(v,np.linspace(0,1,13),[c_[a] for c_ in q]) for a in range(3)]; leaf_(Matrix.Translation(p_)@Matrix.Rotation(i*2.4+k+g.normal(0,.2),4,'Z')@Matrix.Rotation(math.radians(18+52*v+g.normal(0,8)),4,'X'),g.uniform(.17,.25)*(1-.25*v))
