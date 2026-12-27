"""what his face can do. everything is worked out once on the still head, then mixed per frame"""
import numpy as np
from morph import *
IRIS=34.5;RE=ER*EK                                                             # his eyeball
TMJ=np.array([0.,-.050,1.548])                                      # the hinge of the jaw
_X=np.array([-.018,-.0145,-.0125,-.010,-.008,-.006,-.004,-.002,0,.002,.004,.006,.008,.010,.012,.0135,.018])
_U=np.array([-24,-20,-10,-3,3.5,10.5,14.5,16.2,17,17.3,16.5,14.9,11.8,5.5,-6,-22,-30.])
_L=np.array([-26,-25,-27,-28,-28,-28.2,-28.3,-28.9,-29.9,-32.2,-33.4,-34.8,-36.8,-38.5,-37,-30,-32.])
_CX=np.array([-.0190,-.0150,-.0130,-.0100,-.0060,0,.0060,.0090,.0110,.0125,.0140,.0155,.0190]);_CT=np.array([20,22,26,30,31,30,30,34,33,36,37,40,40.])   # the crease of the upper lid
def lidline(x,t):return np.interp(x/EK,_X,t)
class Face:
    def __init__(s,b,v,quad):
        """b: base mesh, v: the same mesh in his shape"""
        s.b=b=b.astype(np.float64);s.v=v=v.astype(np.float64);n=len(b);s.lid={}
        for k,sx in(('L',1),('R',-1)):
            c=EYE*np.array([sx,1,1]);p=v-c;x=p[:,0]*sx;f=-p[:,1];r=np.linalg.norm(p,axis=1);near=(r<.050)&(f>-.004)&(np.abs(x)<.030);i=np.nonzero(near)[0];x,f,r=x[i],f[i],r[i];th=np.degrees(np.arctan2(p[i,2],f));tu,tl=lidline(x,_U),lidline(x,_L);tm=tl+.16*(tu-tl);mid=.5*(tu+tl);side=1-ss(.0165,.024,np.abs(x));tc=np.interp(x,_CX,_CT)
            up=(th>mid);wu=np.where(up,1-ss(tu+5,tu+38,th),0)*side*(1-ss(RE+.012,RE+.030,r));wl=np.where(~up,1-ss(-(tl-1),-(tl-42),-th),0)*side*(1-ss(RE+.010,RE+.026,r))
            # shut: the edge comes down to where the lids meet, the crease follows half way, everything between is drawn out evenly; what lies between the lids is folded onto the line
            dc=np.interp(x,[-.020,-.015,-.010,0,.010,.0135,.0165,.021],[0,7,14,17,20,17,8,0]);e=np.maximum(tc,tu+4);s_=np.clip((th-tu)/(e-tu),0,1);dn=np.where(th>e,-dc*(1-ss(e,e+27,th)),-(tu-tm)*(1-s_)-dc*s_);dth=np.where(th>=tu,dn,np.where(th>=tl,tm-th,(tm-tl)*(1-ss(-(tl-1),-(tl-42),-th))))*(1-ss(.0155,.0215,np.abs(x)))*(1-ss(RE+.010,RE+.028,r))
            cg=(1-ss(.0100,.0136,x))*(1-ss(.0115,.0152,-x));fw=np.where(th>=mid,1.,0.)*.92*(1-ss(e-2,e+27,th))*(r>RE+.0004)*(1-ss(.0150,.0205,np.abs(x)))
            # the side of the lid that lies on the ball: it faces inwards. it may sink into the ball, it must never come out in front
            q0=np.vstack([quad[:,[0,1,2]],quad[:,[0,2,3]]]);fn=np.cross(v[q0[:,1]]-v[q0[:,0]],v[q0[:,2]]-v[q0[:,0]]);vn=np.stack([np.bincount(q0.ravel(),np.repeat(fn[:,z_],3),n) for z_ in range(3)],1) if 'vn' not in locals() else vn;ni=vn[i];inn=((ni*p[i]).sum(1)/(np.linalg.norm(ni,axis=1)*r+1e-12)<-.05)&(r<RE+.0060)
            s.lid[k]=dict(inn=inn,i=i,sx=sx,c=c,wu=wu*cg,wl=wl*cg,dth=dth,fw=fw,hp=rho(x)+.0021*np.clip(1-(np.abs(x)/.0135)**4,.45,1),r=r,near=(r<RE+.0045))
        y,z,x=b[:,1],b[:,2],np.abs(b[:,0])
        # jaw: everything under the lip line, thinning out into the cheek, the ear and the throat
        ph=np.degrees(np.arctan2(-(z-TMJ[2]),-(y-TMJ[1])));zl=np.interp(x,[0,.010,.018,.023,.0265,.04],[1.50240,1.50220,1.50185,1.50125,1.5012,1.5005]);front=1-ss(.0245,.052,x);wd=.10+.9*ss(-.135,-.075,y)+26*(1-front)
        rr=np.hypot(y-TMJ[1],z-TMJ[2]);phl=np.degrees(np.arctan2(-(zl-TMJ[2]),np.sqrt(np.maximum(1e-6,rr**2-(zl-TMJ[2])**2))));w=ss(-wd,wd,ph-phl);w*=ss(1.395,1.452,z+.35*np.clip(-(y+.10),0,.05))*(1-ss(-.062,-.018,y))*(rr<.16);w[(z>1.56)]=0
        # which lip a point belongs to is a matter of which one it is attached to, not of how high it sits
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
        box=(x<.034)&(z>1.468)&(z<1.532)&(y<-.090);k=np.nonzero(box)[0];mp=-np.ones(n,int);mp[k]=np.arange(len(k));e=np.vstack([quad[:,[0,1]],quad[:,[1,2]],quad[:,[2,3]],quad[:,[3,0]]]);e=mp[e];e=e[(e>=0).all(1)];ln=np.linalg.norm(b[k][e[:,0]]-b[k][e[:,1]],axis=1)+1e-7;Gm=coo_matrix((ln,(e[:,0],e[:,1])),(len(k),len(k))).tocsr()
        su=np.nonzero(z[k]>1.5085)[0];sl=np.nonzero(z[k]<1.4945)[0];du_=dijkstra(Gm,False,su[::3],min_only=True);dl_=dijkstra(Gm,False,sl[::3],min_only=True);lowr=dl_<du_;in_=1-ss(.0215,.0262,x[k]);bk=1-ss(-.128,-.100,y[k]);m_=in_*bk;w[k]=w[k]*(1-m_)+np.where(lowr,1.,0.)*m_;s.low_lip=np.zeros(n);s.low_lip[k]=np.where(lowr,1.,0.);s.lipk=k
        s.wj=w
        inside=(y>-.146)&(y<-.050)&(x<.034)&(z>1.45)&(z<1.535);s.inside=inside
        both_=lambda c,r:sum(both(b,c,r));s.D={}
        def sh(name,L):
            """a shape: list of (centre, radius, move) for his left; mirrored"""
            for k,sx in(('L',1),('R',-1)):
                d=np.zeros((n,3))
                for c,r,m in L:c=np.array(c,float)*[sx,1,1];d+=g(b,c,r)[:,None]*np.array(m,float)*[sx,1,1]
                i=np.nonzero(np.abs(d).sum(1)>1e-6)[0];s.D[name+k]=(i,d[i])
        sh('smile',[((.0275,-.138,1.5015),(.0125,.018,.0115),(.0064,.0040,.0066)),((.014,-.150,1.507),(.010,.014,.008),(.0022,.0010,.0010)),((.014,-.149,1.495),(.010,.014,.008),(.0022,.0010,.0004)),((.040,-.127,1.530),(.017,.020,.014),(.0024,-.0046,.0048)),((.033,-.134,1.553),(.016,.016,.0070),(0,-.0014,.0022)),((.037,-.136,1.516),(.007,.014,.013),(.0015,.0028,.0010))])
        sh('squint',[((.034,-.134,1.5565),(.016,.014,.0060),(0,-.0012,.0030)),((.050,-.118,1.566),(.010,.014,.012),(-.0020,-.0006,0)),((.032,-.138,1.592),(.018,.016,.0070),(0,-.0006,-.0022))])
        sh('browup',[((.030,-.140,1.5975),(.021,.020,.0100),(0,.0006,.0066)),((.028,-.138,1.622),(.026,.022,.018),(0,-.0004,.0036))])
        sh('browin',[((.012,-.144,1.5945),(.0095,.016,.0100),(0,.0004,.0056))]);sh('furrow',[((.014,-.144,1.5930),(.0100,.016,.0090),(-.0034,-.0014,-.0036))]);sh('sneer',[((.012,-.150,1.512),(.009,.014,.010),(.0006,-.0004,.0034)),((.0145,-.150,1.530),(.008,.014,.009),(.0012,-.0004,.0022))])
        def one(name,L):
            d=np.zeros((n,3))
            for c,r,m,mir in L:
                sel=np.ones(n)
                if abs(c[0])<1e-6:sel[s.lipk]=s.low_lip[s.lipk] if c[2]<1.5023 else 1-s.low_lip[s.lipk]
                for sx in((1,-1) if mir else (1,)):d+=(sel*g(b,np.array(c,float)*[sx,1,1],r))[:,None]*np.array(m,float)*[sx,1,1]
            i=np.nonzero(np.abs(d).sum(1)>1e-6)[0];s.D[name]=(i,d[i])
        lo=lambda z_:z_
        one('ooh',[((.026,-.138,1.5015),(.013,.018,.013),(-.0085,-.0050,0),1),((0,-.153,1.5080),(.016,.014,.0075),(0,-.0058,.0016),0),((0,-.152,1.4960),(.016,.014,.0075),(0,-.0058,-.0014),0)])
        one('eee',[((.027,-.138,1.5015),(.0125,.018,.011),(.0052,.0024,.0004),1),((0,-.153,1.5075),(.018,.014,.0065),(0,.0012,.0022),0),((0,-.152,1.4960),(.018,.014,.0070),(0,.0010,-.0028),0)])
        one('press',[((0,-.153,1.5070),(.024,.014,.0055),(0,.0022,-.0012),0),((0,-.152,1.4975),(.024,.014,.0055),(0,.0022,.0012),0)])
        one('eff',[((0,-.152,1.4960),(.018,.014,.0075),(0,.0050,.0030),0)]);one('lipup',[((0,-.153,1.5095),(.020,.014,.0085),(0,-.0008,.0042),0)]);one('lipdn',[((0,-.152,1.4945),(.018,.014,.0085),(0,-.0008,-.0042),0)])
        s.up=ss(-.4,.4,-(ph-phl))                                     # above or below the line where the lips meet
    def export(s,pre):
        o={pre+'v':s.v.astype(np.float32),pre+'wj':s.wj.astype(np.float32)}
        for k,L in s.lid.items():
            for n_,q in L.items():o[pre+'lid_%s_%s'%(k,n_)]=np.asarray(q)
        for k,(i,d) in s.D.items():m=np.abs(d).sum(1)>8e-6;o[pre+'D_'+k+'_i']=i[m].astype(np.int32);o[pre+'D_'+k+'_d']=d[m].astype(np.float32)
        return o
    @classmethod
    def read(cls,z,pre):
        s=cls.__new__(cls);s.v=z[pre+'v'].astype(np.float64);s.wj=z[pre+'wj'].astype(np.float64);s.lid={};s.D={}
        for n_ in z.files:
            if n_.startswith(pre+'lid_'):_,k,m=n_[len(pre):].split('_',2);q=z[n_];s.lid.setdefault(k,{})[m]=q if q.ndim else q.item()
            elif n_.startswith(pre+'D_') and n_.endswith('_i'):k=n_[len(pre)+2:-2];s.D[k]=(z[n_],z[pre+'D_'+k+'_d'].astype(np.float64))
        return s
    def shape(s,a,extra=None):
        """a: dict of amounts. jaw in degrees, blinkL/R 0..1 (below 0: wide open), the rest about 0..1. returns the still head with that face on it"""
        o=s.v.copy()
        for k,q in a.items():
            for m in((k,) if k in s.D else (k+'L',k+'R')):
                if m in s.D and abs(q)>1e-4:i,d=s.D[m];o[i]+=d*q
        j=a.get('jaw',0.)
        if abs(j)>1e-3:
            t=np.radians(j)*s.wj;c,n_=np.cos(t),np.sin(t);y=o[:,1]-TMJ[1];z=o[:,2]-TMJ[2];o[:,1]=TMJ[1]+y*c-z*n_*1.;o[:,2]=TMJ[2]+y*n_+z*c;o[:,1]-=.00025*j*s.wj
        gp=a.get('gazep',0.)
        for k in 'LR':
            L=s.lid[k];bl=a.get('blink'+k,a.get('blink',0.));bp=max(bl,0.);i=L['i'];p=o[i]-L['c'];an=np.radians(L['dth']*bp+L['wu']*(-11*min(bl,0)-.55*gp*(1-bp)+a.get('lidup',LIDUP)*(1-bp))-L['wl']*(gp*.30+a.get('liddn',LIDDN))*(1-bp));c,n_=np.cos(an),np.sin(an);f,z=-p[:,1],p[:,2];p[:,2]=z*c+f*n_;p[:,1]=-(f*c-z*n_)
            h=np.hypot(p[:,1],p[:,2]);t_=h+(np.minimum(h,L['hp'])-h)*L['fw']*bp;kk=np.where(-p[:,1]>0,t_/np.maximum(h,1e-6),1.);p[:,1]*=kk;p[:,2]*=kk
            r=np.linalg.norm(p,axis=1);gx,gz_=RE*np.sin(np.radians(a.get('gazey',0.))),-RE*np.sin(np.radians(gp));lim=RE+.0008+.0017*np.clip(1-np.hypot(p[:,0]-gx,p[:,2]-gz_)/(.0095*np.sin(np.radians(IRIS))/np.sin(np.radians(29.))),0,1)**.55;k_=L['near']&(r<lim)&(-p[:,1]>0)&~L['inn'];p=p*np.where(k_,np.maximum(1.,lim/np.maximum(r,1e-6)),1.)[:,None]
            # the corners too: over the pink tissue, not through it
            xs=p[:,0]*L['sx'];ry=np.hypot(p[:,1],p[:,2]);want=rho(xs)+.00055;k2=L['near']&(np.abs(xs)>.0085)&(np.abs(xs)<.0150)&(-p[:,1]>.0010)&(ry<want)&(ry>want-.0050);g_=np.where(k2,want/np.maximum(ry,1e-6),1.);g_=np.where(L['inn'],1.,g_);p[:,1]*=g_;p[:,2]*=g_
            r=np.linalg.norm(p,axis=1);sk=np.where(L['inn']&(-p[:,1]>0),np.minimum(1.,(RE-.0006)/np.maximum(r,1e-6)),1.);m_=ss(.02,.25,bp);p*=(1+(sk-1)*m_)[:,None];o[i]=L['c']+p
        return o
    def hinge(s,p,j):
        """the same turn for things bolted to the jaw (lower teeth, beard roots)"""
        t=np.radians(j);c,n_=np.cos(t),np.sin(t);q=p.copy();y=q[:,1]-TMJ[1];z=q[:,2]-TMJ[2];q[:,1]=TMJ[1]+y*c-z*n_-.00025*j;q[:,2]=TMJ[2]+y*n_+z*c;return q
# ---- things that live in the head
def eyeball(nr=54,ns=192,seed=3):
    """inner ball (white, iris, hole) and the clear skin over it. looks down -y, centre at 0"""
    al=np.radians(IRIS);rl=RE*np.sin(al);yl=RE*np.cos(al);rng=np.random.default_rng(seed);ph=np.linspace(0,2*np.pi,ns,endpoint=False)
    # inner: pupil centre -> iris -> limbus -> back
    rp=.0035*np.sin(al)/np.sin(np.radians(29.));R=[];K=[]
    for t in np.linspace(0,1,5):R.append((rp*t*.98,-(yl-.0042)));K.append(-1.)
    for t in np.linspace(0,1,26):r=rp+(rl*1.01-rp)*t;R.append((r,-(yl-.0016-.0011*np.sin(np.pi*t)*.8-.0006*(1-t))));K.append(t)
    for a in np.linspace(al,np.pi-.02,nr):R.append((RE*.9975*np.sin(a),-RE*.9975*np.cos(a)));K.append(2+(a-al))
    R=np.array(R);K=np.array(K);v=np.stack([R[:,0:1]*np.cos(ph),np.repeat(R[:,1:2],ns,1),R[:,0:1]*np.sin(ph)],-1).reshape(-1,3);m=len(R)
    q=np.array([[i*ns+j,(i+1)*ns+j,(i+1)*ns+(j+1)%ns,i*ns+(j+1)%ns] for i in range(m-1) for j in range(ns)],np.int32)
    # paint: fibres, a pale collar round the pupil, a dark rim
    def rad(n,amp):
        a=np.zeros(ns)
        for f in range(n,n*3):a+=np.cos(f*ph+rng.uniform(0,6.28))*rng.uniform(.3,1)/np.sqrt(n)
        return a*amp
    f1,f2,f3=rad(9,.5),rad(24,.5),rad(46,.5);C=np.zeros((m,ns,3))
    for i,k in enumerate(K):
        if k<0:C[i]=(.004,.004,.005)
        elif k<=1:
            fib=np.clip(.5+.55*(f1*(1-k)+f2*.8+f3*.55),0,1)[:,None];base=np.array([.020,.17,.52])*(1-fib)+np.array([.17,.50,.90])*fib;col=np.exp(-((k-.13)/.11)**2);base=base*(1-.55*col)+np.array([.72,.66,.42])*.55*col;rim=ss(.80,1.0,k);base=base*(1-.90*rim)+np.array([.010,.028,.060])*.90*rim;C[i]=base*(.35+.65*ss(0,.10,k))
        else:
            a=k-2;w=np.array([.88,.862,.835]);red=.55*np.clip(a*1.1-.25,0,1)*(.6+.4*np.abs(np.cos(ph)))[:,None];C[i]=w*(1-red*np.array([.06,.34,.36]));lim=np.exp(-(a/.075)**2);C[i]=C[i]*(1-.55*lim)+np.array([.10,.12,.15])*.55*lim
    # outer: cornea and film
    O=[]
    ry=RE*1.0004;bump=.00155
    for a in np.linspace(0,np.pi-.02,nr+26):r=ry+bump*np.clip(1-(a/(al*1.12))**2,0,1)**1.15;O.append((r*np.sin(a),-r*np.cos(a)))
    O=np.array(O);mo=len(O);vo=np.stack([O[:,0:1]*np.cos(ph),np.repeat(O[:,1:2],ns,1),O[:,0:1]*np.sin(ph)],-1).reshape(-1,3);qo=np.array([[i*ns+j,(i+1)*ns+j,(i+1)*ns+(j+1)%ns,i*ns+(j+1)%ns] for i in range(mo-1) for j in range(ns)],np.int32)
    return (v,q,C.reshape(-1,3)),(vo,qo)
_XC=np.array([-.0190,-.0160,-.0095,.0095,.0128,.0142,.0190]);_RC=np.array([.0079,.0081,.0089,.0087,.0066,.0042,.0020])
def rho(x,d=0.):
    """how far forward (from the axis through the ears) the wet part of the eye reaches at x (positive: towards the temple). beyond the ball it is the pink tissue in the corners"""
    a=np.sqrt(np.maximum(0,(RE+d)**2-x*x));b=np.interp(x,_XC,_RC)-4.*np.maximum(0,.0098-np.abs(x));k=.0005;h=np.clip(.5+.5*(a-b)/k,0,1);return b+(a-b)*h+k*h*(1-h)
def conj(nx=90,nt=40):
    """the pink corners of the eye. seen from the front, x towards the temple"""
    x=np.linspace(-.0172,.0142,nx);th=np.radians(np.linspace(-78,64,nt));r=rho(x,-.00022);r=np.where(np.abs(x)<.0092,r-.0004,r);r=r-.0011*ss(.0142,.0168,-x);v=np.stack([np.repeat(x[:,None],nt,1),-r[:,None]*np.cos(th)[None],r[:,None]*np.sin(th)[None]],-1)
    car=np.exp(-((x[:,None]+.0148)/.0018)**2-((np.degrees(th)[None]+13)/11.)**2);v[:,:,1]-=.0002*car;v=v.reshape(-1,3);q=np.array([[i*nt+j,(i+1)*nt+j,(i+1)*nt+j+1,i*nt+j+1] for i in range(nx-1) for j in range(nt-1) if min(abs(x[i]),abs(x[i+1]))>.0087],np.int32)
    n=ss(.0100,.0155,-x)[:,None];l=ss(.0112,.0134,x)[:,None];c=np.ones((nx,nt,1))*np.array([.72,.64,.59]);c=c*(1-n[...,None])+np.array([.62,.25,.20])*n[...,None];c=c*(1-l[...,None])+np.array([.64,.36,.31])*l[...,None];c=c*(1-.35*car[...,None])+np.array([.55,.17,.13])*.35*car[...,None];return v,q,c.reshape(-1,3)
def tear(bl,gp,nx=60,nk=8):
    """the line of water along the lower lid"""
    x=np.linspace(-.0148,.0126,nx);tl=lidline(x,_L);tu=lidline(x,_U);tm=tl+.16*(tu-tl);t=np.radians(tl+(tm-tl)*max(bl,0)-gp*.30*(1-max(bl,0))+.9);r=rho(x)+.00012;c=np.stack([x,-r*np.cos(t),r*np.sin(t)],1);a=np.linspace(0,2*np.pi,nk,endpoint=False);R=.00034*np.clip(np.minimum(x+.0150,.0128-x)/.002,.15,1);N=np.stack([0*x,-np.cos(t),np.sin(t)],1);B=np.stack([0*x,np.sin(t),np.cos(t)],1);v=c[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]*.8+np.sin(a)[None,:,None]*B[:,None]);q=np.array([[i*nk+j,(i+1)*nk+j,(i+1)*nk+(j+1)%nk,i*nk+(j+1)%nk] for i in range(nx-1) for j in range(nk)],np.int32);return v.reshape(-1,3),q
def teeth(D):
    d=np.load(D+'/Jaw-Realistic_0.npz');v=d['v'].astype(float);n=d['n'].astype(int);l=d['l'];s=np.concatenate([[0],np.cumsum(n)[:-1]]);p=np.arange(len(v))
    def find(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,k in zip(s,n):
        r=find(l[a])
        for j in range(1,k):p[find(l[a+j])]=r
    R=np.array([find(i) for i in range(len(v))]);gum=np.zeros(len(v),bool);low=np.zeros(len(v))
    for r in np.unique(R):
        k=R==r
        if k.sum()>1000:gum|=k;low[k]=1-ss(-.0060,.0040,v[k,2])
        else:low[k]=float(v[k,2].min()<-.009)
    c=np.where(gum[:,None],np.array([.44,.125,.115]),np.array([.86,.82,.70]));w=v*np.array([1.20,1.02,1.10])+np.array([0,-.1452+.0338*1.02,1.4990]);from pv import quads
    return w,quads(l,n),c,low
