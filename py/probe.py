import bpy,os,sys,json,glob
from mathutils import Vector
for f in sorted(glob.glob(os.environ['HBM']+'/**/*.blend',recursive=True)):
    print('FILE',f,os.path.getsize(f));bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.type!='MESH':print('  ',o.type,o.name);continue
        m=o.data;bb=[Vector(c) for c in o.bound_box];lo=[min(c[i] for c in bb) for i in range(3)];hi=[max(c[i] for c in bb) for i in range(3)]
        print('  MESH %-46s v%6d f%6d uv%s mods%s keys%s attrs%s size %s loc %s parent %s asset %s'%(o.name,len(m.vertices),len(m.polygons),[u.name for u in m.uv_layers],[(q.type,getattr(q,'levels',None),getattr(q,'total_levels',None)) for q in o.modifiers],[k.name for k in m.shape_keys.key_blocks][:8] if m.shape_keys else [],[a.name for a in m.attributes if not a.name.startswith('.')][:10],['%.3f'%(hi[i]-lo[i]) for i in range(3)],['%.2f'%q for q in o.location],o.parent.name if o.parent else None,bool(o.asset_data)))
    for c in bpy.data.collections:print('  COLL',c.name,[q.name for q in c.objects][:12],'asset',bool(c.asset_data))
