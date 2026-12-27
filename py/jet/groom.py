"""the mullet, the beard, the moustache, the brows, the lashes. roots on his skin, guides combed by hand, the rest grown between them"""
import numpy as np,ctypes,os
from morph import *
from actor import *
_H=ctypes.CDLL(os.environ.get('JETHAIR',os.path.dirname(os.path.abspath(__file__))+'/libhair.so'));_f=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float));_i=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int));C=lambda a:np.ascontiguousarray(a,np.float32);cf=ctypes.c_float
SC=np.array([0,-.045,1.600])
def sph(b):
    p=b-SC;return np.degrees(np.arctan2(np.abs(p[:,0]),-p[:,1])),np.degrees(np.arctan2(p[:,2],np.hypot(p[:,0],p[:,1])))
HL=np.array([(0,31),(18,30.5),(34,28.5),(46,23),(55,12),(60,-3),(66,-14),(73,-16),(78,-10),(82,5),(95,10),(106,5),(113,-18),(122,-34),(148,-45),(180,-47.5)],float)
def onear(b):return (np.abs(b[:,0])>.0765)&(b[:,1]>-.083)&(b[:,1]<.004)&(b[:,2]>1.522)&(b[:,2]<1.612)
def scalp(b):
    ph,ps=sph(b);l=np.interp(ph,HL[:,0],HL[:,1]);return ss(-1.5,3.5,ps-l)*(b[:,2]>1.445)*(~onear(b))
def beard(b):
    """0..1 how thick it grows there"""
    x,y,z=np.abs(b[:,0]),b[:,1],b[:,2]
    top=np.interp(x,[0,.026,.034,.044,.056,.064,.071,.080],[1.4958,1.4958,1.512,1.519,1.530,1.545,1.565,1.575])       # the line across the cheek
    w=ss(.004,-.004,z-top)*(1-ss(-.052,-.040,y))
    bot=np.interp(-y,[.04,.06,.09,.11,.13],[1.470,1.452,1.432,1.430,1.432]);w*=ss(-.006,.004,z-bot)
    lip=ss(1.4918,1.4934,z)*ss(1.5125,1.5110,z)*ss(.0290,.0265,x)*(y<-.125);w*=1-lip
    w=w*(1-.45*np.exp(-((x-.0170)/.005)**2-((z-1.4850)/.0050)**2)*(y<-.13))*(1+2.6*np.exp(-((z-1.4845)/.0090)**2)*ss(.034,.026,x)*(y<-.12))                                                 # the bare spots either side under the lip
    return np.clip(w,0,3)*(z<1.60)*(y>-.17)*(z>1.42)*(~onear(b))
def tache(b):
    x,y,z=np.abs(b[:,0]),b[:,1],b[:,2];return ss(1.5095,1.5110,z)*ss(1.5225,1.5200,z+.20*np.clip(x-.018,0,.02))*ss(.0375,.0320,x)*(y<-.130)*(1-.55*np.exp(-(x/.0030)**2))
def inside_mouth(b,n):
    """skin that looks backwards, or sits well behind the lips"""
    x=np.abs(b[:,0]);yo=np.interp(x,[0,.018,.023,.026,.0305,.034],[-.150,-.147,-.142,-.138,-.136,-.133]);return (x<.036)&(b[:,2]>1.462)&(b[:,2]<1.535)&(b[:,1]<-.05)&(((n[:,1]>-.15)&(b[:,2]>1.488))|((n[:,1]>-.12)&(b[:,2]>1.468))|(b[:,1]>yo+.012))
class Skin:
    """somewhere to plant things: positions come from the still head (his shape, big), masks from the base"""
    def __init__(s,b,v,q):
        s.b,s.v,s.q=b.astype(float),v.astype(float),q;s.t=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);a=s.v[s.t];s.n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);s.A=np.linalg.norm(s.n,axis=1)/2;nb=np.cross(s.b[s.t[:,1]]-s.b[s.t[:,0]],s.b[s.t[:,2]]-s.b[s.t[:,0]]);s.A=s.A*(~inside_mouth(s.b[s.t].mean(1),nz(nb)))
    def plant(s,mask,n,seed=0):
        r=np.random.default_rng(seed);w=s.A*mask(s.b[s.t].mean(1));cs=np.cumsum(w);k=np.searchsorted(cs,(np.arange(n)+r.random(n))/n*cs[-1]);k=np.minimum(k,len(cs)-1);u,v=r.random(n),r.random(n);f=u+v>1;u[f],v[f]=1-u[f],1-v[f];B=np.stack([1-u-v,u,v],1);T=s.t[k];return dict(T=T,B=B,b=(s.b[T]*B[:,:,None]).sum(1),p=(s.v[T]*B[:,:,None]).sum(1),n=s.n[k]/np.linalg.norm(s.n[k],axis=1,keepdims=True))
def nz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def balls():
    """what the hair must not go through, on the still figure: (name of the bone it moves with, centre, radii)"""
    k=1.13;h=lambda c:HP+(np.array(c,float)-HP)*k
    L=[('head',h((0,-.044,1.6005)),np.array([.0765,.0995,.0830])*k),('head',h((0,-.088,1.548)),np.array([.058,.058,.088])*k),('head',h((0,-.100,1.490)),np.array([.050,.044,.036])*k)]
    for sx in(1,-1):L+=[('head',h((sx*.081,-.036,1.571)),np.array([.011,.021,.032])*k),('chest',np.array([sx*.150,.014,1.366]),np.array([.080,.074,.066])),('chest',np.array([sx*.072,.022,1.402]),np.array([.074,.052,.042]))]
    L+=[('neck2',np.array([0,-.016,1.470]),np.array([.066,.070,.085])),('neck1',np.array([0,.000,1.425]),np.array([.072,.072,.060])),('chest',np.array([0,.012,1.285]),np.array([.185,.112,.135]))]
    return L
def packballs(L,T=None):
    o=[]
    for n,c,r in L:
        A=np.diag(1/r)
        if T is not None:M=T[n];c=(M@np.append(c,1))[:3];A=A@M[:3,:3].T
        o.append(np.concatenate([c,A.ravel(),[1.]]))
    return C(np.array(o))
def clear(p,L,lay):
    """push points out of the balls by a layer"""
    for n,c,r in L:
        a=(p-c)/r;l=np.linalg.norm(a,axis=1)+1e-9;g=a/r;gl=np.linalg.norm(g,axis=1)/l+1e-9;d=(l-1)/gl-lay;k=d<0;p[k]-=((g/l[:,None])/gl[:,None])[k]*d[k][:,None]
    return p
def comb(R,L_,m,field,lay,BL,start,turn):
    """walk every guide outwards. field(p,s,root)->where the comb goes; turn: how quickly it obeys"""
    p=R['p'].copy();d=nz(start);n=len(p);o=np.zeros((n,m,3));o[:,0]=p;sg=L_/(m-1)
    for k in range(1,m):
        s=k/(m-1);t=nz(field(p,s,R));kp=turn(s,R);kp=kp[:,None] if np.ndim(kp) else kp;d=nz(d*(1-kp)+t*kp);p=p+d*sg[:,None];p=clear(p,BL,lay*(min(1,s*3.0)));d=nz(p-o[:,k-1]);p=o[:,k-1]+d*sg[:,None];o[:,k]=p
    return o
