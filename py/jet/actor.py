"""Jethroe's body: base mesh, his own shape, his bones. numpy only, so the same code runs here and inside Blender"""
import numpy as np,os
from morph import jethroe,bighead,EYE,ER,HP,ss,g
D=os.environ.get('JETD',os.path.dirname(os.path.abspath(__file__))+'/base')
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax)+1e-12;K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def between(a,b):
    a=np.array(a,float);b=np.array(b,float);a/=np.linalg.norm(a);b/=np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-8 else rot(c,np.arctan2(s,a@b))
def eul(p,y,r):
    """p: nod forward, y: turn to his left, r: tip towards his left shoulder. degrees"""
    p,y,r=np.radians([p,y,r]);return rot((0,0,1),y)@rot((1,0,0),p)@rot((0,1,0),r)      # he faces -y
class Rig:
    def __init__(s):
        w=np.load(D+'/weights.npz');s.names=[str(n) for n in w['names']];s.bn=[str(n) for n in w['bn']];s.par={str(b):str(p) for b,p in zip(w['bn'],w['par'])};s.head={str(b):h.astype(float) for b,h in zip(w['bn'],w['head'])};s.tail={str(b):h.astype(float) for b,h in zip(w['bn'],w['tail'])};s.W=w['W'].astype(np.float32)
        for b in('neck1','neck2','head'):
            for d in(s.head,s.tail):d[b]=bighead(d[b][None])[0] if d[b][2]>1.40 else d[b]
    def solve(s,P,root=(0,0,0)):
        """P: bone -> 3x3 rotation in the parent's (rest aligned) frame. returns world 3x4 per bone, rest -> posed"""
        T={}
        for b in s.bn:
            R=P.get(b,np.eye(3));h=s.head[b];L=np.eye(4);L[:3,:3]=R;L[:3,3]=h-R@h;p=s.par[b]
            if p:T[b]=T[p]@L
            else:M=np.eye(4);M[:3,3]=root;T[b]=M@L
        return T
    def arm(s,T,P,sd,wrist,pole,twist=0.):
        """bend this arm so the wrist gets there; the elbow points at the pole"""
        u,f,c='uarm.'+sd,'farm.'+sd,'clav.'+sd;Tc=T[c];S=(Tc@np.append(s.head[u],1))[:3];W=np.array(wrist,float);a=np.linalg.norm(s.tail[u]-s.head[u]);b=np.linalg.norm(s.tail[f]-s.head[f]);d=W-S;l=min(np.linalg.norm(d),(a+b)*.998);n=d/np.linalg.norm(d);x=(a*a-b*b+l*l)/(2*l);h=np.sqrt(max(0,a*a-x*x));pv=np.array(pole,float)-S;pv-=n*(pv@n);pv/=np.linalg.norm(pv)+1e-9;E=S+n*x+pv*h
        Rc=Tc[:3,:3];r0=Rc@(s.tail[u]-s.head[u]);R1=between(r0,E-S);Ru=R1@Rc;P[u]=Rc.T@Ru;r1=Ru@(s.tail[f]-s.head[f]);R2=between(r1,W-E);Rf=rot(W-E,np.radians(twist))@R2@Ru;P[f]=Ru.T@Rf;return E
    def matrices(s,T):return np.stack([T[n][:3] for n in s.names]).astype(np.float32)
def skin(v,W,M):
    """v n*3, W n*b, M b*3*4"""
    A=(W@M.reshape(len(M),12)).reshape(-1,3,4);return np.einsum('nij,nj->ni',A[:,:,:3],v)+A[:,:,3]
def load(L=2):
    d=np.load(D+'/GEO-body_male_realistic_%d.npz'%L);return d['v'].astype(np.float32),d['l'].reshape(-1,4),d['uv'].reshape(-1,4,2)
def carry(W1,v1,v):
    """weights from the level they were solved on to any other"""
    from scipy.spatial import cKDTree
    d,i=cKDTree(v1).query(v,4);w=1/(d+1e-5)**2;w/=w.sum(1,keepdims=True);o=np.zeros((len(v),W1.shape[1]),np.float32)
    for k in range(4):o+=W1[i[:,k]]*w[:,k:k+1].astype(np.float32)
    return o/o.sum(1,keepdims=True)
