from groom import *
from groom import _H,_f,_i
def rnd(n,k,seed):return np.random.default_rng(seed).random((n,k)) if k>1 else np.random.default_rng(seed).random(n)
def mullet1(S_,ng=950,m=20,seed=5):
    """business in front: a fringe that falls to the brows, feathered back over the ears. party behind: down past the shoulders"""
    R=S_.plant(scalp,ng,seed);BL=balls();ph,ps=sph(R['b']);sx=np.sign(R['b'][:,0]+1e-9);r=rnd(ng,4,seed+1);x=R['b'][:,0]
    y=R['b'][:,1];topf=ss(.036,.004,y)*ss(34,50,ps);front=np.maximum(ss(60,40,ph)*ss(14,24,ps),topf);side=ss(44,60,ph)*(1-ss(110,124,ph))*(1-ss(48,60,ps));back=np.clip(ss(98,118,ph),0,1)*(1-topf)
    f=front*(1-back);s_=side*(1-f)*(1-back);b=np.clip(1-f-s_,0,1);J=rnd(ng,3,seed+7)*.44;pick=np.argmax(np.stack([f,s_,b],1)+J,1);f,s_,b=(np.where(pick==k,1.,0.) for k in range(3));sb=ss(58,63,ph)*ss(77,72,ph)*ss(16,6,ps)                          # the sideburn runs into the beard
    far=ss(-.105,-.020,y)                                               # how far behind the hairline a fringe hair starts
    tm=ss(.030,.060,np.abs(x))*ss(-.105,-.060,y);L=f*(.074+.062*far*(1-.55*tm)-.010*tm+.014*r[:,0])+s_*(.050+.016*ss(8,40,ps)+.014*r[:,0])+b*((.112+.175*ss(94,130,ph))*(1-ss(56,74,ps))+.205*ss(56,74,ps)+.045*r[:,0]);L=L*(1-sb)+.034*sb
    lay=np.array(f*((.007+.012*r[:,1]+.006*far)*(1-.55*tm))+s_*(.005+.010*r[:,1])+b*(.004+.015*r[:,1]))*(1-sb*.8);part=.012
    side_=np.where(x>part,1.,-1.);dp=np.clip(np.abs(x-part)/.06,0,1)
    def field(p,s,R_):
        F=np.stack([side_*(.16+.30*dp-.25*s*dp-.10*tm),(-.80*(1-.55*dp*(1-far))+.55*s+.25*dp*s)*(1-tm)+tm*(.15+.75*s),(.02-1.75*s*(1-.35*far))*(1-tm)+tm*(-.35-.75*s)],1);SD=np.stack([sx*(.24-.30*s),1.05-.15*s+0*x,-.42-.62*s+0*x],1);BK=np.stack([sx*(.16*(1-s))-1.2*x*s,.42*np.clip(1-2.8*s,0,1)+.02+0*x,-.62-1.0*s+0*x],1);BR=np.stack([sx*.02,-.10+0*x,-1+0*x],1)
        fw=(1-ss(100,128,ph))*(1-ss(66,80,ps));BK=BK*(1-fw[:,None])+np.stack([sx*(.10-.16*s),1.0-.35*s+0*x,-.30-.80*s+0*x],1)*fw[:,None];d=F*f[:,None]+SD*s_[:,None]+BK*b[:,None];return d*(1-sb[:,None])+BR*sb[:,None]
    st=R['n']*((f*(.85-.40*tm)+s_*.55+b*.50)*(1-sb)+.18)[:,None]+np.stack([side_*.20*f*(1-tm),-.55*f*(1-tm)+.25*f*tm+.35*s_+.20*b,.10*f-.10*s_-.20*b-.55*sb],1)
    turn=lambda s,R_:(.20+.24*s)*(f*.95+s_*1.0+b*1.0)+.5*sb
    G=comb(R,L,m,field,lay,BL,st,turn)
    # a little wave in the long part
    k=np.arange(m)/(m-1);w=.0045*b[:,None]*ss(.15,.6,k)[None]*np.sin(k[None]*L[:,None]/.105*6.28+r[:,2:3]*2.2);G[:,:,0]+=w;G[:,:,1]+=w*.5*np.cos(r[:,3:4]*6)
    seg=np.linalg.norm(np.diff(G,axis=1),axis=2);stiff=np.zeros((ng,m));bend=np.zeros((ng,m))
    st0=f*.034*(1-.62*tm)+s_*.045+b*.008;stiff=(st0[:,None]*np.exp(-k[None]*(f*1.6+s_*1.6+b*7.)[:,None]))+.5*sb[:,None]*.6;stiff[:,:2]=1;stiff[:,2]=np.maximum(stiff[:,2],.25);bend=(f*.085*(1-.55*tm)+s_*.10+b*.017+sb*.3)[:,None]*(1-.70*k[None])
    return dict(R=R,G=G,L=L,stiff=stiff,bend=bend,seg=seg,lay=lay[:,None]*np.minimum(1,k[None]*3),kind=np.stack([f,s_,b,sb],1),BL=BL)
def mullet(S_,ng=1050,m=22,seed=5):
    """look 2. business in front: one big swoop up off the forehead and back over the top, tight over the ears. party behind: down past the shoulders"""
    R=S_.plant(scalp,ng,seed);BL=balls();ph,ps=sph(R['b']);sx=np.sign(R['b'][:,0]+1e-9);r=rnd(ng,4,seed+1);x=R['b'][:,0];y=R['b'][:,1];K=HS/1.13
    topf=ss(.040,.006,y)*ss(34,50,ps);front=np.maximum(ss(60,40,ph)*ss(14,24,ps),topf);side=ss(44,60,ph)*(1-ss(110,124,ph))*(1-ss(48,60,ps));back=np.clip(ss(98,118,ph),0,1)*(1-topf)
    f=front*(1-back);s_=side*(1-f)*(1-back);b=np.clip(1-f-s_,0,1);J=rnd(ng,3,seed+7)*.30;pick=np.argmax(np.stack([f,s_,b],1)+J,1);f,s_,b=(np.where(pick==k,1.,0.) for k in range(3));sb=ss(58,63,ph)*ss(77,72,ph)*ss(16,6,ps)
    far=ss(-.105,.010,y)                                                # 0 at the hairline over the forehead, 1 on the crown
    tm=ss(.034,.064,np.abs(x))*ss(-.105,-.050,y);sw=.30               # the temples; and the whole swoop leans to his left
    L=f*(.126-.040*far-.026*tm+.020*r[:,0])+s_*(.046+.014*ss(8,40,ps)+.010*r[:,0])+b*((.112+.175*ss(94,130,ph))*(1-ss(56,74,ps))+.205*ss(56,74,ps)+.045*r[:,0]);L=(L*(1-sb)+.030*sb)*K
    lay=(f*((.029-.014*far+.011*r[:,1])*(1-.6*tm))+s_*(.004+.006*r[:,1])+b*(.006+.016*r[:,1]))*(1-sb*.8)*K
    def field(p,s,R_):
        up=1-ss(.04,.36,s);bk=ss(.02,.38,s);dn=ss(.42,1.,s)
        F=np.stack([sw*(.35+.65*bk)-x*3.0*(1-bk),-.55*(1-far)*(1-ss(.0,.22,s))+1.15*bk+0*x,.80*up+.10-.62*dn+0*x],1);FT=np.stack([sx*(.10-.25*s),.95+.2*s+0*x,.35*(1-s*2.2)+0*x],1);F=F*(1-tm[:,None])+FT*tm[:,None]
        SD=np.stack([sx*(.20-.30*s),1.10-.15*s+0*x,-.30-.62*s+0*x],1);BK=np.stack([sx*(.16*(1-s))-1.2*x*s,.42*np.clip(1-2.8*s,0,1)+.02+0*x,-.62-1.0*s+0*x],1);BR=np.stack([sx*.02,-.10+0*x,-1+0*x],1)
        fw=(1-ss(100,128,ph))*(1-ss(66,80,ps));BK=BK*(1-fw[:,None])+np.stack([sx*(.10-.16*s),1.0-.35*s+0*x,-.30-.80*s+0*x],1)*fw[:,None];d=F*f[:,None]+SD*s_[:,None]+BK*b[:,None];return d*(1-sb[:,None])+BR*sb[:,None]
    st=R['n']*((f*.60+s_*.50+b*.50)*(1-sb)+.18)[:,None]+np.stack([sw*.25*f,(-.55*(1-far)*(1-tm)+.45*tm)*f+.40*s_+.20*b,.55*f*(1-.6*tm)-.10*s_-.20*b-.55*sb],1)
    turn=lambda s,R_:(.26+.22*s)*(f*1.0+s_*1.0+b*.90)+.5*sb
    G=comb(R,L,m,field,lay,BL,st,turn)
    k=np.arange(m)/(m-1);w=.0045*b[:,None]*ss(.15,.6,k)[None]*np.sin(k[None]*L[:,None]/.105*6.28+r[:,2:3]*2.2);G[:,:,0]+=w;G[:,:,1]+=w*.5*np.cos(r[:,3:4]*6)
    seg=np.linalg.norm(np.diff(G,axis=1),axis=2)
    st0=f*.46*(1-.35*tm)+s_*.20+b*.008;stiff=(st0[:,None]*np.exp(-k[None]*(f*.8+s_*1.6+b*7.)[:,None]))+.5*sb[:,None]*.6;stiff[:,:2]=1;stiff[:,2]=np.maximum(stiff[:,2],.25);bend=(f*.30*(1-.4*tm)+s_*.14+b*.017+sb*.3)[:,None]*(1-.55*k[None])
    return dict(R=R,G=G,L=L,stiff=stiff,bend=bend,seg=seg,lay=lay[:,None]*np.minimum(1,k[None]*3),kind=np.stack([f,s_,b,sb],1),BL=BL)
def whiskers(S_,ng=520,m=12,seed=9):
    """the beard: short on the cheek, a good four inches off the chin, wiry"""
    R=S_.plant(lambda b:beard(b),ng,seed);BL=[q for q in balls()];x,y,z=(R['b'][:,k] for k in range(3));ax=np.abs(x);sx=np.sign(x+1e-9);r=rnd(ng,4,seed+1)
    chin=np.exp(-(ax/.034)**2)*ss(1.500,1.480,z);jaw=ss(1.515,1.480,z);L=(.013+.013*jaw+.015*chin+.005*r[:,0])*HS/1.13;L*=ss(1.565,1.535,z)*.55+.45;under=ss(1.462,1.446,z);L=L*(1-.25*under);soul=np.exp(-((z-1.4860)/.0085)**2)*ss(.034,.027,ax)*(y<-.12);L=L*(1-soul)+soul*(.012+.007*r[:,2])
    lay=.004+.010*r[:,1]
    def field(p,s,R_):return np.stack([sx*(.30-.42*s)*(1-chin)-x*4.*s*jaw,-.42*(1-s)-.12*chin+0*x,-1.05-.6*s+0*x],1)
    G=comb(R,L,m,field,lay,BL[:3],R['n']*(.9+.5*soul)[:,None]+np.stack([0*x,-.15-.2*soul,-.55+.1*soul],1),lambda s,R_:.26+.12*s-.06*soul);k=np.arange(m)/(m-1);seg=np.linalg.norm(np.diff(G,axis=1),axis=2)
    stiff=np.repeat((.085*np.exp(-k*1.3))[None],ng,0);stiff[:,:2]=1;stiff[:,2]=.6;bend=np.repeat((.20*(1-.5*k))[None],ng,0);return dict(R=R,G=G,L=L,stiff=stiff,bend=bend,seg=seg,lay=lay[:,None]*np.minimum(1,k[None]*3),kind=np.stack([chin,jaw,under,0*x],1),BL=BL)
def lipbrush(S_,ng=150,m=8,seed=15):
    R=S_.plant(tache,ng,seed);x=R['b'][:,0];z=R['b'][:,2];sx=np.sign(x+1e-9);ax=np.abs(x);r=rnd(ng,3,seed+1);L=(.0075+.0135*ss(.005,.028,ax)+.002*r[:,0])*HS/1.13;field=lambda p,s,R_:np.stack([sx*(.75+.35*ss(.004,.02,ax))*(1-.2*s),-.22*(1-s)+.30*s*ss(.015,.03,ax),-.50-.30*s+0*x],1)
    G=comb(R,L,m,field,.002+.004*r[:,1],balls()[1:2],R['n']*.9+np.stack([sx*.35,0*x,-.35+0*x],1),lambda s,R_:.34);k=np.arange(m)/(m-1);seg=np.linalg.norm(np.diff(G,axis=1),axis=2);stiff=np.repeat((.5*np.exp(-k*.6))[None],ng,0);stiff[:,:2]=1;return dict(R=R,G=G,L=L,stiff=stiff,bend=np.full((ng,m),.4),seg=seg,lay=np.zeros((ng,m)),kind=np.zeros((ng,4)),BL=balls())
def growfrom(S_,g,mask,n,m2,seed,clump,tight,amp,freq,lenv,fly=.05,mix=0.):
    """n hairs between the guides. clump: how many locks"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed);H=S_.plant(mask,n,seed);t=cKDTree(g['R']['p']);d,i=t.query(H['p'],3);K=g['kind']
    if mix>0:
        # where the hair parts, some of it lies the other way, so no skin shows
        d,i=t.query(H['p'],14);dk=np.abs(K[i]-K[i[:,:1]]).sum(2)>.5;has=dk.any(1);swap=has&(r.random(n)<mix*np.clip(1-(d[np.arange(n),dk.argmax(1)]-d[:,0])/.016,0,1));j=dk.argmax(1);lead=np.where(swap,j,0);first=i[np.arange(n),lead];same=np.abs(K[i]-K[first][:,None]).sum(2)<.5;o=np.argsort(np.where(same,d,9.),1,kind='stable')[:,:3];i=np.take_along_axis(i,o,1);d=np.take_along_axis(d,o,1)
    # never mix a fringe hair with a mullet hair
    df=np.abs(K[i]-K[i[:,:1]]).sum(2);w=1/(d+.0012)**1.6*np.exp(-df*5);w/=w.sum(1,keepdims=True)
    lead=np.arange(n);cl=r.choice(n,min(clump,n),replace=False);_,j=cKDTree(H['p'][cl]).query(H['p'],2);pick=np.where(r.random(n)<.82,0,1);ci=cl[j[np.arange(n),pick]];ci[cl]=cl
    fl=r.random(n)<fly;tg=np.clip(r.normal(tight,.10,n),0,.93);tg[fl]=0;a=amp*(.5+r.random(n));a[fl]*=3.2;lf=np.clip(1-lenv*r.random(n)**1.7,.3,1)
    return dict(p=C(H['p']),b=H['b'],n=H['n'],T=H['T'],B=H['B'],gi=np.ascontiguousarray(i,np.int32),gw=C(w),ci=np.ascontiguousarray(ci,np.int32),cl=C(tg),amp=C(a),fr=C(freq*(.7+.6*r.random(n))),lf=C(lf),rnd=C(r.random((n,6))*6.2832),m2=m2,fly=fl,tone=r.normal(0,1,n),lt=r.normal(0,1,n)[ci],kind=(K[i]*w[:,:,None]).sum(1))
def fill(h,G,Hm,root=None):
    n=len(h['p']);o=np.zeros((n,h['m2'],3),np.float32);g=C(G);rt=C(h['p'] if root is None else root);Hm=C(Hm)
    _H.fill(n,h['m2'],_f(o),G.shape[1],_f(g),_i(h['gi']),_f(h['gw']),_f(rt),_f(Hm),_i(h['ci']),_f(h['cl']),_f(h['amp']),_f(h['fr']),_f(h['lf']),_f(h['rnd']),cf(0),cf(0));return o
def simstep(g,P,O,H0,H1,B0,B1,nsub=20,grav=9.8,drag=1.6,fric=.35,wind=(0,0,0),gust=0.,t=0.,dt=1/30.,c0=14.,c1=2.6):
    n,m=P.shape[:2];w=C(wind);_H.step(n,m,_f(P),_f(O),_f(g['_G']),_f(H0),_f(H1),_f(g['_s']),_f(g['_b']),_f(g['_l']),_f(g['_y']),len(B0),_f(B0),_f(B1),nsub,cf(grav),cf(drag),cf(fric),_f(w),cf(gust),cf(t),cf(dt),cf(c0),cf(c1))
def ready(g):
    n,m=g['G'].shape[:2];g['_G']=C(g['G']);g['_s']=C(g['stiff']);g['_b']=C(g['bend']);g['_l']=C(np.hstack([g['seg'],g['seg'][:,-1:]]));g['_y']=C(g['lay']);return g
