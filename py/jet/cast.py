"""Jethroe at any moment: numbers in, places out. numpy only (runs here and inside Blender)"""
import numpy as np,os
from style import *
from style import _f,_i
from actor import *
from face import *
from shorts import stand
import ctypes
DD=os.environ.get('JETD2',os.path.dirname(os.path.abspath(__file__))+'/data')
REST=dict(P={'pelvis':(6,0,0),'spine1':(5,0,0),'spine2':(4,0,0),'chest':(2,0,0),'neck1':(-5,0,0),'neck2':(-5,0,0),'head':(-3,0,0)},root=(0,.165,.115),wr={'L':(.372,-.262,1.318),'R':(-.372,-.262,1.318)},pole={'L':(1.,.25,1.),'R':(-1.,.25,1.)},ex={},gaze=(0.,0.),tw={})
class Cast:
    def __init__(s,level3=True):
        z=np.load(DD+'/actor.npz');h=np.load(DD+'/hair.npz');s.rg=Rig();s.z={k:z[k] for k in z.files if not k.startswith('f')};s.F1=Face.read(z,'f1_');s.F3=Face.read(z,'f3_') if level3 else None;s.W1=s.z['W1'].astype(np.float32);s.W3=s.z['W3'].astype(np.float32);s.W3/=s.W3.sum(1,keepdims=True);s.W1/=s.W1.sum(1,keepdims=True)
        s.h={}
        for n in('hm','hw','ht'):
            q={k[3:]:h[k] for k in h.files if k.startswith(n+'_')};q['m2']=int(q['m2']);s.h[n]=q
        s.sh={n:{k[3:]:h[k] for k in h.files if k.startswith(n+'_')} for n in('br','la','fz','ar','ch','lc')}
    def bones(s,a):
        P={k:eul(*v) for k,v in a['P'].items()};r=np.array(a['root'],float);T=s.rg.solve(P,r)
        for sd in 'LR':s.rg.arm(T,P,sd,a['wr'][sd],a['pole'][sd],a.get('tw',{}).get(sd,0.))
        T=s.rg.solve(P,r);return T,s.rg.matrices(T)
    def skin1(s,a,M):return skin(bighead(s.F1.shape(a['ex'])),s.W1,M)
    def skin3(s,a,M):return skin(bighead(s.F3.shape(a['ex'])),s.W3,M).astype(np.float32)
    def eyes(s,T,gaze,verge=2.2):
        """both balls: list of functions local -> world as (rotation, centre) pairs"""
        H=T['head'];o=[]
        for sx in(1,-1):
            R=eul(gaze[1],gaze[0]-sx*verge,0);c=bighead((EYE*np.array([sx,1,1]))[None])[0];o.append((H[:3,:3]@R*1.13,(H@np.append(c,1))[:3]))
        return o
    def wet(s,T,a):
        """the parts of the eyes that go with the head: pink corners (sinks back when the lid shuts) and the line of water"""
        H=T['head'];o=[];cv,cq,cc=conj()
        for k,sx in(('L',1),('R',-1)):
            t,tq=tear(a['ex'].get('blink'+k,a['ex'].get('blink',0.)),a['ex'].get('gazep',0.));e=[]
            bp=max(a['ex'].get('blink'+k,a['ex'].get('blink',0.)),0.)
            for p in(cv*np.array([1,1-.32*bp,1-.32*bp]),t):q=bighead((EYE*np.array([sx,1,1]))[None])[0]+p*np.array([sx,1,1])*1.13;e.append((q@H[:3,:3].T+H[:3,3]).astype(np.float32))
            o.append(e)
        return o,(cq,cc,tq)
    def teeth(s,T,a):
        p=s.z['tv'].astype(float);j=a['ex'].get('jaw',0.);q=p+(s.F1.hinge(p,j)-p)*s.z['tl'][:,None];q=bighead(q);H=T['head'];return (q@H[:3,:3].T+H[:3,3]).astype(np.float32)
    def grow(s,n,G,T,v1):
        """G: guides in the world. hair is built in the head's own frame so that its frizz turns with him"""
        h=s.h[n];H=T['head'];Ri=H[:3,:3].T;t=H[:3,3];root=(v1[h['T']]*h['B'][:,:,None]).sum(1);g=(G-t)@Ri.T;r=(root-t)@Ri.T;I=np.hstack([np.eye(3),np.zeros((3,1))]);o=fill(h,g,I,r);return (o@H[:3,:3].T.astype(np.float32)+t.astype(np.float32)).astype(np.float32)
    def short(s,n,v1):return stand(v1,s.sh[n])
