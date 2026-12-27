"""look 2: the hero still at sunset. -- pose=h2 w= h= spp= strip=k strips=n name=   writes name.exr (him, see-through behind)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from jet import *;from common import clean
clean();W_,H_=arg('w',1080),arg('h',1920);S=setup(W_,H_,arg('spp',128));sunset();d=np.load(DAT+'/%s.npz'%arg('pose','h2'),allow_pickle=True);a=pickle.loads(bytes(d['pose']));M=Man();T=M.pose(a,(d['M'],d['W'],d['T']),d['shirt']);say('posed')
for n in('bike','legs'):filmgeo(n)
gloves();say('bike in')
k=d['cam'].astype(float);pos,at,fov,roll,fd=k[:3],k[3:6],float(k[6]),float(k[7]),float(k[8]);hd=d['face'].astype(float);o=camera(tuple(pos),tuple(at),fov,arg('fst',2.8),fd,roll);f=(at-pos)/np.linalg.norm(at-pos);r=np.cross(f,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,f)
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v);hx=lambda x,y,z:tuple(hd+x*r+y*(-f)+z*u);K=arg('key',1.)
# the sun is behind him to the right of the picture and low; the glow of the sky lights his face from the left; a cool touch on the other cheek
sun('sun',nz(f*1.0+r*.75+u*.20),arg('sun',8.5),(1.,.58,.26),3.)
area('key',hx(-1.35,1.85,.62),hd,1.05,105*K,(1.,.82,.64));area('fill',hx(1.4,.9,-.1),hd,1.8,arg('fill',8.),(.55,.66,1.)).visible_glossy=False
area('rim',tuple(hd+2.2*nz(f+r*.80+u*.35)),hd,.7,arg('rim',78.),(1.,.62,.30));area('kick',tuple(hd+2.0*nz(f*.8-r*1.0+u*.40)),hd,.8,arg('kick',20.),(.60,.70,1.))
area('eye',hx(-.12,1.25,.14),hd,.22,arg('eye',2.6),(1.,.92,.80));say('lit')
if 'strip' in A:
    n=arg('strips',6);j=arg('strip',0);h=H_//n;y0=max(0,j*h-24);y1=min(H_,(j+1)*h+24);R=S.render;R.use_border=True;R.use_crop_to_border=True;R.border_min_x,R.border_max_x=0.,1.;R.border_min_y,R.border_max_y=1-y1/H_,1-y0/H_;say('rows',y0,y1)
S.cycles.seed=arg('seed',7);snap(arg('name','hero'))
