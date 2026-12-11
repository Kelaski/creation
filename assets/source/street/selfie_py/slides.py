# The slides: a molded sole round each footprint, the strap over the instep, its lettering.
SF=bpy.data.fonts.load(FONTM); GZ=0.0
minz=min(v.co.z for v in skin.data.vertices); print("foot min z",minz); SOLE_TOP=minz+.004; SOLE_BOT=minz-.026
for s in "RL":
    ank=J["foot."+s][0]; toe=J["foot."+s][1]
    fv=[v.co for v in skin.data.vertices if v.co.z<.16 and ((v.co.x<.03)==(s=="R"))]
    lo=[p for p in fv if p.z<minz+.055]
    # foot axis by PCA of the footprint
    A=np.array([[p.x,p.y] for p in lo]); m=A.mean(0); w_,e_=np.linalg.eigh(np.cov((A-m).T)); f=V((*e_[:,1],0)); f=f if f.y<0 else -f; r=V((-f.y,f.x,0)); r=r if r.x>0 else -r   # r: to the viewer's right
    o0=V((m[0],m[1],0)); loc=lambda p:((p-o0).dot(r),(p-o0).dot(f),p.z)
    L=[loc(p) for p in lo]; f0,f1=min(q[1] for q in L),max(q[1] for q in L); FL=f1-f0; print(s,"foot length",FL,"dir",tuple(round(c,2) for c in f))
    # outline: widest reach per direction, smoothed
    cf=(f0+f1)/2; n=72; M_=41; ya,yb=f0-.010,f1+.013; xl=[];xr=[]
    for k in range(M_):
        y=f0+.004+(FL-.008)*k/(M_-1); q=[p[0] for p in L if abs(p[1]-y)<.016]; xl.append(min(q)-.008); xr.append(max(q)+.008)
    for k in range(int(M_*.80),M_):
        j_=int(M_*.80); xl[k]=min(xl[k],xl[j_]*.96+xr[j_]*.04); xr[k]=max(xr[k],xr[j_]*.96+xl[j_]*.04)
    for _ in range(10):
        for A_ in (xl,xr): A_[:]=[(A_[max(0,k-1)]+2*A_[k]+A_[min(M_-1,k+1)])/4 for k in range(M_)]
    def wid(A_,y):
        k=max(0,min(M_-1.001,(y-f0)/FL*(M_-1))); j=int(k); return A_[j]+(A_[j+1]-A_[j])*(k-j)
    pts=[]
    for i in range(n):
        a=2*math.pi*i/n; e=2/2.7; sg=lambda q:math.copysign(abs(q)**e,q); y=(ya+yb)/2+(yb-ya)/2*sg(math.sin(a)); c_=sg(math.cos(a)); lx,rx=wid(xl,y),wid(xr,y)
        pts.append(((lx+rx)/2+(rx-lx)/2*c_,y))
    cf=(ya+yb)/2
    W3=lambda x,y,z:o0+r*x+f*y+V((0,0,z))
    ring=lambda k,z:[W3(x*(1-k/.05),cf+(y-cf)*(1-k/.13),z) for x,y in pts]
    sb,st=SOLE_BOT,SOLE_TOP
    prof=[(.006,sb),(.001,sb+.004),(0,sb+.010),(.0012,sb+.0125),(0,sb+.015),(0,st+.002),(.002,st+.006),(.006,st+.005),(.010,st+.001),(.018,st-.001)]
    bm=loftbm([ring(k,z) for k,z in prof]); mk("sole"+s,bm,"trim_white")
    # strap
    FT=bvh(skin); va,vb=f0+FL*SL["v0"],f0+FL*SL["v1"]; NVs,NP=7,30; G=[]
    for j in range(NVs):
        y=va+(vb-va)*j/(NVs-1); xs=[q[0] for q in (loc(p) for p in fv) if abs(q[1]-y)<.014 and q[2]<.12]; xm=(min(xs)+max(xs))/2; cr=[p[0]+(q_[0]-p[0])*(y-p[1])/(q_[1]-p[1]) for p,q_ in zip(pts,pts[1:]+pts[:1]) if (p[1]-y)*(q_[1]-y)<0]; xo0,xo1=min(cr),max(cr)
        row=[]
        for i in range(NP+1):
            a=math.pi*i/NP; d=-r*math.cos(a)+V((0,0,math.sin(a))); c=W3(xm,y,SOLE_TOP+.004); o_=c+d*.2; h=FT.ray_cast(o_,-d)
            rr=(h[0]-c).length if h[0] else .03
            row.append([c,d,rr])
        for _ in range(4):
            q=[x[2] for x in row]
            for i in range(1,NP): row[i][2]=max(q[i]*.6,(q[i-1]+2*q[i]+q[i+1])/4)
        P=[c+d*(rr+.004) for c,d,rr in row]
        P[0]=W3(xo0,y,SOLE_BOT+.010); P[-1]=W3(xo1,y,SOLE_BOT+.010); P[1]=W3(xo0,y,SOLE_TOP+.002); P[-2]=W3(xo1,y,SOLE_TOP+.002); 
        for e_,s_ in ((1,1),(NP-1,-1)):
            for k in range(1,4): P[e_+s_*k]=P[e_+s_*k].lerp(P[e_].lerp(P[e_+s_*5],(k/5)),.75)
        G.append(P)
    for _ in range(3):
        Q=[[p.copy() for p in R_] for R_ in G]
        for j in range(NVs):
            for i in range(2,NP-1):
                a=Q[j][i-1]+Q[j][i+1]+(Q[max(0,j-1)][i]+Q[min(NVs-1,j+1)][i]); G[j][i]=Q[j][i]*.5+a*.125
    bm=bmesh.new(); vi=[[None]*(NP+1) for _ in range(NVs)]; vo=[[None]*(NP+1) for _ in range(NVs)]
    def nrm(j,i):
        a=G[min(NVs-1,j+1)][i]-G[max(0,j-1)][i]; b=G[j][min(NP,i+1)]-G[j][max(0,i-1)]; k=a.cross(b).normalized(); c=W3(0,va,SOLE_TOP); return k if k.dot(G[j][i]-c)>0 else -k
    OUTR=[[G[j][i]+nrm(j,i)*.0055 for i in range(NP+1)] for j in range(NVs)]
    for j in range(NVs):
        for i in range(NP+1): vi[j][i]=bm.verts.new(G[j][i]); vo[j][i]=bm.verts.new(OUTR[j][i])
    for j in range(NVs-1):
        for i in range(NP):
            bm.faces.new((vi[j][i],vi[j][i+1],vi[j+1][i+1],vi[j+1][i])); bm.faces.new((vo[j][i],vo[j][i+1],vo[j+1][i+1],vo[j+1][i]))
    for j in (0,NVs-1):
        for i in range(NP): bm.faces.new((vi[j][i],vi[j][i+1],vo[j][i+1],vo[j][i]))
    for i in (0,NP):
        for j in range(NVs-1): bm.faces.new((vi[j][i],vi[j+1][i],vo[j+1][i],vo[j][i]))
    strap=mk("strap"+s,bm,"trim_white"); 
    arc=[0]; jm=NVs//2
    for i in range(NP): arc.append(arc[-1]+(OUTR[jm][i+1]-OUTR[jm][i]).length)
    sv_=BVHTree.FromPolygons([v.co for v in strap.data.vertices],[p.vertices[:] for p in strap.data.polygons])
    def pls(p):   # x: metres along the strap from its middle to the viewer's right; y: metres towards the ankle
        a=p[0]+arc[-1]*SL["mid"+s]; i=max(0,min(NP-1,next((k for k in range(NP) if arc[k+1]>=a),NP-1))); t=(a-arc[i])/(arc[i+1]-arc[i]); jf=(.5-p[1]/(vb-va))*(NVs-1); jf=max(0,min(NVs-1.001,jf)); j=int(jf); u=jf-j
        g=lambda jj:OUTR[jj][i].lerp(OUTR[jj][i+1],t)
        q=g(j).lerp(g(j+1),u); n_=(OUTR[j+1][i]-OUTR[j][i]).cross(OUTR[j][i+1]-OUTR[j][i]).normalized(); c=W3(0,(va+vb)/2,SOLE_TOP); n_=n_ if n_.dot(q-c)>0 else -n_
        return q,n_
    wT,hT=SL["tw"],SL["th"]
    T1=textpolys("CLUNKER",SF,extrude=0); decal("sl_a"+s,[[V(((p.x-.5)*wT,SL["ty"]+p.y*hT)) for p in q] for q in T1],pls,"black",.0009,.012,.0012)
    decal("sl_line"+s,[[V((-wT*.52,SL["ty"]-.0045)),V((wT*.52,SL["ty"]-.0045)),V((wT*.52,SL["ty"]-.0030)),V((-wT*.52,SL["ty"]-.0030))]],pls,"black",.0009,.012,.0012)
    T2=textpolys("404",SF); decal("sl_b"+s,[[V(((p.x-.5)*wT*.80,SL["ty"]-.0085-SL["nh"]+p.y*SL["nh"])) for p in q] for q in T2],pls,"black",.0009,.012,.0012)
