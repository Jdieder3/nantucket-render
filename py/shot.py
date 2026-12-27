"""frames of the performance. -- frames=10,11 | from=0 to=8 ; w= h= spp= ; writes f0010.exr (his picture, see-through behind him)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from jet import *;from common import clean;import act as ACT
class Sim:
    def __init__(s,name):
        d=np.load(DAT+'/%s.npz'%name);s.k={k:d[k] for k in d.files};s.o=s.k.pop('off');s.q=float(s.k.pop('q'))
    def at(s,k,f):
        """place between the frames, smooth"""
        a=s.k[k];n=len(a);i=int(np.floor(f));u=f-i;g=lambda j:a[min(max(j,0),n-1)].astype(np.float32)
        if abs(u)<1e-4:v=g(i)
        else:v=g(i-1)*(-.5*u+u*u-.5*u**3)+g(i)*(1-2.5*u*u+1.5*u**3)+g(i+1)*(.5*u+2*u*u-1.5*u**3)+g(i+2)*(-.5*u*u+.5*u**3)
        return v*s.q+s.o.astype(np.float32)
    def all(s,f):return tuple(s.at(k,f) for k in 'MWT'),s.at('shirt',f)
def lights(c):
    """a warm lamp on his right, the moon behind him, the sky, a little one for the eyes"""
    F,r,u,f=ACT.FACE,c['r0'],c['u0'],c['f0'];hx=lambda x,y,z:tuple(F+x*r+y*(-f)+z*np.array([0,0,1.]));k=arg('key',1.)
    area('key',hx(-1.15,.95,.75),F,.55,42*k,(1.,.74,.47));area('fill',hx(1.3,1.0,.1),F,1.4,arg('fill',7.),(.42,.56,1.));area('kick',hx(.95,-1.15,.55),F,.40,34*k,(1.,.66,.36));m=ACT.moon();m2=m+np.array([0,0,.28]);m2/=np.linalg.norm(m2);sun('moon',m2,arg('moon',3.8),(.60,.74,1.),1.2);area('rim',tuple(F+m2*2.2),F,.8,26*k,(.55,.70,1.))
    return area('eye',hx(.10,1.30,.16),F,.20,arg('eye',2.4),(1.,.90,.78))
if __name__=='__main__':
    clean();S=setup(arg('w',1080),arg('h',1920),arg('spp',48));night();fr=[int(x) for x in A['frames'].split(',')] if 'frames' in A else list(range(arg('from',0),arg('to',1)));sim=Sim(arg('sim','sim'));M=Man();c0=ACT.cam(5.);lights(dict(r0=c0['r'],u0=c0['u'],f0=c0['f']))
    for n in('bike','legs'):filmgeo(n)
    gloves()
    if arg('env',1):e=filmgeo('env');e.visible_camera=False;e.visible_diffuse=False;e.visible_shadow=False
    o=camera((0,-2,1.6),(0,0,1.6),40.,2.8,2.);S.render.use_motion_blur=arg('mb_',1)>0;S.render.motion_blur_shutter=.5;say('scene in')
    if 'border' in A:
        q=[float(x) for x in A['border'].split(',')];R=S.render;R.use_border=True;R.use_crop_to_border=True;R.border_min_x,R.border_max_x=q[0],q[2];R.border_min_y,R.border_max_y=1-q[3],1-q[1]
    BX=np.load(DAT+'/boxes.npy') if arg('boxes',0) else None
    if BX is not None:S.render.use_border=True;S.render.use_crop_to_border=True
    sh=.25                                                                 # half the shutter, in frames
    for i in fr:
        if os.path.exists(os.path.join(OUT,'f%04d.exr'%i)):continue
        P=lambda f:ACT.act(f/30.,ACT.cam(f/30.)['pos'],M.c.rg);t1=time.time();c=ACT.cam(i/30.);G,s=sim.all(i);ga,sa=sim.all(i-sh);gb,sb=sim.all(i+sh);T=M.pose(P(i),G,s,((P(i-sh),ga,sa),(P(i+sh),gb,sb)),sh/30.)
        eye=(T['head']@np.append(bighead((EYE*np.array([1,1,1]))[None])[0],1))[:3];eyr=(T['head']@np.append(bighead((EYE*np.array([-1,1,1]))[None])[0],1))[:3];near=min((eye-c['pos'])@c['f'],(eyr-c['pos'])@c['f'])-.012;w=ss(.55,1.0,i/30.);fo=near*w+(c['dist']-.03)*(1-w) if i/30.<1.0 else near
        aim(o,c['pos'],c['at'],c['fov'],c['fst'],float(fo));S.cycles.seed=1000+i
        if BX is not None:q=BX[i];R=S.render;R.border_min_x,R.border_max_x=(q[0]+.02)/1080.,(q[2]+.02)/1080.;R.border_min_y,R.border_max_y=1-(q[3]-.02)/1920.,1-(q[1]-.02)/1920.
        say('posed in %.1f'%(time.time()-t1));snap('f%04d'%i)
