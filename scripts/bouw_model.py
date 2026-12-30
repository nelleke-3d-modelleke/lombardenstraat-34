"""Lombardenstraat 34, vroeger Parade 6, Bergen op Zoom (ambtswoning van de directeur van het postkantoor, later woningbureau, nu winkel) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm, x = oost, y = noord, z = 0 = straat (zie lokaal/plek.json).
Getekend in gevelassen (m): x langs de Lombardenstraat vanaf de (afgeschuinde) hoek naar rechts, y langs het Zuivelplein naar achteren, z omhoog.
Twee standen: groep B = nu (makelaarsfoto's, kort voor de winkel van 2025), groep C = rond 1975 (vier foto's West-Brabants Archief).
Herkomst van de maten: [F] twee foto's van nu en een uit 1974 samen teruggerekend (ca. 5 cm), [L] laserhoogte, [B] BAG-omtrek, [O] luchtfoto, [T] bouwtekening uit 1924 (bouwdossier NL-0748-00061785), [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Lombardenstraat_34'
for f_ in('gereedschap','bekleding','vrij','hulp'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok
from scipy import ndimage
uu=shapely.union_all; sbox=shapely.box; tl=shapely.affinity.translate; LS=shapely.LineString; R_=random.Random(1924)
G1,G2,G3,G4,G5,G6,G9='1 Gevel Lombardenstraat','2 Hoekgevel','3 Gevel Zuivelplein','4 Dak','5 Zijkant en achterkant','6 Binnen (donkere vulling)','9 Straat'
GB,GC='B Nu','C Rond 1975'
TINT['bak']=TINT['bk2']=TINT['kop']=['lbak0','lbak1','lbak2']; TINT['pan']=['lpan0','lpan1','lpan2']; STEEN.update(pbak=STEEN['bak'],pbk2=STEEN['bk2'],pkop=STEEN['kop']); FASE.update(pbak=FASE['bak'],pbk2=FASE['bk2'],pkop=FASE['kop']); TINT['pbak']=TINT['pbk2']=TINT['pkop']=['lplint0','lplint1','lplint2']; PLR=[(a,b,'p'+k) for a,b,k in RB('bak')]; WIT='kozcreme'; BET='betonl'
# ================================================================ assen en verzamelaars
EX,EY=np.array([.8037,-.5950]),np.array([.5950,.8037]); C0=np.array([-9.068,-.046])-1.482*EX
MW=App.Matrix(EX[0],EY[0],0,C0[0]*1000, EX[1],EY[1],0,C0[1]*1000, 0,0,1,0, 0,0,0,1)
loc=lambda P:shapely.transform(P,lambda a:C0+a[:,:1]*EX+a[:,1:]*EY)
class Vak:
    """verzamelt onderdelen (in gevelassen) per naam en zet ze als een object op hun plaats"""
    def __init__(s,g,pre): s.g,s.d,s.t,s.p=g,{},{},pre
    def __call__(s,nm,kl,*q): s.d.setdefault((nm,kl),[]).extend(x for l in q for x in(l if isinstance(l,(list,tuple)) else [l]))
    def m(s,nm,kl,T): s.t.setdefault((nm,kl),[]).append(np.asarray(T,float).reshape(-1,3,3))
    def klaar(s):
        n_=lambda n,k:s.p+n if s.p+n not in OB else s.p+n+' ('+k+')'
        for (n,k),l in s.d.items(): zet(n_(n,k),_tr(comp(l),MW),s.g,k)
        for (n,k),l in s.t.items(): mesh(n_(n,k),zetm(np.concatenate(l),nm4(MW)),s.g,k)
class Vlak:
    """een gevelvlak van A naar B (van buiten gezien van links naar rechts); tekent lokaal: x rechts, -y naar buiten (mm)"""
    def __init__(s,S,A=None,B=None,M=None): s.S=S; s.M=M if M is not None else vlak(A,B)[0]; s.L=math.dist(A,B)*1000 if A else 0; s.N=nm4(s.M)
    def __call__(s,nm,kl,*q): s.S(nm,kl,*[_tr(x,s.M) for l in q for x in(l if isinstance(l,(list,tuple)) else [l])])
    def m(s,nm,kl,T): s.S.m(nm,kl,zetm(np.asarray(T,float).reshape(-1,3,3),s.N))
    def steen(s,P,g=None,d=0.):
        for q,l in((P.intersection(sbox(-1e6,480,1e6,1e6)),RB('bak')),(P.intersection(sbox(-1e6,-1e6,1e6,480)),PLR)):      # donkerder steen onder de plintband [F]
            if q.area>1: bekleed(assen(MW*s.M*schuif(0,d,0)),q.buffer(0),l,g or s.S.g)
    def bij(s,S): return Vlak(S,M=s.M)
L1=Vak(G1,'Lombardenstraat - '); K1=Vak(G2,'Hoek - '); Z1=Vak(G3,'Zuivelplein - '); D1=Vak(G4,'Dak - '); A1=Vak(G5,'Achter - '); I1=Vak(G6,'Binnen - '); B1=Vak(GB,'Nu - '); C1=Vak(GC,'1975 - ')
ring=lambda P,b:P.difference(P.buffer(-b,join_style=2)); B=lambda a,b,c,d:sbox(a*1000,b*1000,c*1000,d*1000); M3=lambda *a:[v*1000 for v in a]
def pm(polys,y0,y1):
    """veelhoeken (x,z) als plat blokje van y0 (voor) tot y1, als driehoeken"""
    t=[]
    for P in polys:
        for g in getattr(P,'geoms',[P]):
            if g.geom_type!='Polygon' or g.area<20: continue
            for d in shapely.constrained_delaunay_triangles(g).geoms: c=list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; t.append([(x,y0,z) for x,z in c])
            for r in[g.exterior]+list(g.interiors):
                c=list((shapely.LinearRing(r.coords[::-1]) if r.is_ccw!=(r is g.exterior) else r).coords)
                for (a,b),(e,f) in zip(c,c[1:]): t+=[[(a,y0,b),(a,y1,b),(e,y1,f)],[(a,y0,b),(e,y1,f),(e,y0,f)]]
    return np.array(t,float).reshape(-1,3,3)
def letters(t,x,z,h,br=1.): return tekst(t,x,z,h)
rond=lambda P,r,n=8:veeg(np.array(P,float),ROND(r,n))
# ================================================================ omtrek [B] en hoogten [F, L]
KX,KY=(1.482,0.),(.047,1.525); YP,XR=9.385,14.07; ZW=(.287,YP); YA=9.67; XA=8.02
FL,FK,FZ=Vlak(L1,(0,0),(XR,0)),Vlak(K1,KY,KX),Vlak(Z1,ZW,(0,0)); LZ=FZ.L; zx=lambda s:LZ-s*1000; LK=FK.L
PL,TG,DG,TV,DV=(480,600),(2840,3020),(2200,2270),(6000,6190),(5470,5540)      # plint, tegelband en smalle band begane grond, idem verdieping
GH=(660,2985); VH=(4080,6120); GOOT=(6780,7010)
# ================================================================ bouwstenen
def lood(F,R,nm,d):
    """glas-in-lood: groen veld met boog, bloem op een steel, blauwe randstroken en onderband [F, detailfoto van binnenuit; vereenvoudigd]"""
    x0,z0,x1,z1=R.bounds; w,h=x1-x0,z1-z0; n=max(1,round(w/430)); F.m(nm+' - glas-in-lood','ruitlicht',pm([R],d,d+5)); q=[]; bl=[];ro=[];hb=[]
    ln=lambda a,b,c,e:LS([(a,b),(c,e)]).buffer(4,cap_style=2)
    for i in range(n):
        a,b=x0+w*i/n,x0+w*(i+1)/n; g=b-a; m=(a+b)/2; rs=g*.17; r=(g-2*rs)/2; zt=z0+h*.60; rh=h*.27
        q+=[ln(a,z0,a,z1),ln(a+rs,z0,a+rs,z1),ln(b-rs,z0,b-rs,z1),ln(m-g*.045,z0+h*.16,m-g*.045,z1),ln(m+g*.045,z0+h*.16,m+g*.045,z1),LS([(m+r*math.cos(c),zt+rh*math.sin(c)) for c in np.linspace(0,math.pi,15)]).buffer(4,cap_style=2)]
        hb+=[sbox(a+6,z0+h*k,a+rs-4,z0+h*l) for k,l in((.42,.66),)]+[sbox(b-rs+4,z0+h*k,b-6,z0+h*l) for k,l in((.42,.66),)]+[sbox(m-g*.04,z0+h*k,m+g*.04,z0+h*l) for k,l in((.17,.42),(.68,.98))]
        bl+=[RT_(m,z0+h*.55,g*.085,h*.11),sbox(m-g*.07,z0+h*.41,m+g*.07,z0+h*.445),sbox(m-g*.07,z0+h*.37,m+g*.07,z0+h*.395)]+[RT_(a+g*(k+.5)/7,z0+h*.12,g*.055,h*.035) for k in range(7)]+[sbox(c+g*k,z0+h*.17,c+g*(k+.025),z0+h*.36) for c in(a+.02*g,b-rs+.02*g) for k in(.01,.055,.1)]
        ro+=[Polygon([(m-g*.05,z0+h*.60),(m,z0+h*.70),(m+g*.05,z0+h*.60),(m,z0+h*.63)])]+[RT_(c,z0+h*.39,g*.05,h*.022) for c in(a+rs/2,b-rs/2)]
    q+=[ln(x0,z0+h*k,x1,z0+h*k) for k in(.08,.16,.36,.60,.88)]
    for k_,c_,o in(('blauw','ruitlichtblauw',hb),('bloemen','ruitmotief',bl),('rood','ruitrood',ro)): F.m(nm+' - glas-in-lood '+k_,c_,pm([b.intersection(R) for b in o],d-2-(k_!='blauw')*1.5,d+3))
    F.m(nm+' - lood','loodgrijs',pm([uu(q).intersection(R)],d-6,d+3))
def raam(F,x0,x1,z0,z1,zk=None,xs=None,d=90,kz=68,lo=True,nm='ramen',deur=False,mid=0,kl=WIT):
    """kozijn met bovenlicht (glas-in-lood) boven kalf zk, stijlen op xs"""
    K=sbox(x0,z0,x1,z1); F(nm+' - kozijn',kl,pp(ring(K,kz),d,d+110)); e=[x0+kz-34]+[x for x in(xs or[])]+[x1-kz+34]; vk=[(z0+kz-34,z1-kz+34)] if zk is None else [(z0+kz-34,zk),(zk,z1-kz+34)]
    if zk is not None: F(nm+' - kalf',kl,box(x0+kz-5,x1-kz+5,d-22,d+100,zk-46,zk+46))
    for x in xs or[]: F(nm+' - stijl',kl,box(x-38,x+38,d-8,d+100,z0+kz-5,z1-kz+5))
    for j,(a,b) in enumerate(vk):
        for u,v in zip(e,e[1:]):
            R=sbox(u+34,a+(34 if j==0 else 46),v-34,b-(34 if j==len(vk)-1 else 46))
            for R in([R] if not(deur and j==0) else [sbox(R.bounds[0],R.bounds[1],(u+v)/2-3,R.bounds[3]),sbox((u+v)/2+3,R.bounds[1],R.bounds[2],R.bounds[3])]):
                b_=95 if deur and j==0 else 46; G=R.buffer(-b_,join_style=2)
                if deur and j==0: G=G.intersection(sbox(-1e6,R.bounds[1]+430,1e6,1e6)); F(nm+' - paneel',kl,pp(ring(sbox(R.bounds[0]+80,R.bounds[1]+110,R.bounds[2]-80,R.bounds[1]+370),26),d+8,d+24))
                F(nm+' - vleugels',kl,pp(R.difference(G),d+20,d+74)); T=j==1 and lo
                if T: lood(F,G,nm,d+44)
                else: F(nm+' - glas','glas',pp(G,d+48,d+54))
def dorpel(F,x0,x1,z,kl=BET,uit=85): F('raamdorpels',kl,profiel([(-uit,z-88),(-uit,z-22),(100,z+4),(100,z-100),(-uit+18,z-100)],x0-75,x1+75))
def kap(F,x0,x1,z1,h=370,oor=285):
    """betonnen latei: brede plaat met oren, uitspringende bovenlijst en verdiept middenveld"""
    P=sbox(x0-oor,z1+18,x1+oor,z1+h).union(sbox(x0-oor,z1-30,x0-6,z1+30)).union(sbox(x1+6,z1-30,x1+oor,z1+30)); Q=sbox(x0-35,z1+18,x1+35,z1+h-135)
    F('lateien',BET,pp(P.difference(Q),-52,100),pp(Q,-26,100),box(x0-oor-22,x1+oor+22,-86,40,z1+h-72,z1+h)); return P
RT_=lambda x,z,w,h:Polygon([(x-w,z),(x,z-h),(x+w,z),(x,z+h)])
def rijtegel(x0,x1,z0,z1,soort,stap=None):
    """tegelpatroon in een laag: R = rij ruitjes, M = ruit met aan weerszijden twee streepjes (tegelwand bij de voordeur, foto 1975)"""
    if soort=='B':
        h=z1-z0; n=max(1,round((x1-x0)/(2*h))); b=(x1-x0)/n; c=(z0+z1)/2
        return sum([[RT_(x0+(i+.5)*b,c,h*.40,h*.42),sbox(x0+i*b-(0 if i else 0)+1,z0+1,x0+i*b+b*.24,z1-1),sbox(x0+(i+1)*b-b*.24,z0+1,x0+(i+1)*b-1,z1-1)] for i in range(n)],[])
    b=stap or (56 if soort=='R' else 118); n=max(1,round((x1-x0)/b)); b=(x1-x0)/n; c=(z0+z1)/2; h=(z1-z0)/2-5; q=[]
    for i in range(n):
        m=x0+(i+.5)*b
        if soort=='R': q.append(RT_(m,c,min(b/2-3,h*1.05),h))
        else: w=min(h,b*.27); q+=[RT_(m,c,w,h),sbox(m-b/2+1.5,c-h,m-b/2+b*.12,c+h),sbox(m+b/2-b*.12,c-h,m+b/2-1.5,c+h)]
    return q
def tegels(F,x0,x1,z0,z1,nm='tegelbanden'):
    """gevelband van drie lagen: ruitjes, grote ruiten met streepjes, ruitjes [F 1974]"""
    if x1-x0<40: return
    h=z1-z0; a,b=z0+h*.27,z1-h*.27; F(nm+' - grond','tegellicht',box(x0,x1,-12,40,z0,a-4),box(x0,x1,-12,40,a+4,b-4),box(x0,x1,-12,40,b+4,z1)); F.m(nm+' - patroon','tegeldonker',pm(rijtegel(x0,x1,z0,a-4,'R')+rijtegel(x0,x1,a+4,b-4,'B')+rijtegel(x0,x1,b+4,z1,'R'),-15,-10))
def fries(F,a,b):
    """tegelfries met lijst onder de goot, tussen de klossen door [F 1974; maten geschat]"""
    F('fries onder de goot - lijst',BET,profiel([(-55,6470),(-55,6440),(0,6395),(20,6395),(20,6470)],a,b)); F('fries onder de goot - grond','tegellicht',box(a,b,-14,40,6470,6530)); F('fries onder de goot - donkere lagen','tegeldonker',box(a,b,-24,40,6535,6595),box(a,b,-14,40,6660,6780)); F('fries onder de goot - bovenlaag','tegellicht',box(a,b,-14,40,6600,6655))
    F.m('fries onder de goot - patroon','tegeldonker',pm(rijtegel(a,b,6470,6530,'R'),-17,-12)); F.m('fries onder de goot - patroon','tegeldonker',pm(rijtegel(a,b,6600,6655,'M'),-17,-12)); F.m('fries onder de goot - lichte ruitjes','tegellicht',pm(rijtegel(a,b,6535,6595,'R',118),-27,-22))
def banden(F,a,b,open_,lagen):
    """tegelbanden en smalle banden van a tot b, onderbroken bij de openingen (x0,x1,z0,z1)"""
    for z0,z1,br in lagen:
        g=[(max(a,o[0]),min(b,o[1])) for o in sorted(open_) if o[2]<z1 and o[3]>z0 and o[1]>a and o[0]<b]; e=[a]+sum([list(q) for q in g],[])+[b]
        for u,v in zip(e[::2],e[1::2]):
            if v-u<30: continue
            if br: tegels(F,u,v,z0,z1)
            else: F('smalle banden','witsteen',box(u,v,-12,40,z0,z1))
def staafprofiel(F,xs,z0,z1):
    """hoekprofielen van ronde baksteen, laag voor laag met voegen (alleen de voorste helft)"""
    F('hoekprofielen - voeg','voeg',*[Part.makeCylinder(42,z1-z0,V(x,-4,z0)) for x in xs]); h=np.pi*(np.arange(9)/8+1)
    for i,x in enumerate(xs):
        for k,z in enumerate(np.arange(z0,z1-30,62.)):
            a,b=z+5,min(z+57,z1); q=[(x+48*math.cos(c),-4+48*math.sin(c)) for c in h]
            T=[w for u,v in zip(q,q[1:]) for w in(((*u,a),(*v,a),(*v,b)),((*u,a),(*v,b),(*u,b)),((x,-4,b),(*u,b),(*v,b)),((x,-4,a),(*v,a),(*u,a)))]; F.m('hoekprofielen van ronde steen','lbak%d'%((k*7+i*3)%3),T)
def pijp(F,x,z0,z1,r=48,d=95,nm='regenpijpen'):
    F(nm,'pijpgrijs',Part.makeCylinder(r,z1-z0,V(x,-d,z0)),*[box(x-r-9,x+r+9,-d-r-9,0,z,z+38) for z in np.arange(z0+350,z1,1500)])
def plint(F,a,b):
    """rollaag van crème steen met schuine bovenkant onder de ramen [F]"""
    F('plintband','witsteen',profiel([(-38,PL[0]),(-38,PL[1]-45),(0,PL[1]),(30,PL[1]),(30,PL[0])],a,b)); F('plintband - voegen','voeg',*[profiel([(-40,PL[0]),(-40,PL[1]-44),(-1,PL[1]+2),(5,PL[1]-20),(-20,PL[0])],x-2.5,x+2.5) for x in np.arange(a+62,b-10,62)])
def console(F,x,z1,uit,h,b=210,kl=BET,nm='balkonconsoles'):
    """betonnen console: twee golven met een neusje ertussen en een hangende krul tegen de muur [F, detailfoto's 2025]"""
    q=[(0,z1),(-uit,z1),(-uit,z1-h*.07)]+[(-uit*(1-u),z1-h*v) for u,v in((.03,.15),(.08,.23),(.15,.30),(.24,.355),(.34,.385),(.43,.39),(.44,.335),(.53,.345),(.62,.385),(.70,.45),(.765,.53),(.81,.62),(.835,.72),(.84,.83),(.815,.87),(.805,.92),(.825,.97),(.86,1.),(1.,1.))]
    F(nm,kl,profiel(q,x-b/2,x+b/2))
def balustrade(S,P,z0,z1,nm,vast=(0,-1)):
    """hek van tegelstijlen met tussenblokken langs de open lijn P (gevelassen, m), hoekposten en handregel"""
    for i,(a,b) in enumerate(zip(P,P[1:])):
        F=Vlak(S,a,b); L=F.L; n=max(2,round((L-160)/255)); st=(L-160)/n; zm=(z0+60+z1-95)/2
        F(nm+' - handregel',BET,box(-60,L+60,-70,110,z1-95+i%2,z1-1.5*(i%2))); F(nm+' - voetregel',BET,box(-20,L+20,-30,70,z0,z0+60-1.5*(i%2))); sch=[0<j<len(P)-1 and np.dot(*[(lambda d:d/np.linalg.norm(d))(np.subtract(P[j+q],P[j+q-1])) for q in(0,1)])>.5 for j in(i,i+1)]; [F(nm+' - hoekposten',BET,box(x-75,x+75,-55,95,z0,z1-60)) for x,v in((0,sch[0]),(L,sch[1])) if not v]
        if sch[1]:      # stompe hoek of midden van een lang stuk: een stijl, in de bissectrice
            g_=lambda d:d/np.linalg.norm(d); d=g_(g_(np.subtract(b,a))+g_(np.subtract(P[i+2],b)))/2; Vlak(S,tuple(b-d),tuple(b+d))(nm+' - hoekposten',BET,box(425,575,-58,95,z0,z1-60))
        lg=(z1-95-z0-60)/11; tk=[]
        for k in range(n):
            m=80+(k+.5)*st; F(nm+' - stijlen','tegellicht',box(m-62,m+62,-22,62,z0+60,z1-95))
            if k<n-1:
                F(nm+' - tussenblokken','tegellicht',box(m+62,m+st-62,-4,44,zm-lg*.55,zm+lg*.55)); t=rijtegel(m+62,m+st-62,zm-lg*.5,zm+lg*.5,'B'); F.m(nm+' - patroon','tegeldonker',np.concatenate([pm(t,-8,-3),pm(t,43,48)]))
            for j in range(0,11,2): tk+=[(z0+60+j*lg+2,z0+60+(j+1)*lg-2)]
            tk=tk[-6:]; ml=(z0+60+5*lg+1,z0+60+6*lg-1); q=sum([rijtegel(m-60,m+60,a_,b_,'R',40) for a_,b_ in tk],[])+rijtegel(m-61,m+61,*ml,'B')      # middelste laag: doorlopende band met grote ruiten en donkere tegels [F, waarneming]
            F.m(nm+' - patroon','tegeldonker',np.concatenate([pm(q,-26,-21),pm(q,61,66)]))      # binnenzijde gelijk aan buitenzijde (waarneming ter plaatse)
            q=sum([rijtegel(-20,60,a_,b_,'R',40) for a_,b_ in tk],[])+rijtegel(-20,60,*ml,'B'); qm=[shapely.affinity.scale(g,-1,1,origin=(0,0)) for g in q]
            for D_,q_ in((App.Matrix(0,-1,0,m+62,1,0,0,0,0,0,1,0,0,0,0,1),q),(App.Matrix(0,1,0,m-62,-1,0,0,0,0,0,1,0,0,0,0,1),qm)): Vlak(S,M=F.M*D_).m(nm+' - patroon','tegeldonker',pm(q_,-4,1))
            for j in range(1,11): F(nm+' - voegen','voeg',box(m-63,m+63,-23,63,z0+60+j*lg-1.5,z0+60+j*lg+1.5))
def gevelmuur(F,P,open_,weg=(),dik=300): F('muur (voegkleur)','voeg',pp(P.difference(uu([sbox(*o) for o in open_])),0,dik)); F.steen(P.difference(uu([sbox(*o) for o in open_]+list(weg))))
def blok(a,b,z0,z1):
    q=[]
    for i in range(int((z1-z0)/60)): w=230 if i%2 else 118; z=z0+i*60; q+=[sbox(a-w,z,a,z+60),sbox(b,z,b+w,z+60)]
    return [uu(q).buffer(0)]
def plaat(pts,z0,z1): return prisma([mm(p) for p in pts],z0,z1)
# ================================================================ 1. gevel Lombardenstraat [F]
F=FL; g1=(2800,4780); v1=(3290,4340); g2=(10290,11420); g3=(11900,13030); v2=(10310,11370); PO=(7050,8720); ER=(6650,9180)
og=[(g1[0],GH[0],g1[1],GH[1]),(g2[0],GH[0],g2[1],GH[1]),(v1[0],VH[0],v1[1],VH[1]),(v2[0],VH[0],v2[1],VH[1]),(PO[0],0,PO[1],2900),(ER[0]+90,4200,ER[1]-90,6050)]; o3=(g3[0],GH[0],g3[1],GH[1])
P=sbox(1482,-300,XR*1000,6900); rand=[sbox(1482,a,XR*1000,b) for a,b in(PL,TG,DG,TV,DV)]
lat_=[kap(F,*g1,GH[1]),kap(F,*g2,GH[1]),kap(F,*v1,VH[1]),kap(F,*v2,VH[1])]
kap(FL.bij(B1),*g3,GH[1])
quo=blok(*PO,0,2900); Q3=sbox(g3[0]-320,GH[0]-110,g3[1]+320,GH[1]+380)
F('muur (voegkleur)','voeg',pp(P.difference(uu([sbox(*o) for o in og+[o3]]+[sbox(PO[0]-110,-10,PO[1]+110,2900)])),0,300)); weg=[sbox(*o) for o in og]+rand+quo
KQ=sbox(9500,-300,XR*1000,4080); F.steen(P.difference(uu(weg+[KQ])))      # KQ: muurvak achter de regenpijp; het raam rechts was er in 1975 nog niet, dus per stand een eigen metselwerk zonder naad
F.bij(B1).steen(KQ.difference(uu(weg+[sbox(*o3)])),GB); VLK.pop()
FC=F.bij(C1); FC('gevel - dichte muur','voeg',pp(sbox(*o3),0,300)); FC.steen(KQ.difference(uu(weg)),GC)
sp=[(o[0],o[2],o[1],o[3]) for o in og[:4]]+[(PO[0]-230,PO[1]+230,-9,2900)]; kapo=[(a-307,b+307,z-30,z+380) for (a,b),z in((g1,GH[1]),(g2,GH[1]),(v1,VH[1]),(v2,VH[1]))]; LAG=[(*TG,1),(*DG,0),(*TV,1),(*DV,0)]; ERo=[(ER[0]-60,ER[1]+60,3150,6500)]
banden(F,1600,g3[0]-320,sp+kapo+ERo,LAG); banden(F,g3[1]+320,XR*1000,sp,LAG[:2]); banden(F,g3[0]-320,XR*1000,sp+kapo,LAG[2:])
banden(F.bij(B1),g3[0]-320,g3[1]+320,[(g3[0],g3[1],0,GH[1]),(g3[0]-307,g3[1]+307,GH[1]-30,GH[1]+380)],LAG[:2]); banden(FC,g3[0]-320,g3[1]+320,[],LAG[:2])
for a,b in((1482,PO[0]-230),(PO[1]+230,XR*1000)): plint(F,a,b)
raam(F,*g1,*GH,2235,[sum(g1)/2]); raam(F,*g2,*GH,2235); raam(F.bij(B1),*g3,*GH,2235); raam(F,*v1,*VH,5505); raam(F,*v2,*VH,5505)
for a in(g1,g2): dorpel(F,*a,GH[0])
dorpel(F.bij(B1),*g3,GH[0]); dorpel(F,*v1,VH[0]); dorpel(F,*v2,VH[0]); staafprofiel(F,(1545,1660,6420,6535,9290,9395,XR*1000-60),0,6700)
# witte strekken als kettingrand om het portiek
rnd=lambda x,e,b:[(x-e*b,40),(x-e*b,-10)]+[(x+e*(6-90+90*math.sin(c)),-10+90-90*math.cos(c)) for c in np.linspace(0,math.pi/2,10)]      # echt ronde hoekstenen, straal ca. 9 cm [F]
for x,e in((PO[0],1),(PO[1],-1)): F('portiek - voeg','voeg',prisma([(x-e*112,-4),(x-e*84,-4)]+[(x+e*(-84+84*math.sin(c)),80-84*math.cos(c)) for c in np.linspace(.15,math.pi/2,9)]+[(x,560),(x-e*112,560)],0,2900))
for i in range(48):
    b=230 if i%2 else 118; z=i*60+5
    if z>2890: continue
    for x,e in((PO[0],1),(PO[1],-1)):
        k=118 if i%2 else 230; q_=rnd(x,e,b)+[(x+e*6,k),(x-e*30,k),(x-e*30,40)]; F('portiek - witte steen','witsteen',prisma(q_,z,min(z+50,2894)))
        for u in np.arange(k+8,330,238): v=min(u+230,330); v-u>25 and F('portiek - witte steen','witsteen',box(*sorted((x-e*30,x+e*6)),u,v,z,min(z+50,2894)))
for x,e in((PO[0],1),(PO[1],-1)):
    f=Vlak(L1,M=F.M*(App.Matrix(0,-1,0,x,1,0,0,0,0,0,1,0,0,0,0,1) if e>0 else App.Matrix(0,1,0,x,-1,0,0,0,0,0,1,0,0,0,0,1))); u0,u1=(334,476) if e>0 else (-476,-334); pt=[]; pl=[]
    for k in range(45):
        a=178+k*60; b=min(a+54,2892); donk=k in(18,20) or 4<=k<=9
        if b-a<30: continue
        f('portiek - tegelvak','tegeldonker' if donk else 'tegellicht',box(u0,u1,-6,40,a,b)); m=(u0+u1)/2
        if k==19: pt+=rijtegel(u0,u1,a,b,'R',47)
        elif donk and k<18: pl+=[sbox(m+(35 if k%2 else -35)-27,a+3,m+(35 if k%2 else -35)+27,b-3)]; pt+=[RT_(m+(35 if k%2 else -35),(a+b)/2,20,23)]
        elif k>21 and k%2==0: pt+=rijtegel(m-(0 if k%4 else 66),m+(66 if k%4 else 0),a,b,'R',33)
        elif 10<=k<18: pt+=[RT_(m+(35 if k%2 else -35),(a+b)/2,20,23)]+[sbox(m+(35 if k%2 else -35)+s_*33-5,a+2,m+(35 if k%2 else -35)+s_*33+5,b-2) for s_ in(-1,1)]
    f.m('portiek - tegelvak lichte blokjes','tegellicht',pm(pl,-9,-4)); f.m('portiek - tegelvak patroon','tegeldonker',pm(pt,-12,-5))
F('portiek - plafond',WIT,box(PO[0],PO[1],4,560,2894,2940)); F('portiek - stoep','hardsteen',box(PO[0]-150,PO[1]+150,-260,60,-200,95),box(PO[0],PO[1],0,600,0,175))
# nu: glazen winkeldeur met bovenlicht (foto's makelaar tonen alleen het crème kozijn; indeling aangenomen)
f=F.bij(B1); K=sbox(PO[0],175,PO[1],2900); f('winkeldeur - kozijn',WIT,pp(ring(K,75),470,580),box(PO[0]+70,PO[1]-70,455,575,2290,2380)); m=sum(PO)/2
for a,b in((PO[0]+75,m-3),(m+3,PO[1]-75)): R=sbox(a,190,b,2290); f('winkeldeur',WIT,pp(ring(R,105),490,545)); f('winkeldeur - glas','glas',pp(sbox(a+100,640,b-100,2190),515,521)); f('winkeldeur - onderpaneel',WIT,box(a+100,b-100,505,540,285,645),pp(ring(sbox(a+135,330,b-135,600),22),494,508))
f('winkeldeur - bovenlicht','glas',box(PO[0]+70,PO[1]-70,515,521,2375,2830)); f('winkeldeur - greep','staal',Part.makeCylinder(14,620,V(m-70,455,900)),box(m-78,m-62,455,495,920,945),box(m-78,m-62,455,495,1475,1500))
f('huisnummer 34 - bordje','staal',box(PO[1]+252,PO[1]+352,-26,-8,1500,1640)); f.m('huisnummer 34 - cijfers','zwart',pm([letters('34',PO[1]+302,1570,56)],-31,-25))
# 1975: eiken deur met drie panelen en kijkruitje, zijlicht op een tegelwandje, bovenlicht (foto's 1974 en 1975)
f=FC; xd=7520; f('voordeur - kozijn','kozijnwit',pp(sbox(PO[0],175,PO[1],2900).difference(uu([sbox(xd+45,190,PO[1]-70,2360),sbox(xd+45,2440,PO[1]-70,2835),sbox(PO[0]+40,1560,xd-45,2380),sbox(PO[0]+40,2440,xd-45,2835),sbox(PO[0],175,xd-30,1500)])),470,580))
a,b=xd+48,PO[1]-73; m=(a+b)/2; w=(b-a); f('voordeur - blad','deureik',box(a,b,505,555,192,2357)); pan=[sbox(a+w*.09,340,a+w*.37,2050),sbox(b-w*.37,340,b-w*.09,2050),sbox(a+w*.09,2130,b-w*.09,2270)]; f('voordeur - lijsten','deureik',*[pp(ring(p,24),488,508) for p in pan]); f('voordeur - kijkruit','nacht',box(m-32,m+32,496,512,1500,1980)); f('voordeur - kijkruit lijst','deureik',pp(ring(sbox(m-58,1470,m+58,2010),24),486,508))
for c in(a+w*.23,b-w*.23): f.m('voordeur - snijwerk','deurzwart',pm([sbox(c-w*.1,1960,c+w*.1,1985)]+[uu([LS([(c+dx,1700+dz),(c+dx,1880+dz)]).buffer(4),LS([(c+dx-28,1835+dz),(c+dx,1880+dz),(c+dx+28,1835+dz)]).buffer(4)]) for dx,dz in((0,40),(-w*.08,-40),(w*.08,-40))],485,506))
f('voordeur - knop','staal',Part.makeSphere(36,V(a+62,455,1180)),Part.makeCylinder(20,60,V(a+62,455,1180),V(0,1,0)),Part.makeCylinder(24,14,V(a+62,494,1000),V(0,1,0)))
for R in(sbox(PO[0]+40,1560,xd-45,2380),sbox(PO[0]+40,2440,xd-45,2835),sbox(xd+45,2440,PO[1]-70,2835)): lood(f,R,'voordeur',525)
X0,X1=PO[0],xd-30; lh=60.2; LG=['g','R','g','A','A','A','w','w','A','A','A','g','M','g']      # van boven naar beneden: grijs, ruitjes, blokken met ruit en streepjes, wit
q=[]; qd=[]; f('tegelwand naast de deur - voeg','voeg',box(X0,X1,476,560,175,1500))
for j in range(22):
    b=1498-j*lh; a=b-lh+4; k=LG[j] if j<len(LG) else 'd'; n=4; bt=(X1-X0)/n
    for i in range(n+(j%2)):
        u=max(X0,X0+(i-(.5 if j%2 else 0))*bt)+2; v=min(X1,X0+(i+1-(.5 if j%2 else 0))*bt)-2
        if v-u>8: f('tegelwand naast de deur - steen',{'g':'tegeldonker','d':'tegeldonker'}.get(k,'tegeldonker' if k=='A' and i>=n-1+(j%2) else 'tegellicht'),box(u,v,470,480,a,b))
    if k=='R': q+=rijtegel(X0,X1,a,b,'R',90)
    if k=='M': q+=rijtegel(X0,X1,a,b,'M',110)
    if k=='A': q+=rijtegel(X0+2,X0+bt*2,a,b,'M',bt)
    if k=='d' and (j-len(LG))%2==0: qd+=[sbox(X0+(i+.5)*(X1-X0)/4-26,a+3,X0+(i+.5)*(X1-X0)/4+26,b-3) for i in range(4)]
f.m('tegelwand naast de deur - patroon','tegeldonker',pm(q,466,471)); f.m('tegelwand naast de deur - lichte blokjes','tegellicht',pm(qd,466,471)); f('huisnummerbord','kozijnwit',box(PO[1]+250,PO[1]+430,-24,-10,1660,1840),box(PO[1]+232,PO[1]+448,-24,-10,1470,1650)); f.m('huisnummerbord - cijfers','zwart',pm([letters('6',PO[1]+340,1750,120),letters('16',PO[1]+340,1560,120)],-28,-22))
f('bord woningbureau','zwart',box(6060,6390,-26,-10,1560,1920)); f.m('bord woningbureau - regels','kozijnwit',pm([sbox(6225-w_/2,z,6225+w_/2,z+13) for z,w_ in((1860,190),(1825,230),(1770,150),(1740,220),(1710,240),(1680,170),(1635,120))],-29,-24)); f('straatnaambord','zwart',box(2030,2330,-24,-8,3060,3130)); f.m('straatnaambord - letters','kozijnwit',pm([letters('PARADE',2180,3095,40)],-27,-22))
# erker boven het portiek
D=650; F('erker - luifel',BET,profiel([(60,3180),(-790,3180),(-815,3230),(-815,3290),(-880,3340),(-880,3420),(60,3450)],ER[0]-90,ER[1]+190)); [console(F,x,3180,600,560,150,nm='erker - consoles') for x in(ER[0]+90,ER[1]-60)]
F('erker - borstwering','voeg',box(ER[0],ER[1],-D,60,3430,4110)); f=Vlak(L1,M=F.M*schuif(0,-D,0)); f.steen(B(ER[0]/1e3,3.43,ER[1]/1e3,4.10))
EL=Vlak(L1,(ER[0]/1e3,0),(ER[0]/1e3,-D/1e3)); ER_=Vlak(L1,(ER[1]/1e3,-D/1e3),(ER[1]/1e3,0))
for s in(EL,ER_): s.steen(sbox(0,3430,D,4100)); raam(s,60 if s is EL else 0,D-0 if s is EL else D-60,4110,6130,5545,d=0,kz=70,nm='erker')
w=ER[1]-ER[0]; e=[ER[0],ER[0]+w*.27,ER[0]+w*.73,ER[1]]
raam(f,ER[0],ER[1],4110,6130,5545,[e[1],e[2]],d=0,kz=75,nm='erker'); f('erker - middenstijl',WIT,box((e[1]+e[2])/2-34,(e[1]+e[2])/2+34,-6,80,4170,5500)); F('erker - klosjes','klos',*[box(x-28,x+28,-D-135,-D-60,6165,6232) for x in(e[0]+40,e[1],e[2],e[3]-40)]); F('erker - onderdorpel',WIT,box(ER[0]-45,ER[1]+45,-D-55,40,4075,4120)); F('erker - kroonlijst',WIT,box(ER[0]-60,ER[1]+60,-D-70,40,6120,6230),box(ER[0]-150,ER[1]+150,-D-160,40,6230,6340)); F('erker - dakje','lood',box(ER[0]-130,ER[1]+130,-D-140,40,6340,6360)); F('erker - plafond',WIT,box(ER[0]+70,ER[1]-70,-D+70,60,6050,6120))
pijp(F,9520,0,6800); F('kelderroosters','nacht',*[box(x-95,x+95,-14,10,235,300) for x in(2700,4300,10400,12100)])
# ================================================================ 2. hoekgevel [F]
F=FK; gk=(520,1600,500,2960); vk=(530,1620,3700,6110); m=LK/2; TB=7430
KR=[(240+45*(i+1),6480+62*i,6480+62*(i+1)) for i in range(6)]; UK=KR[-1][0]      # gemetselde uitkraging: zes lagen, samen 0,51 m buiten de hoek [F]
PT=uu([sbox(0,-300,LK,6480),sbox(-UK,KR[-1][2]-1,LK+UK,TB),*[sbox(-u,a,LK+u,b+1) for u,a,b in KR],Polygon([(m-1250,TB-5),(m+1250,TB-5),(m+70,9200),(m-70,9200)])]); ba=sbox(-260,7185,LK+260,7345); bb=sbox(m-720,8240,m+720,8340); ob=(m-600,60,m+600,3085); ov=(vk[0],vk[2],vk[1],vk[3])
F('muur (voegkleur)','voeg',pp(PT.difference(uu([sbox(*ob),sbox(*ov)])),0,300)); lk=[kap(F,vk[0],vk[1],vk[3],oor=190)]; F.steen(PT.difference(uu([sbox(*ob),sbox(*ov),ba,bb.intersection(PT)]))); F('banden in de topgevel','witsteen',pp(ba,-20,40),pp(bb.intersection(PT.buffer(-15)),-14,40))
f=F.bij(B1); r0,r1,r2=[sbox(m-a_,60,m+a_,z_) for a_,z_ in((600,3085),(533,3027),(467,3027))]      # winkelingang (pas sinds kort, alleen in de stand nu) in een getrapte metselrand, tegelband boven de deur [F, detailfoto's]
for P_,d_ in((r0.difference(r1),62.),(r1.difference(r2),124.)): f('ingang - metselrand voeg','voeg',pp(P_,d_,300)); f.steen(P_,GB,d_)
for a_,y_,z_ in((600,0,3085),(533,62,3027),(467,124,3027)): f('ingang - dagkanten','lbak1',*[box(*sorted((m+e*(a_+3),m+e*(a_-3))),y_+4,y_+62,60,z_) for e in(-1,1)],box(m-a_,m+a_,y_+4,y_+62,z_-3,z_+3))
tegels(Vlak(B1,M=F.M*schuif(0,140,0)),m-466,m+466,2868,3024,'ingang - tegelband'); f('ingang - achter de tegelband','voeg',box(m-467,m+467,150,300,2845,3030))
raam(f,m-466,m+466,150,2855,2235,d=140,deur=True,nm='ingang'); f('ingang - dorpel','hardsteen',box(m-600,m+600,-30,330,0,150)); f('ingang - greep','staal',Part.makeCylinder(11,420,V(m-60,128,1050)))
C_=F.bij(C1); C_('hoekgevel - dichtgemetseld','voeg',pp(sbox(*ob),60,300)); C_.steen(sbox(*ob),GC,60.)
raam(F,vk[0],vk[1],vk[2],vk[3],5510,d=90,deur=True,nm='balkondeuren',mid=1); F('balkondeuren - stijl in het bovenlicht',WIT,box(m-36,m+36,82,190,5540,6060)); staafprofiel(F,(40,LK-40),0,6200)
for e in(-1,1):
    s_=lambda d:m+e*(LK/2+d); bx=lambda a,b,y0,y1,z0,z1:box(*sorted((s_(a),s_(b))),y0,y1,z0,z1)
    F('topgevel - uitkraging','lbak1',*[bx(-20,u+2,6,318,a+4,b-4) for u,a,b in KR]); F('topgevel - uitkraging voeg','voeg',*[bx(-20,u-3,3,315,a-4,b+4) for u,a,b in KR])
    F('topgevel - consoles',BET,pp(Polygon([(s_(a),z) for a,z in((-10,6190),(40,6200),(95,6255),(120,6330),(165,6375),(235,6395),(245,6480),(-10,6480))]),-22,260))
    Vlak(K1,M=F.M*(App.Matrix(0,1,0,s_(UK),-1,0,0,0,0,0,1,0,0,0,0,1) if e<0 else App.Matrix(0,-1,0,s_(UK),1,0,0,0,0,0,1,0,0,0,0,1))).steen(sbox(*((-315,KR[-1][2],0,7185) if e<0 else (0,KR[-1][2],315,7185))))
    F('schouderstenen',BET,bx(255,UK+25,-28,335,7185,7400)); F('dekstenen van de topgevel','deksteen',bx(170,UK+60,-55,350,7400,7462))
    a,b=np.array((m+e*1262,7440.)),np.array((m+e*110,9170.)); d_=(b-a)/np.linalg.norm(b-a); n=np.array((-d_[1],d_[0]))*(1 if e<0 else -1); w=lambda *q:pp(Polygon([tuple(a+n*q[0]),tuple(b+n*q[0]),tuple(b+n*q[1]),tuple(a+n*q[1])]),q[2],340)
    F('dekstenen van de topgevel','deksteen',w(-12,24,-22),w(24,66,-50))
# topstuk: breed blok op een voetlijst, met ronde bovenkant [F, T]
F('topstuk','deksteen',box(m-205,m+205,-60,335,9110,9200),box(m-165,m+165,-30,305,9200,9490)); F('topstuk - ronde bovenkant','deksteen',Part.Face(Part.makePolygon([V(m+178*math.cos(c),-42,9485+75*math.sin(c)) for c in np.linspace(0,math.pi,13)]+[V(m+178,-42,9485)])).extrude(V(0,358,0)))
Vlak(K1,M=F.M*App.Matrix(-1,0,0,LK,0,-1,0,300,0,0,1,0,0,0,0,1)).steen(shapely.affinity.scale(PT,-1,1,origin=(m,0)).intersection(sbox(-9e3,7600,9e3,9300)))
F.bij(C1)('kelderrooster hoek','nacht',box(m-95,m+95,-14,10,235,300))
u_=np.array(KX)-np.array(KY); u_/=np.linalg.norm(u_); n_=np.array([u_[1],-u_[0]]); kp=lambda s,d:tuple(np.array(KY)+u_*s+n_*d)
BK=[(.05,1.72),(-.72,1.72),(-.72,1.21),(.135,.198),(.99,-.815),(1.57,-.815),(1.57,-.0)]; bin_=[KX,KY]
K1('balkon - plaat',BET,plaat(BK+bin_,3330,3470)); g=Polygon(BK+bin_).buffer(-.09,join_style=2); K1('balkon - onderlijst',BET,prisma([mm(p) for p in list(g.exterior.coords)[:-1]],3230,3335)); g=Polygon(BK+bin_).buffer(.05,join_style=2); K1('balkon - rand',BET,plaat(list(g.exterior.coords)[:-1],3470,3550)); balustrade(K1,BK,3550,4280,'balkon')
for s in(165,LK-165): console(F,s,3240,640,450)
# ================================================================ 3. gevel Zuivelplein [F]
F=FZ; W=lambda a,b:(zx(b),zx(a)); gz=W(2.64,3.60); vz=W(2.62,3.60); gw=W(5.42,8.38); lo=W(5.08,8.86); SP=zx(4.52); e0=zx(1.525)
oz=[(gz[0],GH[0],gz[1],GH[1]),(vz[0],VH[0],vz[1],VH[1]),(gw[0],690,gw[1],3080),(lo[0],3500,lo[1],6260)]; P=sbox(0,-300,e0,6900); rz=[sbox(0,*PL[:1],e0,PL[1])]+[sbox(SP,a,e0,b) for a,b in(TG,DG,TV,DV)]
kap(F,*gz,GH[1]); kap(F,*vz,VH[1]); qz=blok(*lo,3500,6260); gevelmuur(F,P,oz,rz+qz)
banden(F,SP+60,e0-60,[(o[0],o[2],o[1],o[3]) for o in oz]+[(gz[0]-307,gz[1]+307,GH[1]-30,GH[1]+380),(vz[0]-307,vz[1]+307,VH[1]-30,VH[1]+380)],LAG); plint(F,0,e0)
raam(F,*gz,*GH,2235); raam(F,*vz,*VH,5505); F('ramen - stijl schuifraam',WIT,box(sum(vz)/2+50,sum(vz)/2+115,115,170,4160,5460)); dorpel(F,*gz,GH[0]); dorpel(F,*vz,VH[0]); staafprofiel(F,(60,190,SP-110,SP-230,e0-60),0,6700)
a,b=gw; w=b-a; raam(F,a,b,690,3080,2330,[a+w*.26,a+w*.74],nm='winkelpui'); F('winkelpui - stijl in het bovenlicht',WIT,box(a+w/2-30,a+w/2+30,92,180,2360,3020)); dorpel(F,a,b,690)
# loggia met balkon onder het doorgetrokken dak
F('loggia - vloer',BET,box(lo[0]-60,lo[1]+60,-40,1500,3440,3560)); F('loggia - binnenmuren','lbak1',box(lo[0]-90,lo[0],300,1500,3500,6500),box(lo[1],lo[1]+90,300,1500,3500,6500),box(lo[0],lo[1],1400,1500,3500,6500)); F('loggia - plafond',WIT,box(lo[0],lo[1],20,1500,6248,6320)); F('loggia - balk',WIT,box(lo[0]-120,lo[1]+120,-30,140,6230,6420))
for i in range(46): b=230 if i%2 else 118; z=3505+i*60; F('loggia - witte steen','witsteen',box(lo[0]-b,lo[0]+6,-10,310,z,z+50),box(lo[1]-6,lo[1]+b,-10,310,z,z+50))
for D_,xa,xb in((App.Matrix(0,-1,0,lo[0]+3,1,0,0,0,0,0,1,0,0,0,0,1),310,1310),(App.Matrix(0,1,0,lo[1]-3,-1,0,0,0,0,0,1,0,0,0,0,1),-1310,-310)):      # zijwanden: witte geglazuurde steen (foto) met de tegelband van de gevel (waarneming ter plaatse; hoogte aangenomen)
    f=Vlak(Z1,M=F.M*D_); q_=[]
    for i in range(46):
        z=3505+i*60
        if TV[0]-55<z<TV[1]: continue
        for x in range(xa-115*(i%2),xb,230): u,v=max(xa,x+5),min(xb,x+225); v-u>20 and q_.append(box(u,v,-6,40,z,z+50))
    f('loggia - witte steen','witsteen',*q_); tegels(f,xa,xb,*TV,'loggia - tegelbanden')
F('loggia - dakbeschot',WIT,box(zx(YP)+20,zx(4.56),-720,30,6500,6525),box(lo[0]-115,lo[1]+115,-28,120,6400,6535))
f=Vlak(Z1,M=F.M*schuif(0,1310,0)); q=W(6.72,8.36); f.steen(sbox(lo[0],3560,lo[1],6260).difference(uu([B(q[0]/1e3,3.5,q[1]/1e3,6.15),sbox(lo[0],TV[0],lo[1],TV[1])]))); [tegels(f,u,v,*TV,'loggia - tegelbanden') for u,v in((lo[0],q[0]-5),(q[1]+5,lo[1])) if v-u>60]; raam(f,*q,3560,6150,5545,[sum(q)/2],d=0,nm='loggiadeuren'); f('loggiadeuren - onderpanelen',WIT,box(q[0]+60,q[1]-60,20,70,3620,4150)); BZ=[(.27,8.92),(-.62,8.92),(-.75,4.66),(.14,4.66)]
Z1('loggiabalkon - plaat',BET,plaat(BZ,3400,3520)); Z1('loggiabalkon - onderlijst',BET,plaat([(.25,8.82),(-.52,8.82),(-.65,4.76),(.14,4.76)],3300,3405)); Z1('loggiabalkon - rand',BET,plaat([(.25,8.97),(-.67,8.97),(-.80,4.61),(.14,4.61)],3520,3600)); balustrade(Z1,BZ,3600,4320,'loggiabalkon')
for s in(4.86,8.74): console(F,zx(s),3310,560,460)
for s in(4.72,9.12): x=zx(s); F('schoren onder het dak','klos',box(x-55,x+55,-70,0,5150,6520),profiel([(-60,5330),(-60,5500),(-690,6420),(-770,6420),(-770,6320)],x-50,x+50),box(x-50,x+50,-800,0,6410,6500))
pijp(F,SP,0,6750,62,120); F('regenpijpen - bocht','pijpgrijs',buis((SP,-120,6740),(SP+30,-330,6830),62)); pijp(F,e0-150,0,3230)
F('kelderroosters','nacht',*[box(x-95,x+95,-14,10,235,300) for x in(1300,3600,zx(3.1))]); F('straatnaambord','bordblauw',box(zx(4.32),zx(3.86),-26,-10,2560,2700)); F.m('straatnaambord - letters','kozijnwit',pm([letters('Zuivelplein',zx(4.09),2630,52)],-29,-24))
f=F.bij(B1); x=e0-560; y=-520      # gevellantaarn: zeskante kap op een krularm [F]
f('gevellantaarn - arm','klos',buis((x,0,3380),(x,y,3560),20),buis((x,0,3700),(x,y,3560),14),buis((x,y,3540),(x,y,3860),18),box(x-45,x+45,-16,0,3320,3760)); f.m('gevellantaarn - kap','klos',lat((20,4640),(60,4600),(80,4540),(230,4440),(245,4360),(215,4350),(10,4370),n=6,o=(x,y,0))); f.m('gevellantaarn - glas','lamp',lat((190,4355),(110,3900),(2,3895),n=6,o=(x,y,0))); f.m('gevellantaarn - voet','klos',lat((125,3910),(125,3870),(30,3840),(2,3840),n=6,o=(x,y,0)))
f('gevellantaarn - stijlen','klos',*[buis((x+112*math.cos(t),y+112*math.sin(t),3900),(x+192*math.cos(t),y+192*math.sin(t),4355),9) for t in np.arange(6)*math.pi/3])
# ================================================================ 4. dak [L]: schilden rond een verzonken plat dak
pv=(0.,1.048,7.0+.45*1.048); pw=sn((-.45,0,6.87),(-.45+.287,YP,6.87),(2.88,0,10.2)); pw=(-pw[0],-pw[1],pw[2]); po=(-1.09,0.,7.0+1.09*14.52); pa=(0.,-1.,17.12); NO=10.2; PLT=9.62
S0=.35; gn=n_; mk=np.array(kp(LK/2/1000,0)); hs=1.48     # zadeldakje achter de topgevel: nok 9,1 m
def pg(e): d=u_*e; c=9.1+hs*float(d@mk); return(-hs*d[0],-hs*d[1],c)
g1_,g2_=pg(1),pg(-1); KL=uu([Polygon([kp(-9,-.28),kp(12,-.28),kp(12,-30),kp(-9,-30)]),*[Polygon([kp(u,-.4),kp(v,-.4),kp(v,3),kp(u,3)]) for u,v in((-9,-.515),(LK/1e3+.515,12))]])      # naast de uitkraging lopen de pannen door tot de goot
OUT=uu([shapely.box(-.6,-.45,14.52,4.52),shapely.box(-1.2,4.52,14.52,YP),shapely.box(XA,YP,14.52,10.12)]); OUT=OUT.difference(Polygon([(-9,-9),(-.45,-9),(-.45,0),(-.45+.0306*4.52,4.52),(-9,4.52)])).difference(Polygon([(-9,4.52),(-.56,4.52),(-.41,YP),(-9,YP)])).intersection(KL)
capf=lambda p,h:hv(p,(0.,0.,h)); V4={'voor':pv,'west':pw,'oost':po,'achter':pa}; laagst=lambda k:[hv(V4[k],V4[j]) for j in V4 if j!=k and {j,k}!={'west','achter'}]      # het vlak aan het Zuivelplein loopt door tot de buurman [F, L]
def snij(P,l):
    for q in l: P=P.intersection(q)
    return P.buffer(0)
buitenschil={k:snij(OUT,laagst(k)+[capf(V4[k],NO)]) for k in V4}; nokv=OUT.difference(uu(list(buitenschil.values())).buffer(1e-6)); buitenschil['achter']=buitenschil['achter'].intersection(shapely.box(XA-.6,7.5,20,20).union(Polygon([(11.58,6.92),(10.85,7.5),(20,7.6),(20,6)]))); buitenschil['achter']=buitenschil['achter'].intersection(shapely.box(XA,0,20,20))
kapje={}
for nm,g,h in(('links',g2_,g1_),('rechts',g1_,g2_)): kapje[nm]=snij(OUT.intersection(Polygon([kp(LK/2e3-1.5,-.28),kp(LK/2e3+1.5,-.28),kp(LK/2e3+1.5,-4),kp(LK/2e3-1.5,-4)])),[hv(g,h)]).intersection(hv(pv,g).union(hv(pw,g)))
KP=uu(list(kapje.values()))
def assen_dak(p): n=np.array([-p[0],-p[1],1.]); n/=np.linalg.norm(n); u=np.cross([0,0,1],n); u/=np.linalg.norm(u); return u,np.cross(n,u),n
Rm=np.array(nm4(MW)); 
def pannen(p,P,groep,st=60.):
    """rode golfpannen op dakvlak p (gevelassen), plus het beschot"""
    for g in shapely.get_parts(shapely.set_precision(P.buffer(-.002,join_style=2).buffer(.002,join_style=2),1e-4)):
        if g.geom_type!='Polygon' or g.area<.02: continue
        w_=[Part.makePolygon([V(x*1000,y*1000,zv(p,(x,y))*1000) for x,y in c.coords]) for c in[g.exterior]+list(g.interiors)]; D1('beschot','klos',Part.Face(w_).extrude(V(0,0,-90)))
        u,v,n=assen_dak(p); o=np.array([0,0,zv(p,(0,0))])*1000; q=lambda r:[((np.array([x*1000,y*1000,zv(p,(x,y))*1000])-o)@u,(np.array([x*1000,y*1000,zv(p,(x,y))*1000])-o)@v) for x,y in r.coords]
        golf((zetm(o[None],Rm)[0],Rm[:3,:3]@u,Rm[:3,:3]@v,Rm[:3,:3]@n),Polygon(q(g.exterior),[q(r) for r in g.interiors]).buffer(0),groep)
KD=[('L',shapely.box(6.88,.02,9.02,1.08)),('Z',shapely.box(.46,5.86,1.18,8.02)),('O',shapely.box(12.88,3.25,13.6,5.75))]; kd=uu([k for _,k in KD])
for k in V4: pannen(V4[k],buitenschil[k].difference(KP).difference(kd),G4)
for k,g in(('links',g2_),('rechts',g1_)): pannen(g,kapje[k],G4)
# verzonken plat dak met loden binnenrand en vorsten
nokv=OUT.difference(uu(list(buitenschil.values())).buffer(1e-6)); g=nokv.buffer(.02,join_style=2).intersection(shapely.box(0,0,12,7.52)).union(nokv.intersection(shapely.box(0,7.4,XA,YP))); D1('opstand naast het achterdakvlak','lood',plaat([(XA-.06,7.45),(XA+.04,7.45),(XA+.04,YP),(XA-.06,YP)],7000,PLT*1000+20)); D1('plat dak','dakleer',*[prisma([mm(p) for p in list(q.exterior.coords)[:-1]],PLT*1000-120,PLT*1000) for q in getattr(g,'geoms',[g]) if q.area>.1])
RB_=[(2.88,2.6),(11.58,2.6)]; xn=2.88+.0306*YP
q_=[(xn,YP),(2.96,2.6),(11.58,2.6),(11.58,6.92)]; r_=[(xn+.65,YP),(3.583,3.35),(10.85,3.35),(10.85,7.5)]; t=[]
for i in range(3): A_,B_,C_1,D_1=[(*q_[i],NO),(*r_[i],PLT),(*r_[i+1],PLT),(*q_[i+1],NO)]; t+=[[A_,B_,C_1],[A_,C_1,D_1]]
D1.m('binnenrand plat dak','lood',np.array(t)[:,::-1]*1000)
top_=(2.96,2.6,NO-.01); hk=laag(pv,pw,(2.96,2.6,NO),8.75); ho=laag(pv,po,(11.58,2.6,NO),7.05); hb=laag(po,pa,(11.58,6.92,NO),7.02)
D1('vorsten','lpan1',*vorst(top_,(11.58,2.6,NO-.01)),*vorst((xn,YP,NO-.01),top_),*vorst((11.58,2.6,NO-.01),(11.58,6.9,NO-.01)),*vorst((ho[0],ho[1],7.09),(11.58,2.6,NO-.01)),*vorst((hb[0],hb[1],7.06),(11.58,6.92,NO-.01)))
c_=np.array(kp(LK/2e3,-.3)); i_=-n_; t=0.
while t<4 and max(zv(pv,c_+i_*t),zv(pw,c_+i_*t))*0+min(zv(pv,c_+i_*t),zv(pw,c_+i_*t))<9.1: t+=.02
e_=c_+i_*t; D1('vorsten','lpan1',*vorst((*c_,9.13),(*e_,9.13)),*vorst((*e_,9.13),top_))
# goten: bakgoot met klossen
PG=[(0.,6.80),(.45,6.80),(.50,6.86),(.50,7.02),(.45,7.02),(.45,6.90),(0.,6.90)]
gl=[(1.74,0.),(XR,0.),(XR,YA),(XA,YA)]; D1('goten','goot',omloop(PG,gl)); gz_=[(.0306*4.52,4.52),(.0306*1.80,1.80)]; D1('goten','goot',omloop(PG,gz_)); D1('goten','goot',omloop([(0.,6.41),(.77,6.41),(.82,6.46),(.82,6.67),(.76,6.67),(.76,6.51),(0.,6.51)],[ZW,(.0306*4.56,4.56)]))
for a_,b_ in((1700,6370),(6600,9240),(9450,13960)): fries(FL,a_,b_)
fries(FZ,SP+280,e0-260)
kl_=lambda x:[box(x-45,x+45,-420,0,6690,6800),profiel([(0,6420),(0,6700),(-330,6700)],x-45,x+45)]; FL.bij(D1)('klossen onder de goot','klos',*sum([kl_(x) for x in np.linspace(2700,13700,11)],[])); FZ.bij(D1)('klossen onder de goot','klos',*sum([kl_(zx(s)) for s in(2.45,3.5)],[]))
FZ.bij(D1)('windveer',WIT,profiel([(-830,6410),(-830,6680),(-500,7030),(-300,7030),(-300,6860)],zx(4.57),zx(4.50)))
def kapel(F,x0,x1,yf,z0,z1,diep,n=3,nm='dakkapellen',ov=240):
    """dakkapel met drie lichten, grijsblauwe wangen en overstekend plat dakje"""
    F(nm+' - wangen','wang',box(x0,x1,yf+60,yf+diep,z0-250,z1)); raam(F,x0,x1,z0,z1,None,list(np.linspace(x0,x1,n+1)[1:-1]),d=yf-50,kz=80,nm=nm); F(nm+' - boeideel',WIT,box(x0-ov,x1+ov,yf-330,yf+diep+100,z1,z1+165)); F(nm+' - dakje','dakleer',box(x0-ov+25,x1+ov-25,yf-305,yf+diep+80,z1+165,z1+175)); F(nm+' - loodslab','lood',box(x0-60,x1+60,yf-110,yf+80,z0-70,z0-10))
FO=Vlak(A1,(XR,0),(XR,YA)); kapel(FL.bij(D1),6950,8950,60,7660,8490,1300); kapel(FZ.bij(D1),zx(7.98),zx(5.90),430,7580,8480,1350,ov=110); kapel(FO.bij(D1),3300,5700,560,7900,8720,1300,nm='dakkapel oostzijde')
def dakraam(S,p,x,y,b,l,nm='dakramen'):
    u,v,n=assen_dak(p); o=np.array([x,y,zv(p,(x,y))])*1000; M=App.Matrix(u[0],v[0],n[0],o[0],u[1],v[1],n[1],o[1],u[2],v[2],n[2],o[2],0,0,0,1); f=lambda s:_tr(s,M); S(nm+' - kozijn','loodgrijs',f(box(-b/2-50,b/2+50,-l/2-50,l/2+50,20,110).cut(box(-b/2+20,b/2-20,-l/2+20,l/2-20,0,200)))); S(nm+' - glas','glaslicht',f(box(-b/2+15,b/2-15,-l/2+15,l/2-15,85,95))); S(nm+' - gootstuk','lood',f(box(-b/2-140,b/2+140,-l/2-190,l/2+120,12,34)))
for x in(3.33,4.53): dakraam(B1,pv,x,1.12,780,950)
dakraam(B1,pv,6.42,1.50,380,420)
dakraam(B1,pw,1.39,3.36,800,980); B1('lichtkoepel','glaslicht',box(7150,8250,4750,5850,9620,9880)); D1('ontluchting','klos',*[c for x,h in((9900,10500),(10180,10420)) for c in(Part.makeCylinder(70,h-9500,V(x,2620,9500)),Part.makeCylinder(105,60,V(x,2620,h)))])
def schst(S,x,y,b,d,z0,z1,nm,kl='lbak1',potten=0):
    S(nm,kl,box(x-b/2,x+b/2,y-d/2,y+d/2,z0,z1),box(x-b/2-55,x+b/2+55,y-d/2-55,y+d/2+55,z1-240,z1-130),box(x-b/2-95,x+b/2+95,y-d/2-95,y+d/2+95,z1-130,z1)); S(nm+' - afdekking',BET,box(x-b/2-60,x+b/2+60,y-d/2-60,y+d/2+60,z1,z1+70)); potten and S(nm+' - potten','klos',*[Part.makeCone(125,105,560,V(x+(i-(potten-1)/2)*300,y,z1+70)) for i in range(potten)])
schst(C1,6000,800,600,560,8000,9250,'schoorsteen links'); schst(C1,12450,900,820,620,8000,9380,'schoorsteen rechts',potten=2)
D1('schoorsteen op de gemene muur','tuinsteen',box(3340,4080,9070,9590,9500,11080),box(3310,4110,9040,9620,10960,11040)); D1('schoorsteen op de gemene muur - afdekking',BET,box(3320,4100,9050,9610,11080,11130)); D1('schoorsteen op de gemene muur - potten','klos',Part.makeCone(115,100,230,V(3560,9330,11130)))
# ================================================================ 5. zijkant, aanbouw met dakterras en achterkant [L, O; gevelindeling aangenomen]
# drie dubbele deuren met strek naar het dakterras [T bouwtekening 1924: plaats en maat geschaald op de breedte van het huis; de uitvoering kan afwijken]
F=FO; OD=[(800,3700,2430,5950),(3950,3700,5080,5950),(6450,3700,8120,5950)]; SR=[(a-20,z,b+20,z+220) for a,_,b,z in OD]; P=sbox(0,-300,F.L,6900); gevelmuur(F,P,OD,[sbox(*q) for q in SR])
for od,sr in zip(OD,SR):
    m=(od[0]+od[2])/2; raam(F,od[0],od[2],od[1],od[3],5330,[m],nm='terrasdeuren',lo=False)
    F('terrasdeuren - onderpanelen',WIT,box(od[0]+70,m-40,110,160,3760,4300),box(m+40,od[2]-70,110,160,3760,4300))
    n=round((sr[2]-sr[0])/62); b=(sr[2]-sr[0])/n; F('strekken achtergevel','lbak1',*[box(sr[0]+k*b+4,sr[0]+(k+1)*b-4,-12,20,sr[1]+4,sr[3]-4) for k in range(n)])
FA=Vlak(A1,(XR,YA),(XA,YA)); FA('muur (voegkleur)','voeg',pp(sbox(0,-300,FA.L,6900),0,300)); FA.steen(sbox(0,6700,FA.L,6900))
AX=(XR,16.18); F=Vlak(A1,(XR,.06),(AX[1],.06)); w=(520,1420); gevelmuur(F,sbox(0,-300,F.L,3460),[(w[0],660,w[1],2985)],[sbox(0,*PL[:1],F.L,PL[1])]); F('aanbouw - plintband','witsteen',box(0,F.L,-38,30,*PL)); raam(F,*w,*GH,2235,nm='aanbouw'); kap(F,*w,GH[1]); dorpel(F,*w,GH[0])
G=Vlak(A1,(AX[1],.06),(AX[1],YA)); gevelmuur(G,sbox(0,-300,G.L,3460),[]); A1('aanbouw - dak en terras','bestrating',box(XR*1000,AX[1]*1000,60,YA*1000,3440,3520)); A1('aanbouw - rand',BET,box(XR*1000,AX[1]*1000+60,-30,120,3460,3580),box(AX[1]*1000-60,AX[1]*1000+60,0,YA*1000,3460,3580)); balustrade(A1,[(XR+.08,.10),(AX[1],.10),(AX[1],8.2)],3580,4400,'terrashek')
E=[(XA,YA),(AX[1],YA),(16.38,11.85),(XA,12.03)]; A1('achterbouw - muren','lbak1',plaat(E,-300,6640)); A1('achterbouw - plat dak','dakleer',plaat(E,6640,6690)); A1('achterbouw - daktrim',BET,*[_tr(box(-40,math.dist(a,b)*1000+40,-40,60,6640,6760),vlak(a,b)[0]) for a,b in((E[1],E[2]),(E[2],E[3]))])
A1('gemene muur',BET,Part.Face(Part.makePolygon([V(x,YP*1000-15,z) for x,z in((290,-300),(290,7830),(1310,9955),(XA*1000,9955),(XA*1000,-300),(290,-300))])).extrude(V(0,30,0))); I1('donkere vulling','nacht',plaat([(1.95,.5),(6.9,.5),(6.9,.95),(8.87,.95),(8.87,.5),(XR-.45,.5),(XR-.45,YA-.45),(1.95,YA-.45)],-250,3400),plaat([(2.2,.6),(XR-.6,.6),(XR-.6,YA-.6),(2.2,YA-.6)],3600,6600)); I1('vloeren','klos',plaat([(.6,1.6),(1.7,.35),(XR-.32,.35),(XR-.32,YA-.35),(.6,YA-.35)],3410,3500))
for S in(L1,K1,Z1,D1,A1,I1,B1,C1): S.klaar()
# ================================================================ 9. straat [L]: gebakken klinkers tot aan de gevel
st=.5; xs=np.arange(-32,32.01,st); u,v=np.meshgrid(xs,xs); HM=ndimage.gaussian_filter(ndimage.median_filter(lok.vol(lok.T)-lok.N,7),2.); Zs=ndimage.map_coordinates(HM,[(lok.h-lok.O[1]-v)*2-.5,(u+lok.O[0]-lok.a)*2-.5],order=1,mode='nearest'); e=np.clip((32-np.maximum(abs(u),abs(v)))/5,0,1); Zs=Zs*e-.6*(1-e); uZ=lambda p:ndimage.map_coordinates(Zs,[(p[:,1]+32)/st,(p[:,0]+32)/st],order=1,mode='nearest')
VLD=sbox(-32,-32,32,32); GEB=loc(shapely.box(1.5,.3,14,9.3)); RAND=loc(uu([Polygon([KX,(16.3,0),(16.3,-.42),(1.3,-.42),(-.42,1.35),(-.42+.28,YP),(.287,YP),KY])]))
gc=np.arange(-32,32,1.); cx,cy=[a.ravel() for a in np.meshgrid(gc,gc)]; CEL=shapely.box(cx,cy,cx+1,cy+1)
for P,dz,kl,nm in((VLD.difference(uu([GEB,RAND])),-12,'klinker','Straat - klinkers'),(RAND,-6,'hardsteen','Straat - strook langs de gevel')):
    t=[]
    for g in shapely.get_parts(shapely.intersection(CEL[shapely.intersects(P,CEL)],P)):
        if g.geom_type!='Polygon' or g.area<1e-4: continue
        for d in shapely.constrained_delaunay_triangles(g).geoms: t+=list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]
    t=np.array(t)[:,:2]; mesh(nm,np.stack([t[:,0]*1000,t[:,1]*1000,uZ(t)*1000+dz],-1).reshape(-1,3,3),G9,kl)
# ================================================================ bekleding wegschrijven
NMN={'lbak':'baksteen','lplint':'baksteen plint','lpan':'golfpannen'}
for (g,kl),l in sorted(BUF.items()): t=np.concatenate([x for x in l if len(x)] or [np.zeros((0,3,3))]); mesh('%s - %s %d'%(g.split(' ',1)[1],NMN[kl[:-1]],int(kl[-1])+1),t,g,kl)
print('C-steen',[(k,min(t[...,2].min() for t in l if len(t)),sum(len(t) for t in l)) for k,l in BUF.items() if k[0][0] in 'BC']); print('driehoeken',sum(len(t) for t in MES.values())); opslaan()
