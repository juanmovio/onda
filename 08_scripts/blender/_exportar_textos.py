
import bpy, os, sys
out=sys.argv[-1]; os.makedirs(out, exist_ok=True)
tag=os.path.splitext(os.path.basename(bpy.data.filepath))[0]
for t in bpy.data.texts:
    n=t.name if t.name.endswith('.py') else t.name+'.py'
    open(os.path.join(out, tag+'__'+n),'w',encoding='utf-8').write(t.as_string())
