import sys,os;sys.path.insert(0,'py');from common import *
want=sys.argv[sys.argv.index('--')+1:];clean()
R=bring(want)
dg=bpy.context.evaluated_depsgraph_get
for n,o in R.items():
    L=[0]
    for m in o.modifiers:
        if m.type=='MULTIRES':L=list(range(m.total_levels+1))
    print(n,'matrix',[list(map(lambda x:round(x,4),r)) for r in o.matrix_world],'levels',L)
    for k in L:
        for m in o.modifiers:
            if m.type=='MULTIRES':m.levels=k;m.render_levels=k;m.show_viewport=True
        bpy.context.view_layer.update();e=o.evaluated_get(dg());me=e.to_mesh();v,nn,l,uv=arr(me);f=OUT+'/%s_%d.npz'%(n.replace(' ','').replace('/','_'),k);np.savez_compressed(f,v=v,n=nn.astype(np.uint8),l=l,uv=uv,M=np.array(o.matrix_world));print('  level',k,v.shape,nn.shape,'min',v.min(0),'max',v.max(0),os.path.getsize(f)//1024,'KB');e.to_mesh_clear()
