# The shirt print (a graffiti wall with a lamp post) and the blackletter line under it.
TT=bvh(tee); pt_=cam_place(TT,TP)
Q=[V(q) for q in PRINT]   # TL TR BR BL in torso crop px
def qp(p):  # unit print space, y down
    x,y=p; return Q[0].lerp(Q[1],x).lerp(Q[3].lerp(Q[2],x),y)
PP=lambda polys:[[qp(p) for p in q] for q in polys]
def rag(y0,y1,seed,n=14,a=.018):
    R=random.Random(seed); top=[(i/n,y0+(R.uniform(-a,a) if 0<y0 else 0)) for i in range(n+1)]; R2=random.Random(seed+1); bot=[(i/n,y1+(R2.uniform(-a,a) if y1<1 else 0)) for i in range(n+1)]
    return [V(p) for p in top+bot[::-1]]
S_=16
decal("pr_base",PP([[V((0,0)),V((1,0)),V((1,1)),V((0,1))]]),pt_,"wall_mustard",.0008,S_)
decal("pr_glow",PP([rag(.28,.42,3)]),pt_,"brass",.0014,S_)
decal("pr_or",PP([rag(.38,.60,5)]),pt_,"caramel",.0019,S_)
decal("pr_gr",PP([rag(.72,1,7)]),pt_,"brick",.0024,S_)
decal("pr_pk",PP([rag(.90,1,9)]),pt_,"wall_terracotta",.0029,S_)
R=random.Random(12); ln=[]
for k in range(6): y=.05+k*.048; x=R.uniform(0,.5); ln.append([V((x,y)),V((x+R.uniform(.2,.45),y+.004)),V((x+R.uniform(.2,.45),y+.011)),V((x,y+.009))])
decal("pr_brick",PP(ln),pt_,"wood_lt",.0013,S_)
def blob(cx,cy,w,h,seed,n=12):
    R=random.Random(seed); return [V((cx+w*math.cos(2*math.pi*i/n)*R.uniform(.82,1.1),cy+h*math.sin(2*math.pi*i/n)*R.uniform(.82,1.1))) for i in range(n)]
g=[(.07,.60,.075,.045),(.19,.615,.06,.05),(.31,.60,.065,.048),(.43,.62,.055,.045),(.69,.59,.065,.055),(.81,.61,.07,.06),(.93,.585,.06,.055)]
decal("pr_gfk",PP([blob(x,y,w*1.25,h*1.3,i) for i,(x,y,w,h) in enumerate(g)]),pt_,"black",.0026,S_)
decal("pr_gfb",PP([blob(x,y,w*.82,h*.8,i) for i,(x,y,w,h) in enumerate(g)]),pt_,"wall_sky",.0034,S_)
decal("pr_gfh",PP([blob(x-.01,y,w*.28,h*.42,i+20,7) for i,(x,y,w,h) in enumerate(g)]),pt_,"black",.0040,S_)
decal("pr_spk",PP([blob(.34,.82,.06,.018,40,8),blob(.12,.76,.05,.010,41,8),blob(.82,.75,.06,.012,42,8)]),pt_,"sky",.0034,S_)
decal("pr_rub",PP([blob(.1+.16*k,.715+.02*(k%2),.05,.012,50+k,7) for k in range(6)]),pt_,"wood_dk",.0032,S_)
decal("pr_pole",PP([[V((.553,.30)),V((.588,.30)),V((.596,.93)),V((.552,.93))],[V((.535,.275)),V((.605,.275)),V((.595,.335)),V((.548,.335))]]),pt_,"maroon",.0044,S_)
decal("pr_globe",PP([blob(.565,.21,.135,.078,60,14)]),pt_,"paper",.0044,S_)
scr=[]
R=random.Random(5)
for k in range(9):
    a=R.uniform(0,6.28); x,y=.565+.07*math.cos(a),.19+.045*math.sin(a); b=a+R.uniform(1.6,3.2); x2,y2=.565+.12*math.cos(b),.185+.07*math.sin(b); d=V((y-y2,x2-x)).normalized()*.011; d.y*=.6
    scr.append([V((x,y))+d,V((x2,y2))+d*.5,V((x2,y2))-d*.5,V((x,y))-d])
decal("pr_scr",PP(scr+[blob(.50,.145,.05,.02,61,8),blob(.64,.15,.05,.022,62,8)]),pt_,"black",.0050,S_)
# RESTLESS YOUTH in blackletter strokes (a broad nib held at 40 degrees), swelling towards its middle
GL={"R":[[(.18,0),(.18,.9)],[(.02,.86),(.30,1.0),(.62,.82),(.55,.6),(.22,.5)],[(.30,.5),(.6,.14),(.78,.02)]],
"E":[[(.6,.9),(.32,1.0),(.14,.72),(.15,.26),(.36,.0),(.68,.14)],[(.16,.5),(.56,.56)]],
"S":[[(.68,.84),(.44,1.0),(.16,.8),(.3,.6),(.58,.42),(.64,.18),(.36,.0),(.06,.14)]],
"T":[[(-.04,.80),(.24,.96),(.50,.86),(.82,.98)],[(.40,.90),(.36,.5),(.38,.14),(.54,.0),(.74,.14)]],
"L":[[(.14,1.0),(.26,.88),(.22,.12),(.08,.0)],[(.14,.08),(.4,.1),(.68,.0),(.76,.2)]],
"Y":[[(.06,.96),(.2,.8),(.2,.5),(.42,.38),(.62,.5)],[(.64,1.0),(.62,.3),(.42,.02),(.14,.04)]],
"O":[[(.4,1.0),(.12,.72),(.12,.26),(.4,.0),(.68,.28),(.68,.74),(.4,1.0)]],
"U":[[(.06,.9),(.2,.98),(.2,.2),(.42,.0),(.64,.18)],[(.64,.98),(.64,.1),(.8,.02)]],
"H":[[(.06,.9),(.2,1.0),(.2,.0)],[(.2,.5),(.46,.66),(.66,.48),(.64,.14),(.48,-.08)]]," ":[]}
tx="RESTLESS YOUTH"; adv=[.42 if c==" " else .9 for c in tx]; tot=sum(adv); LX,LYb,LYt=LET["x"],LET["bot"],LET["top"]
def warp(u,v):
    e=max(0,math.sin(math.pi*u))**.8; b=LYb[0]*(1-u)+LYb[2]*u; b+=(LYb[1]-(LYb[0]+LYb[2])/2)*e; t=LYt[0]*(1-u)+LYt[2]*u; t+=(LYt[1]-(LYt[0]+LYt[2])/2)*e
    return V((LX[0]+(LX[1]-LX[0])*u,b+(t-b)*v))
pol=[]; x=0
for ch,a in zip(tx,adv):
    for st in GL[ch]:
        for p,q in zip(st,st[1:]):
            n_=V((math.cos(math.radians(40)),math.sin(math.radians(40))))*.122; n_.y*=.8
            c=[V(p)+n_,V(q)+n_,V(q)-n_,V(p)-n_]
            pol.append([warp((x+k.x)/tot,k.y) for k in c])
    x+=a
decal("pr_txt",pol,pt_,"black",.0042,10,.005)
