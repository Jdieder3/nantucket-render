import sys,os;sys.path.insert(0,'py');from common import *
name=sys.argv[sys.argv.index('--')+1];zmin=float(sys.argv[sys.argv.index('--')+2]) if len(sys.argv)>sys.argv.index('--')+2 else None
clean();R=bring([name]);o=R[name];K=[c for c in bpy.data.objects if c.name.startswith(name+'.')]
R2=bring([q for q in [name+s for s in('.eye.L','.eye.R','.iris.L','.iris.R','.sclera.L','.sclera.R')]])
s=cycles(1400,1400,48);world((.35,.37,.42),.55)
for m in o.modifiers:
    if m.type=='MULTIRES':m.levels=m.total_levels;m.render_levels=m.total_levels
for q in bpy.data.objects:
    if q.type=='MESH':
        q.data.materials.clear();mt=bpy.data.materials.new('c');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.55,.40,.33,1) if q.name==name else (.8,.8,.82,1);b.inputs['Roughness'].default_value=.45;q.data.materials.append(mt)
        for p in q.data.polygons:p.use_smooth=True
bpy.context.view_layer.update();bb=[o.matrix_world@Vector(c) for c in o.bound_box];lo=Vector([min(c[i] for c in bb) for i in range(3)]);hi=Vector([max(c[i] for c in bb) for i in range(3)])
if zmin is not None:lo.z=zmin
c=(lo+hi)/2;H=max(hi.z-lo.z,.05);D=H*3.1
area((c.x-1.2*H,c.y-1.6*H,c.z+1.4*H),c,H*.8,14*H*H*8);area((c.x+1.7*H,c.y+.9*H,c.z+.8*H),c,H*.6,14*H*H*7,(.8,.9,1))
for k,a in enumerate((0,.62,1.5708)):
    co=cam((c.x+D*math.sin(a),c.y-D*math.cos(a),c.z+.02*H),c,85);shot('%s_%d.jpg'%(name.replace(' ',''),k))
