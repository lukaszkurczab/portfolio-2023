# ---- the shapes of the room, light enough for the browser: src/room/view.ts lays the travel frames over them, so near and far things move apart correctly between two frames
# file: number of points, then triangle counts (only until the last stop, always there, only at the last stop) as uint32; points as int16 x,y,z in 1/7000 m; triangles as uint16
def shapes():
    import struct
    cams=[path(n,t) for n in PT for t in np.linspace(0,1,25)]; key={}; pts=[]; parts=[[],[],[]]
    for o in list(sc.objects):
        if o.type not in('MESH','CURVE') or o.name.split('.')[0] in SKIP: continue
        limit=2600 if o.name=='curtain' else 1200 if o.name=='curtain2' else 500
        for m in o.modifiers: m.show_viewport=m.type not in('BEVEL','WEIGHTED_NORMAL','SUBSURF')
        if o.type=='CURVE': o.data.bevel_resolution=1; o.data.resolution_u=6
        bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); M=o.matrix_world
        n=sum(len(p.vertices)-2 for p in me.polygons)
        if n>limit: # collapse a round thing to fewer triangles
            q=bpy.data.objects.new('q',me); sc.collection.objects.link(q); d=q.modifiers.new('d','DECIMATE'); d.ratio=limit/n; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
        me.calc_loop_triangles(); V=np.array([M@v.co for v in me.vertices]).reshape(-1,3); T=np.array([t.vertices[:] for t in me.loop_triangles]).reshape(-1,3)
        if not len(T): continue
        P=V[T]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); seen=np.zeros(len(T),bool); flat_=len(T)<=2 or o.name in('curtain','curtain2','town')
        for c_ in cams: # keep what some camera of this device can face and frame
            r=P-c_[:3]; a=math.radians(c_[3]); z=r@np.array([-math.sin(a),math.cos(a),0]); x=r@np.array([math.cos(a),math.sin(a),0]); h=r[...,2]; zz=np.maximum(z,.01); k_=c_[4]*.62
            inside=(z>.01).any(1)&~((x>zz*k_).all(1)|(x<-zz*k_).all(1)|(h>zz*(c_[5]+.12*c_[4])).all(1)|(h<zz*(c_[5]-1.12*c_[4]*A)).all(1)); seen|=inside&(flat_|((N*r[:,0]).sum(1)<0)|((N*r[:,0]).sum(1)>0)&(o.type=='MESH' and o.name.startswith('page')))
        kind=0 if o in BEFORE or o.name=='scr-phone' else 2 if o in closed else 1
        for t in T[seen]:
            tri=[]
            for i in t:
                p=tuple(int(round(max(-4.68,min(4.68,q))*7000)) for q in V[i]); 
                if p not in key: key[p]=len(pts); pts.append(p)
                tri.append(key[p])
            if len(set(tri))==3: parts[kind].append(tri)
    assert len(pts)<65536; f=f'out/{DEV}-room.bin'
    open(f,'wb').write(struct.pack('<4I',len(pts),*map(len,parts))+np.array(pts,'<i2').tobytes()+(b'\0\0' if len(pts)%2 else b'')+np.array(sum(parts,[]),'<u2').tobytes()); print('shapes',DEV,len(pts),[len(p) for p in parts],os.path.getsize(f))
SKIP={'city','glasspane'}
quad('town',cover,(-4.6,3,3.6),(4.6,3,3.6),(4.6,3,-1.4),(-4.6,3,-1.4)); shapes()
