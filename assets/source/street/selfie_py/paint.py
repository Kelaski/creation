# Last stage: drop what can never be seen, close the garment openings, thin the meshes, then paint:
# faded, weathered paint.
def swl(n): return PAL[n][:3]
def bm_of(o): b=bmesh.new(); b.from_mesh(o.data); return b
def put(o,b): b.to_mesh(o.data); b.free()
# ---- 1. hidden skin and jeans
def dirs(n):
    out=[]
    for i in range(n): z=1-2*(i+.5)/n; a=i*2.399963; r=math.sqrt(1-z*z); out.append(V((r*math.cos(a),r*math.sin(a),z)))
    return out
def cull(o,others,n=48,keep=1):
    b=bm_of(o); b.normal_update(); D=dirs(n); vis=set()
    for v in b.verts:
        p=v.co+v.normal*.0015
        for d in D:
            if d.dot(v.normal)<.05: continue
            if all(t.ray_cast(p,d,1.5)[0] is None for t in others): vis.add(v); break
    for _ in range(keep): vis|={e.other_vert(v) for v in list(vis) for e in v.link_edges}
    n0=len(b.faces); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in vis],context='VERTS'); print("cull",o.name,n0,"->",len(b.faces)); put(o,b)
# ---- 2. garment openings: the cloth turns in and up, and a dark lining closes the hole
def hem_in(o,pick,t,depth,up):
    b=bm_of(o); b.normal_update(); es=[e for e in b.edges if e.is_boundary and all(pick(v.co) for v in e.verts)]
    loops=[]; left=set(es)
    while left:
        e=left.pop(); lp=[e.verts[0],e.verts[1]]
        while True:
            nx=next((x for x in lp[-1].link_edges if x in left),None)
            if nx is None: break
            left.discard(nx); y=nx.other_vert(lp[-1])
            if y is lp[0]: break
            lp.append(y)
        if len(lp)>12: loops.append(lp)
    for lp in loops:
        c=sum((v.co for v in lp),V((0,0,0)))/len(lp); m=len(lp); ax=V((0,0,0))
        for i in range(m): ax+=(lp[i].co-c).cross(lp[(i+1)%m].co-c)
        ax.normalize(); u=up(c); ax=ax if ax.dot(u)>0 else -ax
        def inw(v):
            q=c-v.co; q-=ax*q.dot(ax); return q.normalized()
        prev=lp; I=[inw(v) for v in lp]
        for (ti,de) in ((t*.5,-t*.35),(t,0),(t+depth,depth)):
            cur=[b.verts.new(v.co+i_*ti+ax*de) for v,i_ in zip(lp,I)]
            for i in range(m):
                j=(i+1)%m
                f=b.faces.new((prev[i],prev[j],cur[j],cur[i])); f.smooth=True
            prev=cur
        cv=b.verts.new(sum((v.co for v in prev),V((0,0,0)))/m)
        for i in range(m): b.faces.new((prev[i],prev[(i+1)%m],cv))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); print("hem",o.name,[(len(l),[round(c,3) for c in sum((v.co for v in l),V((0,0,0)))/len(l)]) for l in loops]); put(o,b)
# ---- 3. thinner meshes (before the hems, which stay crisp)
def thin(o,ratio):
    m=o.modifiers.new("d","DECIMATE"); m.ratio=ratio; m.use_collapse_triangulate=True
    dg=bpy.context.evaluated_depsgraph_get(); n=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); o.modifiers.clear(); o.data=n
    for p in n.polygons: p.use_smooth=True
for n,r in THIN.items():
    for o in [x for k,x in PARTS.items() if k.startswith(n)]: thin(o,r)
el={s:J["lowerarm01."+s] for s in "RL"}; sh={s:J["upperarm01."+s][0] for s in "RL"}
hem_in(tee,lambda p:p.z<.90,.0035,.026,lambda c:V((0,0,1)))
hem_in(tee,lambda p:1.1<p.z<1.45 and abs(p.x-.012)>.08,.0035,.035,lambda c:(sh["R"] if c.x<0 else sh["L"])-c)
hem_in(tee,lambda p:p.z>1.40 and abs(p.x-.012)<.12,.003,.022,lambda c:V((0,0,-1)))   # the neck: nothing shows down the collar
hem_in(jeans,lambda p:p.z<.30,.003,.03,lambda c:V((0,0,1)))
COVER=[bvh(ob[n]) for n in ("tee","jeans","collar","cap","hair")]
cull(skin,COVER); cull(jeans,[COVER[0]],keep=1)
HEMZ=min(v.co.z for v in tee.data.vertices)
b=bm_of(jeans); bmesh.ops.delete(b,geom=[q for q in b.faces if min(v.co.z for v in q.verts)>HEMZ+.028],context='FACES'); put(jeans,b)   # above the hem, where they lie right under the tee
thin(skin,.55)
# ---- 4. paint
N3=lambda p,k,kz=None,o=0: noise.noise(V((p.x*k+o,p.y*k-o,p.z*(kz or k)+o*.7)))
def fbm(p,k,o=0): return N3(p,k,None,o)*.62+N3(p,k*2.3,None,o+9)*.30+N3(p,k*5,None,o+21)*.14
eyeC=V((hx,J["eye.R"][0].y,eyez))
def face_zone(p): return (p-(eyeC+V((0,-.02,-.035)))).length<.105 and p.y<eyeC.y+.05
PRC=pt_(qp((.5,.62)))[0]
def print_zone(p): return max(0,1-(p-PRC).length/.17)
CUFF_Z=min(v.co.z for v in jeans.data.vertices)
TEE_HEM=min(v.co.z for v in tee.data.vertices)
def isocut(b,lay,f):
    """cuts the mesh along f=0, so a region's edge is a smooth line and not a stair of triangles"""
    b.normal_update(); val={}
    for v in b.verts:
        val[v]=f(v.co,v.normal)
    for e in b.edges:
        a,c=e.verts; x,y=val[a],val[c]
        if x*y<0:
            t=x/(x-y)
            if t<.14: val[a]=0
            elif t>.86: val[c]=0
    cut=[(e,val[e.verts[0]]/(val[e.verts[0]]-val[e.verts[1]])) for e in b.edges if val[e.verts[0]]*val[e.verts[1]]<0]
    for e,t in cut:
        a=e.verts[0]; ne,nv=bmesh.utils.edge_split(e,a,t); val[nv]=0
    for fc in list(b.faces):
        z=[v for v in fc.verts if val[v]==0]
        if len(z)==2 and not any(e.other_vert(z[0]) is z[1] for e in z[0].link_edges if e in fc.edges):
            try: bmesh.utils.face_split(fc,z[0],z[1])
            except ValueError: pass
    bmesh.ops.triangulate(b,faces=[fc for fc in b.faces if len(fc.verts)>3])
    for fc in b.faces:
        if sum(val[v] for v in fc.verts)>0: fc[lay]+=1
def lime(p,nn):   # bird lime on what faces up: cap, shoulders, forearm
    return N3(p,16,16,40)*.8+N3(p,45,45,5)*.25-.36-(0 if nn.z>.45 else 1)
def streak(p,nn):   # gray runs the rain drew down the tee
    return N3(p,52,2.2,60)+.5*N3(p,7,3,14)-.60-(.25 if face_zone(p) else 0)-(.6*print_zone(p))-(1 if nn.z>.6 else 0)
def pick(o,p,nn):
    """(swatch, gray) of sound paint at a point"""
    n,c=o.name,o["c"]; q=fbm(p,14,30); fade=nn.z*.5+q
    if n=="skin":
        e=(p-eyeC); 
        if face_zone(p) and abs(p.x-LIPC.x)<.030 and abs(p.z-LIPC.z-.0+.0)<LIPH and p.y<LIPC.y+.016: return ("brick",1.0)
        cheek=min((p-k).length for k in CHEEK); kn_=any((p-J[k][0]).length<.012 for k in KNUCK)
        if cheek<.020+.006*q or kn_: return ("copper",.97)
        return ("copper",1.04) if fade>-.25 else ("copper",.93)
    if n in("tee","collar"): return ("plaster_white",1.0) if fade>-.05 else (("white",.95) if fade>-.40 else ("white",.84))
    if n=="jeans":
        if p.z<CUFF_Z+.012 and N3(p,90,60,3)>-.1: return ("stone_dk",.85) if N3(p,160,60,8)>.1 else ("trim_charcoal",1.0)
        th=0
        for s in "RL":
            side=V((hp[s].x*.45+kn[s].x*.55,-.08,.70)); r=math.hypot((p.x-side.x)/.055,(p.z-.66)/.20); th=max(th,math.exp(-r*r)*(1 if nn.y<-.2 else 0)); r=math.hypot((p.x-ank[s].x)/.05,(p.z-.30)/.16); th=max(th,.6*math.exp(-r*r)*(1 if nn.y<-.2 else 0))
        return ("navy",.56+.22*th+.05*q)   # dark denim, worn lighter on thighs and shins (weave() mixes in the gray)
    if n.startswith("iris"): return (c,.72)
    if n.startswith("eye"): c="plaster_white"
    if n.startswith("eye") and p.z>J["eye."+n[3]][0].z+.0036: return (c,.46)
    if n.startswith("eye"): return (c,.80)
    if n.startswith("crest_g") or n=="crest_rib2": return (c,.74)
    if n.startswith("crest"): return (c,.90)
    if n.startswith("pr_") and c!="black": return (c,.88 if q>0 else .80)
    if c=="black": return ("trim_charcoal",.62) if fade>.35 else ("black",1.0)
    if c=="amber": return ("amber",1.0) if q>-.2 else ("yellow",.95)
    if c=="trim_white": return ("trim_white",1.0) if fade>-.2 else ("plaster_white",.95)
    return (c,1.0)
TS_=bvh(skin)
hl=cam_place(TS_,HP)((462,727)); LIPC=hl[0]; LIPH=.0075
CHEEK=[cam_place(TS_,HP)(q)[0] for q in ((330,600),(600,610))]+[cam_place(TS_,HP)((470,600))[0]]
KNUCK=[k for k in J if k.startswith("finger") and k.split("-")[1][0]=="2"]
def weave(b):
    """the corners that take charcoal instead of navy: every other one, so the two blend into one even dark denim"""
    gray={}
    for v in b.verts:
        k=sum(1 if gray[w] else -1 for w in (e.other_vert(v) for e in v.link_edges) if w in gray); gray[v]=k<0 or (k==0 and v.index%2==0)
    return {v for v in b.verts if gray[v]}
def cm(v): return max(.46,min(1.04,v))
def paint_part(o):
    b=bm_of(o); bmesh.ops.triangulate(b,faces=b.faces[:]); L3=b.faces.layers.int.new("lime"); L4=b.faces.layers.int.new("run")
    if o.name=="tee": isocut(b,L4,streak)
    if o.name in("cap","cap_brim","tee"): isocut(b,L3,lime)
    b.normal_update(); K=b.loops.layers.float_color.get("Col") or b.loops.layers.float_color.new("Col"); occ={}
    for v in b.verts:
        s=[v.normal.dot((e.other_vert(v).co-v.co).normalized()) for e in v.link_edges if (e.other_vert(v).co-v.co).length>1e-7]
        cv=sum(s)/len(s) if s else 0; hit=0
        for d in AOD:
            if d.dot(v.normal)<=.08: continue
            if ALL_.ray_cast(v.co+v.normal*.003,d,.11)[0] is not None: hit+=1
        occ[v]=(1-.45*max(0,cv)+.10*max(0,-cv))*(1-.42*hit/AOH)*(1-.12*max(0,-v.normal.z))*(.80+.20*min(1,(v.co.z-FOOT)/.25))
    cache={}; b.verts.index_update(); gr=weave(b) if o.name=="jeans" else ()
    for f in b.faces:
        lm,run=f[L3],f[L4]
        for l in f.loops:
            v=l.vert
            if lm: s,g=("paper",.98)
            elif run: s,g=("stone",.95)
            else:
                if v not in cache: cache[v]=pick(o,v.co,v.normal)
                s,g=cache[v]
                if v in gr and s=="navy": s="trim_charcoal"
            g=max(.50 if s=="navy" else 0,cm(g*occ[v])); c=swl(s); l[K]=(c[0]*g,c[1]*g,c[2]*g,1)
    put(o,b)
    o.data.materials.clear(); o.data.materials.append(VM)
def all_tree():
    vs=[];fs=[]
    for n,o in PARTS.items():
        k=len(vs); vs+=[v.co for v in o.data.vertices]; fs+=[[k+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
ALL_=all_tree(); AOD=dirs(40); AOH=20; FOOT=SOLE_BOT
VM=bpy.data.materials.get("vcol_flat") or bpy.data.materials.new("vcol_flat"); VM.use_nodes=True; nt=VM.node_tree; bs=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); vc=nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"; nt.links.new(vc.outputs["Color"],bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value=.9
for o in PARTS.values(): paint_part(o)
# ---- 5. one mesh
bm=bmesh.new()
for o in PARTS.values(): bm.from_mesh(o.data)
bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges[:])
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
for f in bm.faces: f.smooth=True
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
fm=bpy.data.meshes.new("Figure"); bm.to_mesh(fm); bm.free()
for o in list(PARTS.values()): bpy.data.objects.remove(o)
for n in ("lime","run","scalp"):
    if n in fm.attributes: fm.attributes.remove(fm.attributes[n])
fm.materials.append(VM); fm.color_attributes.active_color=fm.color_attributes["Col"]; fm.color_attributes.render_color_index=0
FIGURE=bpy.data.objects.new("Figure",fm); col.objects.link(FIGURE); print("figure",len(fm.polygons),"tris")
