# ---- camera: pos, yaw(deg), k = picture width at distance 1, T = slope of the picture's top edge, asp, focus distance, fstop, city(z,scale)
if DEV=='D':
    A=.64
    ST={'hero':((.055,-.85,.34),0,.90,.2385,A,1.16,2.2,(.40,1)),
        'phone':((.187,-.125,.104),0,.74,.187,A,.40,6,(.62,1.3)),
        'mac':((.80,-.96,.345),-90,.90,.235,A,1.21,4,(.62,1.3)),
        'exp':((.25,-1.35,.42),-180,1.20,.34,A,1.95,4,(.62,1.3)),
        'door':((-.20,-1.85,.50),-270,1.10,.26,A,2.1,4,(.42,1.208)),
        'end':((-.25,-1.35,.42),-360,.68,.135,A,4.35,2.0,(.42,1.208),1.5)}
    MID={'t2':[((.02,-1.12,.46),-42,1.15,.36,A,1.9,3.5,(.62,1.3))],   # on the way: a wide view
         't4':[((.06,-1.52,.47),-225,1.28,.31,A,2.1,4,(.5,1.1))],
         't5':[((-.16,-1.30,.48),-315,1.25,.30,A,2.1,3,(.42,1.208))]}
else:
    A=2.2
    ST={'hero':((.17,-.95,.34),0,.362,.382,A,1.25,2.4,(.36,1)),
        'phone':((.262,-.067,.095),0,.354,.475,3.7,.33,9,(.62,1.3)),
        'mac':((1.0,-1.18,.26),-90,.61,.67,3.4,1.01,5,(.62,1.3)),
        'exp':((.02,-1.35,.40),-180,.449,.683,A,1.95,5,(.62,1.3)),
        'door':((-.35,-1.45,.50),-270,.53,.77,A,1.95,5,(.42,1.194)),
        'end':((0,-1.30,.42),-360,.36,.44,A,4.30,2.8,(.42,1.194),1.5)}
    MID={'t2':[((.10,-1.12,.46),-42,.62,.66,A,1.9,3.5,(.62,1.3))],
         't4':[((-.06,-1.45,.47),-225,.60,.72,A,2.1,4,(.5,1))],
         't5':[((-.20,-1.15,.48),-315,.60,.72,A,2.1,3,(.42,1.194))]}
EV={'exp':.30,'door':.30}   # the far end of the room is exposed a little longer, so it does not sink into the dark
def vec(s): p,y,k,T,a,f,n,c,*lit=s; ev=lit.pop() if len(lit)>1 else next((EV[q] for q in EV if ST[q][0]==p),0); return np.array([*p,y,k,T,math.log(f),math.log(n),*c,*(lit or [1]),ev,0 if s is ST['end'] else R0],float)
def low(s): # the bottom crop of a tall phone still, where the next move starts
    s=list(s); s[3]-=s[2]*(s[4]-A); s[4]=A; return tuple(s)
LEGS={'t1':('hero','phone'),'t2':('phone','mac'),'t3':('mac','exp'),'t4':('exp','door'),'t5':('door','end')}
LXW_=-2.35
smooth=lambda t:t*t*t*(t*(6*t-15)+10)
TG={'hero':(PX,PY,.1),'phone':(PX,PY,.1),'mac':(DX,DY,DZ),'exp':(.10,-3.4,.42),'door':(LXW_,-1.45,.67),'end':(PX,PY,.1)}   # what each stop shows
def far(n,v): y=math.radians(v[3]); return (TG[n][0]-v[0])*-math.sin(y)+(TG[n][1]-v[1])*math.cos(y)
def sharp(a,b,s,v): # focus stays on the object left behind, then on the next one: a screen is readable before the camera stops
    f=[math.log(ST[n][5]*far(n,v)/far(n,vec(ST[n]))) if far(n,v)>.3*far(n,vec(ST[n])) else v[6] for n in (a,b)]
    w=smooth(min(1,max(0,(s-.25)/.4))); v[6]=f[0]*(1-w)+f[1]*w; return v
def path(name,t):
    s=smooth(t); a,b=LEGS[name]
    P=[vec(low(ST[a])),*map(vec,MID.get(name,())),vec(ST[b])]; n=len(P)-1
    # the curve through the points in between: starts and ends at rest, never stops on the way
    v=sum(q*math.prod((s*n-j)/(i-j) for j in range(n+1) if j!=i) for i,q in enumerate(P))
    if name=='t5': # the last third: the focus leaves the room and finds the town
        q=smooth(min(1,max(0,(s-.60)/.40))); v[6]=math.log(1.9)*(1-q)+P[-1][6]*q; v[12]=R0*(1-q)
    else: v=sharp(a,b,s,v)
    return v
def step_(va,vb): # similarity (scale, dx, dy in picture widths) that carries frame a to frame b at the focus depth
    ca,cb=va,vb; f=lambda v:(np.array([-math.sin(math.radians(v[3])),math.cos(math.radians(v[3])),0]),np.array([math.cos(math.radians(v[3])),math.sin(math.radians(v[3])),0]))
    (fa,ra),(fb,rb)=f(ca),f(cb); d=math.exp((ca[6]+cb[6])/2); P=[];Q=[]
    for u in (.2,.5,.8):
        for w_ in (.2*A,.5*A,.8*A):
            r=ca[:3]+d*(fa+(u-.5)*ca[4]*ra+(ca[5]-w_*ca[4])*np.array([0,0,1.]))-cb[:3]; z=r@fb; P.append((u,w_)); Q.append(((r@rb/z)/cb[4]+.5,(cb[5]-r[2]/z)/cb[4]))
    P,Q=np.array(P),np.array(Q); p0,q0=P-P.mean(0),Q-Q.mean(0); s=(p0*q0).sum()/(p0*p0).sum(); return s,*(Q.mean(0)-s*P.mean(0))
# almost bare walls: the camera turns up to twice as fast there. Start and end of the stretch (t); the speed changes over .12 on each side
BARE={('D','t3'):(.44,.64),('M','t3'):(.48,.68),('M','t4'):(.52,.65)}
def pace(n,t):
    if (DEV,n) not in BARE: return 1
    a,b=BARE[DEV,n]; r=lambda x:smooth(min(1,max(0,x))); return 1-.5*r((t-a)/.12+.5)*r((b-t)/.12+.5)
PT={}
for n_,N_ in FRAMES.items(): # frames sit at equal steps of visible movement, not of time
    tt=np.linspace(0,1,801); V_=[path(n_,t) for t in tt]; m_=[0]; raw=0
    for a_,b_ in zip(V_,V_[1:]): s_,x_,y_=step_(a_,b_); d_=math.hypot(x_+(s_-1)*.5,y_+(s_-1)*.5*A)+.4*abs(s_-1)+2e-5; raw+=d_; m_.append(m_[-1]+d_*pace(n_,tt[len(m_)]))
    N_=round((N_-1)*m_[-1]/raw)+1; print('FRAMES',n_,N_)
    t_=np.interp(np.linspace(0,m_[-1],N_),m_,tt)
    PT[n_]={'t':[round(float(t),5) for t in t_]}
if DEV=='M': # portrait: where the lower edge of the lit screen left behind is in every frame (in picture widths), so words can end there
    def edge_(v,X): a=math.radians(v[3]); r=np.array(X)-v[:3]; z=r@np.array([-math.sin(a),math.cos(a),0]); return (v[5]-r[2]/z)/v[4] if z>.05 else -9
    for n_,S_ in (('t2',SC),('t3',SD)):
        PT[n_]['edge']=[]
        for t in PT[n_]['t']: v=path(n_,t); lo=max(edge_(v,S_[2]),edge_(v,S_[3])); PT[n_]['edge'].append(round(float(lo+.05*(lo-edge_(v,S_[0]))),3))
def blur_(v,S_): # how wide the lens smears a screen, in picture widths: the page lays the exact picture on it only while it is in focus
    p_=(S_[0]+S_[2])/2-Vector(v[:3]); a_=math.radians(v[3]); z=p_.y*math.cos(a_)-p_.x*math.sin(a_); f_=.036/v[4]; d_=math.exp(v[6])
    return round(float(min(.05,f_/math.exp(v[7])*abs(z-d_)/z*f_/(d_-f_)/.036)),5) if z>.05 else .05
for n_ in ('t1','t2','t3'): PT[n_]['soft']=[[blur_(path(n_,t),S_) for t in PT[n_]['t']] for S_ in (SC,SD)]
for n_ in FRAMES: PT[n_]['mid']=[[*s[0],*s[1:4]] for s in MID.get(n_,())]
json.dump({**PT,'screens':[[[round(c_,5) for c_ in p_] for p_ in S_] for S_ in (SC,SD)],'cam':{n:[*s[0],*s[1:4]] for n,s in ST.items()}},open(f'out/{DEV}-path.json','w'))
c=bpy.data.cameras.new('c'); cam=add(bpy.data.objects.new('c',c)); sc.camera=cam; c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.clip_start=.01; c.dof.use_dof=True; c.dof.aperture_blades=0
def setcam(v,asp):
    x,y,z,yaw,k_,T,lf,ln,cz,cs,lit,ev,far_=v; focus(far_); sc.view_settings.exposure=ev; lamp.data.energy=3.4*lit; bulb.data.energy=26*lit; win.data.energy=3.2+2.4*(1-lit); sky.data.energy=1.05*win.data.energy
    if REST: shine.inputs[0].default_value=.05*(1-far_/R0)
    cam.location=(x,y,z); cam.rotation_euler=(math.radians(90),0,math.radians(yaw)); c.lens=36/k_; c.shift_x=0; c.shift_y=(T-k_*asp/2)/k_
    c.dof.focus_distance=math.exp(lf); c.dof.aperture_fstop=math.exp(ln); city.location.z=cz; city.scale=(cs,1,cs)

    for n in ('scr-phone','scr-mac'): # screens keep the exact colours of the screenshots
        if n in sc.objects: next(q for q in sc.objects[n].data.materials[0].node_tree.nodes if q.type=='EMISSION').inputs[1].default_value=2**-ev
    sc.render.resolution_x=WID; sc.render.resolution_y=round(WID*asp/2)*2; bpy.context.view_layer.update()
sc.render.resolution_percentage=100; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.012; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.sample_clamp_indirect=3; cy.max_bounces=8; cy.transmission_bounces=6; cy.transparent_max_bounces=10; cy.caustics_reflective=False; cy.caustics_refractive=False
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
cy.device='GPU'; sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
fm=sc.render.image_settings; fm.file_format='PNG'
def late(on): # the last stop has its own things on the desk
    for o in BEFORE+[o for o in sc.objects if o.name=='scr-phone']: o.hide_render=on
    if REST:
        for o in closed: o.hide_render=not on
def ready(): # a laptop on a low battery waits for its charger; a nearly full disk stops the work
    import re,shutil,subprocess,sys,time
    while shutil.which('pmset'):
        b=subprocess.run(['pmset','-g','batt'],capture_output=True,text=True).stdout; m=re.search(r'(\d+)%',b)
        if 'AC Power' in b or not m or int(m[1])>=30: break
        print('battery low, waiting',flush=True); time.sleep(60)
    if shutil.disk_usage('.').free<4e9: sys.exit('less than 4 GB free: stopped')
def go(name,deep=False): # the file gets its name only when it is whole, so a stopped run can go on
    f=os.path.abspath(f'out/{DEV}-{name}.png'); part=f[:-4]+'.part.png'
    if os.path.exists(f) or os.path.exists(f[:-3]+'webp'): return
    ready(); fm.color_depth='16' if deep else '8'; sc.render.filepath=part; bpy.ops.render.render(write_still=True); os.replace(part,f)
def proj(P): q=world_to_camera_view(sc,cam,P); return [q.x,1-q.y]
def flat(name,v):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); t.links.new(e.outputs[0],o.inputs[0]); return m
masked=False
for j in JOBS:
    if j=='mesh': exec(open('mesh.py').read()); continue
    if j.startswith('mask-'): # white where the window glass (or, for the mac, the wall) is: keep these jobs last
        n=j[5:]; setcam(vec(ST[n]),ST[n][4])
        if not masked:
            masked=True; bl,wh=flat('bl',0),flat('wh',1); keep=city if n in('hero','phone','end') else None
            sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; cy.max_bounces=0
            for o in sc.objects:
                if o.type=='LIGHT': o.hide_render=True
                if o.type in('MESH','CURVE'):
                    if o.name.startswith('scr-') or o.name=='glasspane': o.hide_render=True; continue
                    for i in range(len(o.data.materials)): o.data.materials[i]=bl
            w.node_tree.nodes['Background'].inputs[1].default_value=0
        for o in sc.objects:
            on=o.name.startswith('wall') if n not in('hero','phone','end') else o.name=='city'
            if o.type=='MESH' and o.data.materials:
                if on or o.name.startswith('wall') or o.name=='city': o.data.materials[0]=wh if on else bl
        go(j)
    elif j in ST:
        for q in ('scr-phone','scr-mac'): # stills get the exact PNG in compose.py instead
            if q in sc.objects: sc.objects[q].visible_camera=(q!={'hero':'scr-phone','phone':'scr-phone','mac':'scr-mac'}.get(j))
        late(j=='end'); setcam(vec(ST[j]),ST[j][4]); go(j,True)
        for q in ('scr-phone','scr-mac'):
            if q in sc.objects: sc.objects[q].visible_camera=True
        cs=ST[j][7][1]; cz=ST[j][7][0]
        pl=lambda x,z:proj(Vector((CX_+x*CP*cs,3,cz+z*CP*cs)))   # a place in the town, in this picture
        L=[[*pl(x,z),abs(pl(R0/CP,0)[0]-pl(0,0)[0]),*c_,g*quiet(x)] for x,z,*c_,g in DISCS] if j!='end' else [[*pl(x,z),abs(pl(w_,0)[0]-pl(0,0)[0]),abs(pl(0,h_)[1]-pl(0,0)[1])] for x,z,w_,h_,y_ in json.load(open('out/krakow.json'))['dark']]
        json.dump({'quad':[proj(P) for P in {'hero':SC,'phone':SC,'mac':SD}.get(j,[])],'lights':[l for l in L if -.05<l[0]<1.05 and -.05<l[1]<1.05]},open(f'out/{DEV}-{j}.json','w'))
    else:
        n,rg=j.split(':'); rg,_,st=rg.partition('/'); a_,b_=map(int,rg.split('-')); late(n=='t5')
        for i in range(a_,min(b_,len(PT[n]["t"])-2)+1,int(st or 1)): setcam(path(n,PT[n]['t'][i]),A); go(f'{n}-{i:03d}')
