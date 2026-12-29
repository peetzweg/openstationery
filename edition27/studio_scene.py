"""Rebuild the reusable paper stages with blender -b -t 6 -P edition27/studio_scene.py."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

def material(name,color,rough=.63,metal=0,texture=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    surface=nodes.get('Principled BSDF')
    surface.inputs['Base Color'].default_value=(*color,1)
    surface.inputs['Roughness'].default_value=rough
    surface.inputs['Metallic'].default_value=metal
    if texture:
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=texture
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.32
        bump.inputs['Distance'].default_value=.001
        link=m.node_tree.links.new
        link(nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs['Normal'],surface.inputs['Normal'])
    return m

def finish(m,r,parent=None):
    obj=bpy.context.object
    obj.data.materials.append(m)
    if r:
        mod=obj.modifiers.new('Edges','BEVEL')
        mod.width=r
        mod.segments=4
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    obj.parent=parent
    return obj

def box(m,p,size,r=0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    obj=bpy.context.object
    for v in obj.data.vertices:
        v.co=Vector(a*b for a,b in zip(v.co,size))
    return finish(m,r,parent)

def group(p,a):
    bpy.ops.object.empty_add(location=p)
    o=bpy.context.object
    o.rotation_euler.z=a
    return o

def pencil(x,y,a):
    g=group((x,y,.011),a)
    for z,b,t,length,m,n in [(0,.012,.012,.47,red,6),(.26,.012,.002,.05,wood,32),
                              (.287,.002,0,.005,black,24),(-.236,.012,.012,.004,black,6)]:
        bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=b,radius2=t,depth=length,
                                       location=(0,z,0),rotation=(-math.pi/2,0,0))
        finish(m,.00045,g)
    for y in [-.219,-.225]:
        box(gold,(0,y,.0104),(.011,.002,.0003),0,g)

def ruler(x,y,a):
    g=group((x,y,.003),a)
    box(steel,(0,0,0),(.096,.98,.006),.001,g)
    for i in range(301):
        h=.021 if i%10==0 else .014 if i%5==0 else .008
        box(black,(-.048+h/2,.45-.003*i,.0031),(h,.00075,.00015),0,g)
        if i%10==0:
            bpy.ops.object.text_add(location=(-.017,.45-.003*i,.0032),rotation=(0,0,-math.pi/2))
            o=finish(black,0,g)
            o.data.body=str(i//10)
            o.data.size=.014
            o.data.align_x='CENTER'

def shoot(format_name):
    land=format_name=='landscape'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=20
    s.cycles.use_denoising=True
    s.render.resolution_x,s.render.resolution_y=1600,1280
    s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX'
    s.view_settings.exposure=.82
    s.world.color=(1.15,1.3,1.55)
    s.world.use_nodes=False
    box(table,(0,0,-.055),(4,4,.11))
    w,h=(1.018,.72) if land else (.642,.831 if format_name=="letter" else .908)
    for i in range(7):
        o=box(paper,((-1)**i*(6-i)*.0008,-(6-i)*.0028,.0008+i*.0016),(w,h,.0016),.00036)
        o.rotation_euler.z=[-.045,-.039,.016,.018,.009,.002,0][i]
    g=group((-.79 if land else -.65,.305,.029),-.26)
    for z,d,m in [(-.026,.006,blue),(0,.047,paper),(.026,.006,blue)]:
        box(m,(0,0,z),(.46,.64,d),.0025,g)
    box(elastic,(.172,0,.031),(.021,.64,.003),.001,g)
    for j in range(4):
        box(black,(.229,0,j*.008-.014),(.002,.63,.0005),0,g)
    ruler(.698 if land else .595,.31,.23)
    pencil(.317 if land else .462,-.478 if land else -.25,-1.34 if land else -.27)
    # Off-camera shutters cast soft shadows across the table.
    for i in range(4):
        o=box(black,(-1.62+i*.163,.53,1.08),(.092,5,.01))
        o.rotation_euler.z=-.49
        o.visible_camera=False
    bpy.ops.object.light_add(type='SUN',location=(-2,1,3))
    light=bpy.context.object
    light.rotation_euler=Vector((.56,-.52,-1)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=4.8
    light.data.angle=.105
    light.data.color=(1,.936,.826)
    bpy.ops.object.camera_add(location=(0,0,3))
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=1.6
    s.render.image_settings.file_format='WEBP'
    s.render.image_settings.quality=93
    s.render.filepath=str(Path(__file__).parent/'browser'/f'desk-{format_name}.webp')
    bpy.ops.render.render(write_still=True)

table=material('Stone',(.47,.45,.405),texture=370)
paper=material('Uncoated',(.97,.97,.96),texture=670)
blue=material('Bookcloth',(.012,.036,.64),texture=410)
elastic=material('Elastic',(.008,.015,.27),texture=720)
steel=material('Steel',(.51,.53,.55),.31,.8,1700)
gold=material('Brass',(.94,.56,.11),.33,.68)
red=material('Lacquer',(.86,.03,.004),.26)
black=material('Carbon',(.012,.011,.01))
wood=material('Cedar',(.78,.46,.235),texture=380)
for format_name in ('portrait','landscape','letter'):
    shoot(format_name)
