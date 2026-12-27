"""what he does. t: seconds of the clip, film time = 7.2 + t"""
import numpy as np,copy,re,os
from morph import ss
from actor import eul
T0=7.2;FPS=30;LEN=10.4;NF=312
HERE=os.path.dirname(os.path.abspath(__file__))
def key(K,sm=.030,ten=.5):
    """keys (t,v..) -> function: cubic through the keys, then a short blur so nothing starts or stops dead"""
    K=np.array(K,float);x,y=K[:,0],K[:,1:];h=1/480.;g=np.arange(-1.,LEN+1.,h);n=len(x);d=np.zeros_like(y)
    for i in range(1,n-1):
        a,b=(y[i]-y[i-1])/(x[i]-x[i-1]),(y[i+1]-y[i])/(x[i+1]-x[i]);w1,w2=2*(x[i+1]-x[i])+(x[i]-x[i-1]),(x[i+1]-x[i])+2*(x[i]-x[i-1]);d[i]=np.where(a*b>0,(w1+w2)/(w1/np.where(a*b>0,a,1)+w2/np.where(a*b>0,b,1)),0)   # no overshoot of its own: overshoot is drawn on purpose
    i=np.clip(np.searchsorted(x,g,'right')-1,0,n-2);u=np.clip((g-x[i])/(x[i+1]-x[i]),0,1)[:,None];H=(x[i+1]-x[i])[:,None];v=y[i]*(1+2*u)*(1-u)**2+d[i]*H*u*(1-u)**2+y[i+1]*u*u*(3-2*u)+d[i+1]*H*u*u*(u-1)
    if sm>0:k=np.exp(-.5*(np.arange(-int(4*sm/h),int(4*sm/h)+1)*h/sm)**2);k/=k.sum();m=len(k)//2;v=np.stack([np.convolve(np.pad(c,m,'edge'),k,'valid') for c in v.T],1)
    return lambda t:(lambda q,f:v[q]*(1-f)+v[q+1]*f)(*(lambda s:(int(s),s-int(s)))((min(max(t,-.99),LEN+.99)+1.)/h))
def wob(t,f,s):return (np.sin(6.2832*f*t+s)+.6*np.sin(6.2832*f*1.73*t+s*2.1)+.35*np.sin(6.2832*f*2.9*t+s*3.7))/1.95
# head: nod (+ down), turn (+ his left, our right), tip (+ his left shoulder)
HEAD=key([(-1,47,-47,-16),(0.00,47,-48,-17),(.17,55,-56,-21),(.27,54,-55,-20),(.41,24,-24,-9),(.53,-20,20,7),(.62,-37,41,15),(.72,-37,43,15),(.90,-27,33,10),(1.12,-12,21,5),(1.34,-3,13,1.5),(1.62,-7,19,3),(2.02,-8,20,3),(2.22,-6,22,2),(2.38,-12,30,1),(2.56,-9,40,0),(2.72,-1,45,-1),(2.92,2,45,-2),(3.20,-3,43,2),(3.55,-6,42,5),(3.86,-1,42,6),(4.02,-6,41,5),(4.20,-1,40,4),(4.46,-4,33,3),(4.78,-5,21,1),(5.06,-8,17,-1),(5.24,-3,18,-2),(5.40,-7,19,-1),(5.62,2,17,-3),(5.80,-4,19,-1),(6.02,-7,21,2),(6.22,-3,20,3),(6.46,1,17,0),(6.62,-5,18,-2),(6.80,-10,20,-3),(7.10,-7,20,-2),(7.45,-11,8,-4),(7.90,-13,0,-5),(8.35,-11,3,-3),(8.75,-5,14,1),(9.10,-3,18,3),(9.34,-2,19,4),(9.52,-10,17,8),(9.75,-7,18,7),(10.05,-4,19,4),(10.5,-5,19,3),(11.4,-5,19,3)],.024)
# chest: lean (+ forward), turn, tip; shoulders up/down (m)
BODY=key([(-1,22,-13,-4,-.004),(0,22,-13,-4,-.004),(.19,27,-16,-6,-.010),(.30,25,-14,-5,-.006),(.44,8,-3,-1,.010),(.58,-7,9,4,.022),(.74,-10,12,4,.018),(1.0,-5,8,2,.006),(1.6,0,3,0,.002),(2.2,0,4,0,.004),(2.40,-2,7,0,.010),(2.8,3,11,-1,.002),(3.3,1,11,1,.0),(3.9,2,11,2,.0),(4.5,1,8,1,.003),(5.05,-1,3,0,.010),(5.6,4,3,-1,.0),(6.1,1,5,1,.003),(6.5,4,3,0,.0),(6.85,-1,5,-1,.012),(7.3,0,3,-1,.002),(7.9,-3,-2,-2,.004),(8.5,-1,1,-1,.0),(9.1,1,4,1,.0),(9.5,-2,3,3,.010),(9.9,0,4,2,.002),(10.5,1,4,1,.0),(11.4,1,4,1,.0)],.045)
# who he looks at: 0 the lens, 1 his buddy (over there), 2 down at the bars, 3 the moon
LOOK=[(-1,2),(.60,0),(2.20,1),(4.28,0),(7.18,3),(8.30,0)]
BLINK=[(.22,.90,1.),(2.17,2.31,1.),(3.62,3.76,1.),(4.24,4.40,1.),(5.02,5.14,.9),(6.92,7.08,1.),(8.22,8.38,1.)]      # shut from, open from, how much
WINK=(9.42,9.80)
VIS=np.array(re.findall(r'\{([-\d.]+)f,([-\d.]+)f,([-\d.]+)f,([-\d.]+)f,([-\d.]+)f\}',open(HERE+'/vis.inc').read()),float) if os.path.exists(HERE+'/vis.inc') else np.load(HERE+'/vis.npy')
VIS=VIS[(VIS[:,0]<10.45)|((VIS[:,0]>12.2)&(VIS[:,0]<14.40))]                                        # the lines that are his
def talk(t):
    """jaw, wide, closed, f and how much he is talking at all"""
    f=t+T0;w=np.exp(-((VIS[:,0]-f)/.034)**2)+1e-9;near=np.exp(-((VIS[:,0]-f)/.034)**2).max();on=max(ss(9.52,9.62,f)*(1-ss(10.28,10.48,f)),ss(12.26,12.36,f)*(1-ss(14.16,14.36,f)));v=(VIS[:,1:]*w[:,None]).sum(0)/w.sum();return v*on,on
FEEL=key([ # smile, squint, browup, browin, furrow, asym smile (his left)
 (-1,.10,.15,0,0,.35,0),(.30,.10,.30,0,0,.55,0),(.55,.05,.55,.10,.10,.45,0),(.90,.15,.40,.25,.15,.10,0),(1.20,.45,.15,.45,.1,0,0),(1.70,.80,.35,.10,0,0,.10),(2.15,.75,.32,.12,0,0,.10),(2.36,.30,.05,.75,.1,0,0),(2.62,.35,.10,.50,.05,0,0),(3.10,.42,.15,.30,.1,0,.05),(3.40,.40,.12,.62,.2,0,.10),(3.90,.70,.35,.30,.05,0,.15),(4.50,.62,.30,.10,0,0,.10),(5.10,.20,.10,.35,0,0,0),(5.35,.22,.18,.10,0,.25,0),(5.70,.25,.28,.0,0,.45,0),(6.05,.28,.10,.45,.1,.05,0),(6.45,.25,.25,.05,0,.40,0),(6.78,.40,.18,.40,0,0,.10),(7.15,.72,.35,.05,0,0,.35),(7.70,.38,.30,.30,.25,0,.15),(8.20,.40,.30,.25,.15,0,.12),(8.80,.60,.30,.10,0,0,.20),(9.25,.62,.25,.25,0,0,.20),(9.50,.95,.45,.35,0,0,.35),(9.85,.90,.40,.30,0,0,.25),(10.4,.85,.36,.15,0,0,.15),(11.4,.85,.36,.15,0,0,.15)],.05)
def bump(t,a,b,up=.055,dn=.085):return ss(a-up,a,t)*(1-ss(b,b+dn,t))
CAMPOS=None
def heading(v):
    """world direction -> (nod, turn) in degrees"""
    v=v/np.linalg.norm(v);return np.degrees(np.arctan2(-v[2],np.hypot(v[0],v[1]))),np.degrees(np.arctan2(v[0],-v[1]))
def act(t,cam=None,rig=None,quiet=False):
    """cam: where the lens is. rig: needed to aim the eyes"""
    from cast import REST
    a=copy.deepcopy(REST);n,y,r=HEAD(t);l,cy,cr,sh=BODY(t);br=np.sin(6.2832*.27*t+.4);n+=.55*wob(t,.31,1.)+.3*wob(t,1.1,2.);y+=.8*wob(t,.23,3.);r+=.6*wob(t,.27,4.)
    P=a['P'];eng=0.                                 # the engine under him
    P['pelvis']=(6+.2*l,.15*cy,.2*cr);P['spine1']=(5+.30*l+eng,.25*cy,.25*cr);P['spine2']=(4+.30*l-.5*br,.30*cy,.30*cr);P['chest']=(2+.20*l-.8*br,.30*cy,.25*cr)
    # the head's own angles are wanted in the world: take the trunk's share off again, spread over neck and skull
    hn,hy,hr=n+3.-.7*l,y-cy*1.0,r-cr*1.0;P['neck1']=(-5+.24*hn,.22*hy,.22*hr);P['neck2']=(-5+.28*hn,.30*hy,.30*hr);P['head']=(-3+.48*hn,.48*hy,.48*hr)
    P['clav.L']=(0,0,-60*sh-.8*br*.3);P['clav.R']=(0,0,60*sh+.8*br*.3);a['root']=(0,.165,.115);k=0.;a['wr']={'L':(.372+k*np.sin(81*t),-.262,1.318+k*np.sin(75*t+1)),'R':(-.372+k*np.sin(77*t+2),-.262,1.318+k*np.sin(83*t))}
    (jw,wd,cl,ff),on=talk(t);sm,sq,bu,bi,fu,asy=FEEL(t);e={}
    bl=max([0.]+[bump(t,p,q)*k_ for p,q,k_ in BLINK]);wk=bump(t,WINK[0],WINK[1],.07,.12)
    grin=(1-on)*sm;rest_j=1.6*(1-on)*ss(.35,.8,sm)+1.5*(1-on)*ss(.35,.6,t)*(1-ss(.9,1.2,t))+3.0*(1-on)*bump(t,9.45,10.4,.15,.5)
    e['jaw']=float(max(0,rest_j+13.*jw*(1-cl)*(1-.55*ff)+.6*on));w=float(np.clip(wd,-1,1));e['smile']=float(sm*(1-.35*on)*(1-.7*max(0,-w))+.18*max(0,w)*on);e['ooh']=float(max(0,-w)*.80*(1-cl));e['eee']=float(max(0,w)*.55*(1-cl)+.30*grin);e['press']=float(cl);e['eff']=float(ff*.9)
    e['lipup']=float(.60*grin*ss(.4,.8,sm)+.30*on*(jw>0)*jw+.12*on);e['lipdn']=float(.35*on*jw);e['sneer']=float(.22*grin+.08*on);e['squint']=float(sq+.5*wk);e['browup']=float(bu);e['browin']=float(bi);e['furrow']=float(fu);e['smileL']=float(e['smile']+asy*(1-.5*on)+.35*wk);e['smileR']=float(e.pop('smile')-.15*asy)
    e['squintL']=float(e['squint']+.7*wk);e['squintR']=float(e.pop('squint'));e['browupL']=float(e['browup']-.35*wk);e['browupR']=float(e.pop('browup')+.30*wk)
    gz=np.zeros(2);gp=0.
    if rig is not None:
        Pm={k:eul(*v) for k,v in P.items()};H=rig.solve(Pm,np.array(a['root']))['head'];eye=(H@np.array([0,-.139,1.590,1]))[:3];C=np.array(cam if cam is not None else (.55,-1.35,1.72));tg=[C,np.array([1.9,-1.55,1.70]),np.array([-.25,-.62,1.18]),np.array([.55,-3.0,3.0])];w_=[]
        g=tg[LOOK[0][1]];d=(g-eye)/np.linalg.norm(g-eye)
        for (ta,i) in LOOK[1:]:u=ss(ta-.02,ta+.075,t);q=(tg[i]-eye)/np.linalg.norm(tg[i]-eye);d=d*(1-u)+q*u
        L=H[:3,:3].T@d;p_,y_=heading(L);rr=np.random.default_rng(11);st=np.cumsum(rr.uniform(.28,.95,40));j=int(np.searchsorted(st,t));s0,s1=rr.normal(0,.55,(42,2))[j],rr.normal(0,.55,(42,2))[j]
        rr2=np.random.default_rng(12);jit=rr2.normal(0,.5,(42,2));u=ss(0,.03,t-(st[j-1] if j>0 else -9));m=jit[j-1]*(1-u)+jit[j]*u if j>0 else jit[0];gz=np.array([np.clip(y_,-30,30),np.clip(p_,-20,18)])+m;gp=float(gz[1])
    a['gaze']=(float(gz[0]),float(gz[1]));e['gazep']=gp;wide=-.35*max(0,bu-.35);e['blinkL']=float(max(bl,wk*1.) if max(bl,wk)>.02 else wide);e['blinkR']=float(max(bl,.16*wk) if max(bl,.16*wk)>.02 else wide);a['ex']=e;return a
# the camera: yaw to his left, height, distance, where his face sits in the picture
CAM=key([(-1,24.5,3.0,1.46,.725,.560),(0,24.5,3.0,1.46,.725,.560),(.22,24.5,3.0,1.46,.720,.560),(.95,24.4,3.8,1.40,.565,.602),(2.4,24.2,3.4,1.25,.545,.585),(4.4,23.8,2.8,1.08,.53,.56),(6.0,23.3,2.2,.94,.52,.53),(7.6,22.8,1.6,.83,.51,.505),(9.2,22.3,1.2,.755,.505,.49),(10.4,22,1.,.725,.50,.485),(11.4,22,1.,.72,.50,.485)],.16)
FACE=np.array([.030,-.072,1.665]);FOV=40.
def cam(t):
    """position, target, right, up, forward, fov, f-stop"""
    y,p,d,sx,sy=CAM(t);y+=.22*wob(t,.19,1.);p+=.16*wob(t,.23,2.);sx+=.0018*wob(t,.31,5.);sy+=.0014*wob(t,.37,6.);a,b=np.radians(y),np.radians(p);n=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)]);pos=FACE+n*d;f=-n;r=np.cross(f,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,f);H=2*d*np.tan(np.radians(FOV)/2);at=FACE-r*(sx-.5)*H*9/16-u*(.5-sy)*H;f=(at-pos)/np.linalg.norm(at-pos);r=np.cross(f,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,f);return dict(pos=pos,at=at,r=r,u=u,f=f,fov=FOV,fst=float(np.interp(t,[0,10],[2.8,4.5])),dist=d)

def moon():
    """which way the moon is: upper right of the last picture"""
    c=cam(10.4);h=np.tan(np.radians(FOV)/2);d=c['f']+(.70-.5)*2*h*9/16*c["r"]+(.5-.155)*2*h*c['u'];return d/np.linalg.norm(d)
def project(c,P,W=1080,H=1920):
    """world points (or directions: far=True by giving c without place) -> x,y,depth"""
    q=np.asarray(P,float)-c['pos'];z=q@c['f'];F=H/2/np.tan(np.radians(c['fov'])/2);return W/2+q@c['r']/z*F,H/2-q@c['u']/z*F,z
def coc(c,z,H=1920):
    """how many pixels wide a point at depth z becomes"""
    f=.018/np.tan(np.radians(c['fov'])/2);s=c['dist']-.035;return abs(z-s)/z*f/(s-f)*f/c['fst']/.036*H
