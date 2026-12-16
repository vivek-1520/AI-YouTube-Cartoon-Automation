"""Blender-only render entrypoint. Original geometry; no external assets."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
job=json.loads(Path(args[0]).read_text(encoding="utf-8"))
out=Path(args[1])
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
def mat(name,col):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*col,1);bs.inputs["Roughness"].default_value=.58
    return m
skin=mat("Warm clay",(.69,.40,.23)); dark=mat("Ink",(.035,.045,.065)); white=mat("Eye",(.98,.97,.88))
yellow=mat("Mango",(.98,.59,.055)); teal=mat("Teal",(.045,.55,.49)); jeans=mat("Denim",(.10,.19,.31)); tan=mat("Chinos",(.70,.58,.39))
wall=mat("Mint wall",(.32,.70,.62)); floor=mat("Peach floor",(.79,.49,.31)); sofa=mat("Terracotta",(.76,.25,.16)); wood=mat("Wood",(.30,.15,.085)); blue=mat("Blue",(.14,.40,.80)); red=mat("Red",(.83,.16,.16))
def obj(name,kind,loc,scale,material,parent=None):
    if kind=="sphere":bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc)
    else:bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
    if kind=="sphere":
        for p in o.data.polygons:p.use_smooth=True
    else:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new("Rounded edges","BEVEL");b.width=.06;b.segments=5
        o.modifiers.new("Normals","WEIGHTED_NORMAL")
    if parent:o.parent=parent;o.location=loc
    return o
def empty(name,loc,parent=None):
    o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;return o
cream=mat("Ivory textile",(.82,.72,.50)); brass=mat("Brass",(.68,.40,.12)); green=mat("Leaf",(.07,.34,.14)); iris=mat("Brown iris",(.19,.075,.026)); lip=mat("Lip",(.35,.105,.075)); grey=mat("Salt and pepper",(.16,.17,.18))
def person(name,x,shirt,pants,papa):
    r=empty(name,(x,0,0))
    obj("Torso","sphere",(0,0,1.16),(.39,.26,.48),shirt,r)
    obj("Neck","sphere",(0,0,1.58),(.15,.14,.19),skin,r)
    obj("Collar","sphere",(0,-.14,1.49),(.23,.14,.065),cream if papa else dark,r)
    if papa:
        for z in (1.13,1.28,1.40):obj("Button","sphere",(0,-.255,z),(.027,.018,.027),brass,r)
    else:obj("Pocket","cube",(.16,-.23,1.25),(.09,.025,.09),cream,r)
    for side in (-1,1):
        obj("Leg","sphere",(side*.17,0,.48),(.16,.17,.43),pants,r)
        obj("Shoe","sphere",(side*.17,-.07,.13),(.21,.30,.13),dark,r)
    h=empty(name+" head",(0,0,1.9),r);obj("Head","sphere",(0,0,0),(.43,.34,.43),skin,h)
    obj("Hair","sphere",(0,.045,.25),(.435,.35,.235),grey if papa else dark,h)
    for j in range(7):
        x=(j-3)*.095
        tuft=obj("Hair lock","sphere",(x,-.22,.31+(.05 if j<3 else 0)),(.10,.15,.12),grey if papa else dark,h)
        tuft.rotation_euler.y=-.3
    eyes=[]
    for side in (-1,1):
        obj("Ear","sphere",(side*.43,0,.01),(.105,.10,.14),skin,h)
        eye_root=empty("Eye control",(side*.15,-.30,.055),h);eyes.append(eye_root)
        obj("Eye","sphere",(0,0,0),(.115,.07,.135),white,eye_root)
        obj("Iris","sphere",(0,-.065,-.01),(.067,.029,.083),iris,eye_root)
        obj("Pupil","sphere",(0,-.088,-.01),(.04,.018,.056),dark,eye_root)
        obj("Catchlight","sphere",(-.016,-.106,.018),(.014,.007,.017),white,eye_root)
        obj("Cheek","sphere",(side*.255,-.264,-.09),(.10,.058,.073),skin,h)
        eye=obj("Brow","sphere",(side*.15,-.29,.22),(.12,.04,.035),dark,h)
        eye.rotation_euler.y=side*.16
    obj("Nose","sphere",(0,-.33,-.05),(.09,.08,.09),skin,h)
    mouth=obj("Mouth","sphere",(0,-.322,-.19),(.13,.045,.025),dark,h)
    obj("Lower lip","sphere",(0,-.314,-.235),(.10,.040,.022),lip,h)
    if papa:
        for side in (-1,1):
            o=obj("Mustache","sphere",(side*.078,-.34,-.12),(.11,.045,.043),dark,h);o.rotation_euler.y=side*.25
    arms=[]
    for side in (-1,1):
        a=empty("Arm",(side*.38,0,1.39),r)
        obj("Sleeve","sphere",(0,0,-.18),(.14,.14,.25),shirt,a);obj("Hand","sphere",(0,0,-.43),(.115,.115,.14),skin,a)
        arms.append(a)
    return r,h,arms,mouth,eyes
cast={"Aman":person("Aman",-.62,yellow,jeans,False),"Papa":person("Papa",.62,teal,tan,True)}
obj("Floor","cube",(0,0,-.12),(5,5,.10),floor)
obj("Wall","cube",(0,1.2,2.1),(5,.1,2.2),wall)
obj("Sofa back","cube",(0,.66,.78),(1.68,.22,.48),sofa)
obj("Sofa seat","cube",(0,.63,.32),(1.65,.44,.22),sofa)
for x in (-1.55,1.55):obj("Sofa arm","cube",(x,.54,.55),(.19,.39,.28),sofa)
for x in (-.95,.95):
    cushion=obj("Cushion","cube",(x,.39,.86),(.32,.10,.25),cream);cushion.rotation_euler.y=.14*x
obj("Rug","cube",(0,-.20,.015),(1.9,1.00,.02),cream)
obj("Baseboard","cube",(0,1.08,.12),(5,.05,.12),wood)
for x,z in ((-1.15,2.65),(.96,2.8)):
    obj("Picture frame","cube",(x,1.08,z),(.37,.045,.29),wood)
    obj("Picture","cube",(x,1.025,z),(.30,.018,.22),cream)
    obj("Abstract artwork","sphere",(x-.06,1.0,z),(.14,.015,.15),teal)
obj("Plant pot","cube",(-1.62,.35,.25),(.20,.20,.24),sofa)
for j in range(7):
    a=j*2.4
    o=obj("Plant leaf","sphere",(-1.62+.18*math.cos(a),.35+.13*math.sin(a),.62+.04*j),(.11,.035,.26),green)
    o.rotation_euler.y=.6*math.cos(a)
obj("Side table","cube",(1.35,-.08,.62),(.30,.32,.07),wood)
obj("Table stem","cube",(1.35,-.08,.28),(.08,.08,.28),wood)
prop=job["episode"]["prop"]
p=empty("Story prop",(-.62,-.38,.95),cast["Aman"][0])
# Place prop on Aman's front, independent of arm.
p.location=(.12,-.33,1.00)
if prop in ("phone","remote"):
    obj(prop,"cube",(0,0,0),(.105,.035,.18),dark,p)
    obj("Face","cube",(0,-.038,0),(.08,.008,.145),blue if prop=="phone" else tan,p)
elif prop=="cup":
    obj("Cup","sphere",(0,0,0),(.13,.12,.15),white,p)
    obj("Tea","sphere",(0,0,.12),(.105,.10,.025),wood,p)
else:
    obj("Handle","cube",(0,0,0),(.20,.045,.045),dark,p)
    for side in (-1,1):obj("Weight","sphere",(side*.20,0,0),(.08,.13,.13),red,p)
bpy.ops.object.camera_add(location=(0,-6.3,2.25))
cam=bpy.context.object;sc.camera=cam
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
aim(cam,(0,0,1.22));cam.data.type="ORTHO";cam.data.ortho_scale=5.25
fps=job["fps"];length=job["scene_seconds"];frames=fps*length
for i,s in enumerate(job["episode"]["scenes"]):
    a=i*frames+1; b=(i+1)*frames
    for f,phase in [(a,0),(a+max(1,frames//4),1),(a+max(2,frames//2),0),(a+max(3,3*frames//4),1),(b,0)]:
        f=min(b,f)
        for name,(r,h,arms,mouth,eyes) in cast.items():
            active=name==s["speaker"];action=s["action"] if active else "listen"
            r.location.z=(.09*phase if action=="celebrate" else 0)
            r.rotation_euler.y=(.035*phase if active else -.025)
            h.rotation_euler.y=(.12*phase if action in ("ask","shrug") else -.04*phase)
            h.rotation_euler.x=(.08*phase if active else -.04*phase)
            arms[0].rotation_euler.y=(-.75 if action in ("shrug","celebrate") else -.20)
            arms[1].rotation_euler.y=(1.25 if action in ("point","celebrate") else .70 if action=="shrug" else .20)
            arms[1].rotation_euler.x=(.35*phase if active else 0)
            mouth.scale.z=.018
            for o,paths in [(r,["location","rotation_euler"]),(h,["rotation_euler"]),(arms[0],["rotation_euler"]),(arms[1],["rotation_euler"]),(mouth,["scale"])]:
                for path in paths:o.keyframe_insert(data_path=path,frame=f)
        cam.data.ortho_scale=5.25 if i<3 else 4.85
        cam.data.keyframe_insert(data_path="ortho_scale",frame=f)
# Audio envelope is measured from final aligned voice slots, not generated guesses.
for i,s in enumerate(job["episode"]["scenes"]):
    a=i*frames+1
    for k in range(frames):
        f=a+k;t=k/fps
        for name,(r,h,arms,mouth,eyes) in cast.items():
            active=name==s["speaker"]
            amp=job.get("mouth",[[0]*frames for _ in range(4)])[i][k] if active else 0
            mouth.scale.z=.014+.085*amp
            mouth.scale.x=.11+.025*amp
            mouth.keyframe_insert("scale",frame=f)
            blink_phase=(t+(0.7 if name=="Aman" else 1.9))%3.1
            blink=max(.08,min(1,abs(blink_phase-1.5)/.10))
            for eye in eyes:
                eye.scale.z=blink
                eye.keyframe_insert("scale",frame=f)
# A gentle push-in, alternating two-shot and reaction framing.
for i,s in enumerate(job["episode"]["scenes"]):
    for k in (0,frames-1):
        f=i*frames+1+k
        focus=0 if i in (0,3) else (-.20 if s["speaker"]=="Aman" else .20)
        cam.location=(focus,-6.3,2.05)
        aim(cam,(focus,0,1.38))
        cam.data.ortho_scale=(4.75 if i in (0,3) else 4.25)-.12*k/max(1,frames-1)
        cam.keyframe_insert("location",frame=f);cam.keyframe_insert("rotation_euler",frame=f)
        cam.data.keyframe_insert("ortho_scale",frame=f)
sc.render.engine=job["engine"]
if sc.render.engine=="BLENDER_WORKBENCH":
    sh=sc.display.shading;sh.light="STUDIO";sh.color_type="MATERIAL";sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type="BOTH";sh.background_type="WORLD";sc.world.color=(.25,.27,.3)
    sc.display.render_aa="8"
else:
    if sc.render.engine=="CYCLES":
        sc.cycles.samples=24;sc.cycles.use_denoising=True
    elif sc.render.engine!="BLENDER_EEVEE":
        raise ValueError("Use BLENDER_EEVEE, BLENDER_WORKBENCH or CYCLES")
    sc.world.use_nodes=True;sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.18,.22,.30,1)
    for loc,power in [((-3,-4,5),700),((3,-3,3),350),((0,1,4),500)]:
        bpy.ops.object.light_add(type="AREA",location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape="DISK";o.data.size=4;aim(o,(0,0,1.3))
    sc.view_settings.view_transform="AgX"
sc.render.resolution_x=job["width"];sc.render.resolution_y=job["height"];sc.render.resolution_percentage=100
sc.render.fps=fps;sc.frame_start=1;sc.frame_end=frames*len(job["episode"]["scenes"])
sc.render.image_settings.file_format="PNG";sc.render.filepath=str(out/"frame_")
bpy.ops.wm.save_as_mainfile(filepath=str(out/"scene.blend"))
sc.frame_set(1)
bpy.ops.render.render(animation=True)
