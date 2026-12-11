# The shirt print (our own: a leaning lighthouse and a wreck at sunset) and the blackletter line under it.
TT=bvh(tee); pt_=cam_place(TT,TP)
Q=[V(q) for q in PRINT]   # TL TR BR BL in torso crop px
def qp(p):  # unit print space, y down
    x,y=p; return Q[0].lerp(Q[1],x).lerp(Q[3].lerp(Q[2],x),y)
PP=lambda polys:[[qp(p) for p in q] for q in polys]
def rag(y0,y1,seed,n=14,a=.018):
    R=random.Random(seed); top=[(i/n,y0+(R.uniform(-a,a) if 0<y0 else 0)) for i in range(n+1)]; R2=random.Random(seed+1); bot=[(i/n,y1+(R2.uniform(-a,a) if y1<1 else 0)) for i in range(n+1)]
    return [V(p) for p in top+bot[::-1]]
S_=9
decal("pr_base",PP([[V((0,0)),V((1,0)),V((1,1)),V((0,1))]]),pt_,"wall_mustard",.0015,S_)
HZ=.62   # the horizon
decal("pr_glow",PP([rag(.22,HZ,3)]),pt_,"brass",.0021,S_)
decal("pr_or",PP([rag(.42,HZ,5)]),pt_,"caramel",.0026,S_)
def disc(cx,cy,r,a0,a1,n): return [V((cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*.66*math.sin(a0+(a1-a0)*i/n))) for i in range(n+1)]
decal("pr_sun",PP([disc(.60,HZ+.02,.27,math.pi,2*math.pi,20)]),pt_,"red",.0031,S_)
decal("pr_bands",PP([[V((.30,y)),V((.90,y)),V((.90,y+h)),V((.30,y+h))] for y,h in ((.575,.016),(.535,.012),(.50,.008))]),pt_,"caramel",.0036,S_)
decal("pr_sea",PP([[V((0,HZ)),V((1,HZ)),V((1,1)),V((0,1))]]),pt_,"brick",.0036,S_)
decal("pr_deep",PP([rag(.82,1,9)]),pt_,"maroon",.0041,S_)
R=random.Random(12); ln=[]
for k in range(9):
    y=HZ+.03+k*.036; w=R.uniform(.08,.20)*(1-.05*k); x=.60+R.uniform(-.14,.14)-w/2; ln.append([V((x,y)),V((x+w*.5,y-.005)),V((x+w,y)),V((x+w*.5,y+.007))])
decal("pr_glint",PP(ln),pt_,"wall_mustard",.0047,S_)
def lean(p): return V((p[0]+(.80-p[1])*.10,p[1]))   # the lighthouse has sagged towards the sun
decal("pr_rock",PP([[V(q) for q in ((0,.80),(.05,.755),(.13,.765),(.20,.735),(.30,.745),(.36,.785),(.43,.80),(.46,.835),(.30,.85),(0,.86))]]),pt_,"black",.0051,S_)
decal("pr_tower",PP([[lean(q) for q in ((.13,.77),(.165,.33),(.265,.33),(.30,.77))],[lean(q) for q in ((.14,.335),(.14,.312),(.29,.312),(.29,.335))],[lean(q) for q in ((.165,.245),(.215,.195),(.265,.245))]]),pt_,"black",.0051,S_)
decal("pr_stripe",PP([[lean(q) for q in ((.1585,.41),(.1545,.47),(.2755,.47),(.2715,.41))],[lean(q) for q in ((.1485,.55),(.1435,.61),(.2865,.61),(.2815,.55))]]),pt_,"paper",.0059,S_)
decal("pr_lamp",PP([[lean(q) for q in ((.175,.25),(.175,.312),(.255,.312),(.255,.25))]]),pt_,"yellow",.0057,S_)
decal("pr_wreck",PP([[V(q) for q in ((.66,.655),(.69,.70),(.92,.675),(.97,.60),(.86,.632))],[V(q) for q in ((.80,.645),(.765,.50),(.780,.497),(.825,.64))],[V(q) for q in ((.742,.545),(.838,.515),(.840,.525),(.745,.555))]]),pt_,"black",.0051,S_)
def gull(x,y,s): return [V((x+a*s,y+b*s*.66)) for a,b in ((-1,-.25),(-.5,-.55),(0,0),(.5,-.55),(1,-.25),(.5,-.28),(0,.25),(-.5,-.28))]
decal("pr_gull",PP([gull(.52,.13,.075),gull(.74,.20,.055),gull(.83,.09,.045)]),pt_,"black",.0041,S_)
# SOOTY SHORES in blackletter strokes (a broad nib held at 40 degrees), swelling towards its middle
GL={"R":[[(.18,0),(.18,.9)],[(.02,.86),(.30,1.0),(.62,.82),(.55,.6),(.22,.5)],[(.30,.5),(.6,.14),(.78,.02)]],
"E":[[(.6,.9),(.32,1.0),(.14,.72),(.15,.26),(.36,.0),(.68,.14)],[(.16,.5),(.56,.56)]],
"S":[[(.68,.84),(.44,1.0),(.16,.8),(.3,.6),(.58,.42),(.64,.18),(.36,.0),(.06,.14)]],
"T":[[(-.04,.80),(.24,.96),(.50,.86),(.82,.98)],[(.40,.90),(.36,.5),(.38,.14),(.54,.0),(.74,.14)]],
"L":[[(.14,1.0),(.26,.88),(.22,.12),(.08,.0)],[(.14,.08),(.4,.1),(.68,.0),(.76,.2)]],
"Y":[[(.06,.96),(.2,.8),(.2,.5),(.42,.38),(.62,.5)],[(.64,1.0),(.62,.3),(.42,.02),(.14,.04)]],
"O":[[(.4,1.0),(.12,.72),(.12,.26),(.4,.0),(.68,.28),(.68,.74),(.4,1.0)]],
"U":[[(.06,.9),(.2,.98),(.2,.2),(.42,.0),(.64,.18)],[(.64,.98),(.64,.1),(.8,.02)]],
"H":[[(.06,.9),(.2,1.0),(.2,.0)],[(.2,.5),(.46,.66),(.66,.48),(.64,.14),(.48,-.08)]]," ":[]}
tx="SOOTY SHORES"; adv=[.42 if c==" " else .9 for c in tx]; tot=sum(adv); LX,LYb,LYt=LET["x"],LET["bot"],LET["top"]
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
decal("pr_txt",pol,pt_,"black",.0056,10,.005)
