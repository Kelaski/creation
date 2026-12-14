# Hair under the cap, brows, moles, eyes.
_s=skin.data.attributes["scalp"].data; sv={i for i in range(len(_s)) if _s[i].value>.5}
zs=[skin.data.vertices[i].co for i in sv]; print("scalp z",min(v.z for v in zs),max(v.z for v in zs),"y",min(v.y for v in zs),max(v.y for v in zs))
ear=J["head"][0]
bm=bmesh.new(); bm.from_mesh(skin.data); bm.verts.ensure_lookup_table()
keep={bm.verts[i] for i in sv}
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co-C0).dot(U)/cH>.45],context='VERTS')
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True,smooth=.3)
bm.normal_update(); mv={}
for v in bm.verts:
    p=v.co; a=math.atan2(p.y-C0.y,p.x-C0.x); st=math.sin(a*95+6*noise.noise(p*30))*.0011+.0018*noise.noise(V((p.x*60,p.y*60,p.z*14)))
    mv[v]=(.0006 if v.is_boundary else .0052+st)
low=min(v.co.z for v in bm.verts)
for v,d in mv.items(): v.co+=v.normal*d
hair=mk("hair",bm,"wood_dk",fixn=False)
ST=bvh(skin); ps=cam_place(ST,HP)
def strip(pts,w0,w1,wm):
    L=[];R=[]; n=len(pts)
    for i,p in enumerate(pts):
        a=V(pts[max(0,i-1)]);b=V(pts[min(n-1,i+1)]);t=(b-a).normalized();m=V((-t.y,t.x)); k=i/(n-1); w=(w0*(1-k)+w1*k)*.5+wm*math.sin(math.pi*k)*.5
        L.append(V(p)+m*w);R.append(V(p)-m*w)
    return L+R[::-1]
decal("browR",[strip([(290,432),(315,419),(345,412),(385,409),(420,414),(446,424)],4,11,9)],ps,"wood",.0014,12)
decal("browL",[strip([(532,426),(560,417),(595,414),(630,419),(655,431),(670,443)],11,4,9)],ps,"wood",.0014,12)
for i,(x,y,r) in enumerate(((440,965,5),(490,996,4.5),(276,1003,5),(287,868,5),(370,826,3.5))): decal("mole%d"%i,[circ(x,y,r,r,8)],ps,"wood_dk",.0006,6)
for s in "RL":
    c=J["eye."+s][0]; 
    o=ball("eye"+s,c,EYE["r"],"trim_white",V((0,-1,0)),1,20)
    et=cam_place(bvh(o),HP); x,y=EYE[s]
    decal("iris"+s,[circ(x,y,16.5,16.5,18)],et,"steel",.0003,20,.0015); decal("pupil"+s,[circ(x,y,7.5,7.5,12)],et,"black",.0006,20,.0015)
    decal("glint"+s,[circ(x-5,y-6,2.6,2.6,6)],et,"white",.0009,20,.0015)
