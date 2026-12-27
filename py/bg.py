"""what is behind him: track side, lamps, corn, the lake, the hills. sky stays see-through, it is painted later. -- from= to= w= h= spp="""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from jet import *;from common import clean;import act as ACT
def vnoise(x,y,seed=0):
    r=np.random.default_rng(seed).random((256,256));xi,yi=np.floor(x).astype(int),np.floor(y).astype(int);u,v=x-xi,y-yi;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:r[a%256,b%256];return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v)+(g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v
def fbm(x,y,o=5,s=0):return sum(vnoise(x*2**k,y*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def envmat(kind):
    m=Mat('e%d'%kind);c=m.attr('col','Color');P=m.n('TexCoord').outputs['Object'];no=lambda s,d=4.:m.noise(s,d,.55,P)
    if kind==33:
        t=m.n('BsdfTranslucent',{'Color':m.mix(.4,c,(.20,.30,.04))});b=m.bsdf(sss='BURLEY',Base_Color=c,Roughness=.5);x=m.n('MixShader');m.put(x.inputs[0],.35);m.put(x.inputs[1],b);m.put(x.inputs[2],t.outputs[0]);return m.surf(x.outputs[0])
    if kind in(19,32):return m.surf(m.bsdf(sss='BURLEY',Base_Color=m.mix(m.math('MULTIPLY',no(6.,8.),.7),c,(.03,.022,.016)),Roughness=.75,Normal=m.bump(no(30.,6.),.02,.6)))
    if kind in(4,23):return m.surf(m.bsdf(sss='BURLEY',Base_Color=c,Metallic=.8,Roughness=.35))
    return m.surf(m.bsdf(sss='BURLEY',Base_Color=c,Roughness=.7))
def land():
    # ground: packed dirt, a rut or two, grass-dark further out; down to the water on the left
    n=260;x=np.linspace(-70,30,n);y=np.linspace(-6,90,n);X,Y=np.meshgrid(x,y,indexing='ij');shore=-7.5-.10*Y+2.2*(fbm(Y*.08,Y*0+3.)-.5)*2;d=X-shore;Z=np.where(d>0,.10*np.tanh(d/3.)-.06,-.06+.16*d.clip(-6,0))+.05*(fbm(X*.7,Y*.7,5,3)-.5)-.04;v=np.stack([X,Y,Z],-1).reshape(-1,3);q=np.array([[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1] for i in range(n-1) for j in range(n-1)]);m=Mat('dirt');P=m.n('TexCoord').outputs['Object'];a=m.noise(1.3,9.,.62,P);m.surf(m.bsdf(sss='BURLEY',Base_Color=m.ramp(a,[(.30,(.030,.018,.011)),(.55,(.085,.050,.028)),(.8,(.14,.090,.052))]),Roughness=m.math('SUBTRACT',.95,m.math('MULTIPLY',m.math('GREATER_THAN',m.noise(.5,4.,.5,P),.56),.65)),Normal=m.bump(m.noise(5.,10.,.65,P),.06,.8)));mesh('ground',v.astype(np.float32),q,[m.m])
    # water
    w=np.array([[-700,-60,-.10],[260,-60,-.10],[260,900,-.10],[-700,900,-.10]],np.float32);m=Mat('water');P=m.n('TexCoord').outputs['Object'];s=m.n('Mapping');m.put(s.inputs[0],P);s.inputs['Scale'].default_value=(1.,.42,1.);h=m.math('ADD',m.noise(.9,6.,.6,s.outputs[0]),m.math('MULTIPLY',m.noise(4.5,3.,.5,s.outputs[0]),.22));m.surf(m.bsdf(sss='BURLEY',Base_Color=(.004,.007,.012),Roughness=.045,IOR=1.333,Specular_IOR_Level=.5,Normal=m.bump(h,.22,1.)));mesh('lake',w,np.array([[0,1,2,3]]),[m.m])
    # hills: three ridges, trees along the tops, thicker air the further away
    for k,(D,h0,h1,fr,air) in enumerate(((210.,5.,20.,1.5,.30),(390.,16.,44.,1.1,.55),(720.,42.,98.,.8,.78))):
        az=np.linspace(-85,70,1500);r=np.radians(az);e=fbm(az*.05*fr+7*k,az*0+k,6,20+k);H=h0+(h1-h0)*ss(.22,.80,e)+(3.2-.7*k)*fbm(az*2.4,az*0,3,40+k)+(1.6-.3*k)*np.abs(fbm(az*9.,az*0+2,2,50+k)-.5)*2;t=np.linspace(0,1,14);R=D+(1-t[None])*0+t[None]*H[:,None]*1.9;Zz=H[:,None]*np.sin(t[None]*np.pi/2)**.9-1.;v=np.stack([-np.sin(-r)[:,None]*R,np.cos(r)[:,None]*R,Zz],-1).reshape(-1,3);nn=len(t);q=np.array([[i*nn+j,(i+1)*nn+j,(i+1)*nn+j+1,i*nn+j+1] for i in range(len(az)-1) for j in range(nn-1)]);m=Mat('hill%d'%k);P=m.n('TexCoord').outputs['Object'];b=m.bsdf(sss='BURLEY',Base_Color=m.ramp(m.noise(.06,8.,.7,P),[(.3,(.010,.018,.012)),(.7,(.030,.046,.026))]),Roughness=.95,Normal=m.bump(m.noise(.16,8.,.7,P),4.,1.));g=m.n('Emission',{'Color':(.060,.068,.150),'Strength':1.});x=m.n('MixShader');m.put(x.inputs[0],air);m.put(x.inputs[1],b);m.put(x.inputs[2],g.outputs[0]);m.surf(x.outputs[0]);mesh('hill%d'%k,v.astype(np.float32),q,[m.m])
TURN=math.radians(-6.5)
def turn(v):
    """the whole track side a little further to the right, so the moon is free"""
    v=np.asarray(v,np.float32);c=np.array([.30,-1.0]);x,y=v[...,0]-c[0],v[...,1]-c[1];a,b=math.cos(TURN),math.sin(TURN);o=v.copy();o[...,0]=c[0]+x*a-y*b;o[...,1]=c[1]+x*b+y*a;return o
def env():
    d=np.load(DAT+'/env.npz');k=d['k'];t=d['t'];keep=~np.isin(k,(3,5,7,9,13,15));ks=sorted(set(k[keep].tolist()));mesh('env',turn(d['v']),t[keep],[envmat(a) for a in ks],dict(col=d['c'].astype(np.float32)/127),mi=np.searchsorted(ks,k[keep]),nor=None)
LAMP=((-4.52,14.44,5.06),(-13.51,27.54,5.06),(-22.47,40.69,5.06));WIRE=((2.25,8.24,2.79),(3.46,10.73,2.55),(2.99,9.77,2.49),(-2.41,13.58,2.96),(-.4,11.6,2.62),(1.1,10.2,2.60))
def lamps():
    for p in turn(np.array(LAMP)).tolist():
        l=bpy.data.lights.new('lamp','SPOT');l.energy=1500;l.color=(1.,.70,.38);l.spot_size=math.radians(150);l.spot_blend=.8;l.shadow_soft_size=.16;o=link(bpy.data.objects.new('lamp',l));o.location=(p[0],p[1],p[2]-.05)
    for p in turn(np.array(WIRE)).tolist():
        l=bpy.data.lights.new('b','POINT');l.energy=9;l.color=(1.,.66,.32);l.shadow_soft_size=.05;link(bpy.data.objects.new('b',l)).location=p
if __name__=='__main__':
    clean();S=setup(arg('w',720),arg('h',1280),arg('spp',48));S.cycles.sample_clamp_indirect=3.;night();land();env();lamps();m=ACT.moon();a=sun('moon',m,arg('moon',1.5),(.62,.75,1.),1.6);a.visible_glossy=False;a=sun('glint',m,arg('glint',.11),(.80,.86,1.),2.6);a.visible_diffuse=False;a.visible_transmission=False;o=camera((0,-2,1.6),(0,0,1.6),40.,2.8,2.);fr=[int(x) for x in A['frames'].split(',')] if 'frames' in A else range(arg('from',0),arg('to',1),arg('step',1));say('land in');S.render.use_persistent_data=True
    for i in fr:
        if os.path.exists(os.path.join(OUT,'b%04d.exr'%i)):continue
        S.cycles.seed=1000+i;c=ACT.cam(i/30.);aim(o,c['pos'],c['at'],c['fov'],c['fst'],float(c['dist']-.035));snap('b%04d'%i)
