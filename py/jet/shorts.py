"""everything on him that is too short to swing: brows, lashes, fuzz on the cheeks, hair on the arms and the chest. each hair is kept in the frame of the little triangle it stands on"""
from style import *
from face import *
def frame(v,T):
    a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]];e=nz(b-a);n=nz(np.cross(b-a,c-a));return np.stack([e,np.cross(n,e),n],1)               # rows
def bow(d0,d1,L,m,curl=None,r=None):
    """a hair that starts along d0 and ends along d1"""
    s=np.linspace(0,1,m)[None,:,None];d=nz(d0[:,None]*(1-s)+d1[:,None]*s);p=np.concatenate([np.zeros((len(L),1,3)),np.cumsum(d[:,:-1]*(L[:,None,None]/(m-1)),1)],1)
    if curl is not None:k=np.arange(m)/(m-1);p+=(curl*k**1.3)[None,:,None]*np.sin(k[None,:,None]*5+r[:,None,:3]*6.28)
    return p
def keepset(v,R,P,rad,tone):F=frame(v,R['T']);return dict(T=R['T'].astype(np.int32),B=R['B'].astype(np.float32),off=np.einsum('nmk,njk->nmj',P,F).astype(np.float32),rad=rad.astype(np.float32),tone=tone.astype(np.float32))
def brows(S_,n=1900):
    def mask(b):
        x,y,z=np.abs(b[:,0]),b[:,1],b[:,2];zc=np.interp(x,[.008,.016,.028,.040,.050,.056],[1.5925,1.5950,1.5985,1.6000,1.5965,1.5925])-.0030;w=np.interp(x,[.007,.012,.030,.045,.057],[.0040,.0062,.0052,.0036,.0014])*1.32;return np.clip(1-np.abs(z-zc)/w,0,1)**.5*(y<-.09)*(x>.0085)*(x<.058)
    R=S_.plant(mask,n,41);x=np.abs(R['b'][:,0]);sx=np.sign(R['b'][:,0]);r=rnd(n,4,42);u=ss(.008,.050,x);up=(1.25-1.7*u);z0=R['b'][:,2];d0=np.stack([sx*(.35+.8*u),-.35+.0*x,up],1)+R['n']*.55;d1=np.stack([sx*(1.0+.0*u),.25*u,.45-1.05*u],1)+R['n']*.10;L=(.0085+.0045*np.sin(np.pi*np.clip(u,0,1))+.003*r[:,0])*1.28;return keepset(S_.v,R,bow(nz(d0+.70*(r[:,1:4]-.5)),nz(d1+.70*(r[:,1:4]-.5)),L,7),8.6e-5*(.75+.5*r[:,1]),r[:,0]*2-1)
def lashes(S_,F):
    """found on the edge of the lid, fanned out"""
    from scipy.spatial import cKDTree
    out=[];b,v,q=S_.b,S_.v,S_.q;inv=lambda p:p
    first=np.full(len(b),-1);first[q.ravel()[::-1]]=np.repeat(np.arange(len(q)),4)[::-1]
    raw_=F.v;res=[]
    for k,sx in(('L',1),('R',-1)):
        c=EYE*np.array([sx,1,1]);r=np.random.default_rng(50+sx)
        for upp,n,L0 in((1,250,.0118),(0,110,.0050)):
            xs=(np.linspace(-.0118,.0128,n)+r.normal(0,.0001,n))*EK;th=np.radians(lidline(xs,_U_) + 1.5 if upp else lidline(xs,_L_)-1.5);rr=RE+.0011;f=np.sqrt(np.maximum(1e-8,rr**2-xs**2))
            tgt=c+np.stack([xs*sx,-f*np.cos(th),f*np.sin(th)],1);sel=np.nonzero((np.linalg.norm(raw_-c,axis=1)<RE+.0045)&(raw_[:,1]<c[1]))[0];_,j=cKDTree(raw_[sel]).query(tgt);i=sel[j];Q=q[first[i]];T=np.array([[a for a in t if a!=vv][:2] for t,vv in zip(Q,i)]);T=np.column_stack([i,T]);n_=len(i);u=np.linspace(-1,1,n)
            fan=sx*(.10+.75*u);d0=nz(np.stack([fan,np.full(n_,-1.),np.full(n_,-.10 if upp else -.35)],1)+.10*r.normal(size=(n_,3)));d1=nz(np.stack([fan*1.15,np.full(n_,-.55),np.full(n_,1.05 if upp else -.75)],1)+.10*r.normal(size=(n_,3)));L=L0*(.72+.45*np.cos(u*1.2)+.18*r.random(n_));res.append((T,bow(d0,d1,L,8)))
    T=np.vstack([a for a,_ in res]);P=np.vstack([p for _,p in res]);n=len(T);return keepset(S_.v,dict(T=T,B=np.tile([[1.,0,0]],(n,1))),P,np.full(n,6.4e-5),np.random.default_rng(5).random(n)*2-1)
from face import _U as _U_,_L as _L_
def nobrow(b):
    x,z=np.abs(b[:,0]),b[:,2];zc=np.interp(x,[.008,.016,.028,.040,.050,.056],[1.5925,1.5950,1.5985,1.6000,1.5965,1.5925]);return 1-np.exp(-((z-zc)/.0075)**4)*(x>.004)*(x<.062)*(b[:,1]<-.08)
def fuzz(S_,n=400):
    m=lambda b:nobrow(b)*((b[:,2]>1.44)&(b[:,1]<-.035)&(b[:,2]<1.66))*(1-np.exp(-(((np.abs(b[:,0])-.0329)/.020)**2+((b[:,2]-1.5737)/.0115)**2))*(b[:,1]<-.10))*(1-ss(.0340,.0310,np.abs(b[:,0]))*ss(1.4800,1.4830,b[:,2])*ss(1.5170,1.5140,b[:,2]))+.8*onear(b)
    R=S_.plant(m,n,61);x=R['b'][:,0];z=R['b'][:,2];r=rnd(n,4,62);d0=R['n']*.75+np.stack([np.sign(x)*.35,0*x+.1,-.55+0*x],1);d1=R['n']*.25+np.stack([np.sign(x)*.45,0*x+.2,-.9+0*x],1);return keepset(S_.v,R,bow(nz(d0+.5*(r[:,1:4]-.5)),nz(d1+.5*(r[:,1:4]-.5)),.0013+.0016*r[:,0],4),np.full(n,.75e-5),r[:,0])
def arms(S_,rg,W,n=1500):
    f=np.isin(np.arange(W.shape[1]),[rg.names.index('farm.L'),rg.names.index('farm.R')]);u=np.isin(np.arange(W.shape[1]),[rg.names.index('uarm.L'),rg.names.index('uarm.R')]);wv=W[:,f].sum(1)+.22*W[:,u].sum(1);wt=wv[S_.t].mean(1);A=S_.A.copy();S_.A=A*wt*(np.abs(S_.b[S_.t].mean(1)[:,0])>.17)
    R=S_.plant(lambda b:np.ones(len(b)),n,71);S_.A=A;r=rnd(n,4,72);sx=np.sign(R['b'][:,0]);ax=nz(np.stack([sx*.39,np.full(n,-.27),np.full(n,-.915)],1));out_=np.stack([sx*.4,np.full(n,.45),0*sx],1);d0=R['n']*.62+ax*.8+out_*.25;d1=R['n']*.22+ax*.9+out_*.55;return keepset(S_.v,R,bow(nz(d0+.6*(r[:,1:4]-.5)),nz(d1+.6*(r[:,1:4]-.5)),.006+.009*r[:,0],7,.0012,r),np.full(n,2.1e-5),r[:,0]*2-1)
def chest(S_,n=12):
    m=lambda b:np.exp(-((b[:,0]/.062)**2+((b[:,2]-1.300)/.062)**2))*(b[:,1]<-.03);R=S_.plant(m,n,81);r=rnd(n,4,82);x=R['b'][:,0];d0=R['n']*.8+np.stack([-x*6,0*x,-.6+0*x],1);d1=R['n']*.4+np.stack([-x*10,0*x,-.8+.4*(r[:,1])],1);return keepset(S_.v,R,bow(nz(d0+.9*(r[:,1:4]-.5)),nz(d1+1.1*(r[:,1:4]-.5)),.014+.016*r[:,0],9,.0050,r),np.full(n,4.6e-5),r[:,0]*2-1)
def corners(S_,n=3400):
    """the beard closes in round the lower lip: an uneven edge, higher towards the corners of the mouth"""
    r0=np.random.default_rng(90)
    def m(b):
        x=np.abs(b[:,0]);jag=.0011*np.sin(b[:,0]*1900+1.)+.0008*np.sin(b[:,0]*4300+2.);zu=1.4928+.0082*np.clip(x/.0270,0,1.15)**2.3+jag;return ss(1.4885,1.4905,b[:,2])*ss(zu+.0008,zu-.0008,b[:,2])*(b[:,1]<-.118)*ss(.0345,.0325,x)*(b[:,2]<1.5020)*(1+1.2*ss(.010,.024,x))
    R=S_.plant(m,n,91);r=rnd(n,4,92);x=R['b'][:,0];sx=np.sign(x);w=ss(.008,.024,np.abs(x))
    d0=R['n']*.75+np.stack([sx*.28*w,-.10+0*x,-.60-.1*r[:,1]],1);d1=R['n']*.12+np.stack([sx*.10*w,.02+0*x,-1.+0*x],1);L=.0072+.0060*r[:,0]+.002*w;return keepset(S_.v,R,bow(nz(d0+.7*(r[:,1:4]-.5)),nz(d1+.6*(r[:,1:4]-.5)),L,8,.0009,r),np.full(n,5.0e-5),r[:,0]*2-1)
def stand(v,s):
    """where those hairs are on a moved skin"""
    F=frame(v,s['T']);p=(v[s['T']]*s['B'][:,:,None]).sum(1);return (np.einsum('nmj,njk->nmk',s['off'],F)+p[:,None]).astype(np.float32)
