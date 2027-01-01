"""Rebuild a short motion study with new geometry and sampled transforms."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector, Quaternion

LIBRARY = Path(__file__).resolve().parent.parent / "assets" / "poses.json"
PALETTE = {
    # base colour, metalness, roughness, glow
    "slate": ("162435", .44, .30, 0),
    "back": ("101e2d", .03, .56, 0),
    "stripe": ("24485e", .12, .45, .045),
    "ink": ("0a111d", .25, .37, 0),
    "steel": ("77a4bd", .72, .22, 0),
    "gunmetal": ("365069", .62, .32, 0),
    "ivory": ("f6e7c9", .24, .36, 0),
    "brass": ("ee9952", .74, .32, .08),
    "amber": ("ff8625", .21, .32, 1.6),
    "core": ("ffd160", .18, .24, 3.25),
    "cherry": ("793327", .12, .45, 0),
    "plum": ("462235", .04, .54, 0),
    "jade": ("169e94", .41, .23, .19),
    "mint": ("5ee8cf", .30, .28, .56),
    "ice": ("a8fff6", .14, .36, 1.63),
    "lake": ("124f69", .42, .31, 0),
}
materials, groups = {}, []


def rgba(code):
    def channel(i):
        v = int(code[i:i+2], 16) / 255
        return v / 12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return (*(channel(i) for i in (0,2,4)), 1)


def material(code):
    if code in materials:
        return materials[code]
    rgb, metal, rough, light = PALETTE[code]
    m = bpy.data.materials.new(code)
    if m.node_tree is None:
        m.use_nodes = True
    m.diffuse_color = rgba(rgb)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = p.inputs["Emission Color"].default_value = m.diffuse_color
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Emission Strength"].default_value = light
    materials[code] = m
    return m


def link(group, name, data):
    o = bpy.data.objects.new(name, data)
    groups[group].objects.link(o)
    return o


class Model:
    def __init__(self):
        self.verts, self.faces, self.coats = [], [], []

    def box(self, pos, size, coat, angle=0):
        q = Quaternion((0,1,0), math.radians(angle))
        start = len(self.verts)
        w,h,d = [v/2 for v in size]
        for z in (-d,d):
            for x,y in [(-w,-h),(w,-h),(w,h),(-w,h)]:
                self.verts.append(Vector(pos) + q @ Vector((x,y,z)))
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.faces.append(tuple(i+start for i in face))
            self.coats.append(coat)
        return self

    def save(self, name, group=0, bevel=.004):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        colors = list(dict.fromkeys(self.coats))
        for label in colors:
            me.materials.append(material(label))
        for face, key in zip(me.polygons, self.coats):
            face.material_index = colors.index(key)
        me.update()
        ob = link(group,name,me)
        if bevel:
            edge = ob.modifiers.new("Edge light","BEVEL")
            edge.segments = 2
            edge.width = bevel
            edge.limit_method = "ANGLE"
            edge.harden_normals = True
        return ob


def strike():
    hammer = Model()
    hammer.box((.208,0,0),(.833,.089,.087),"cherry")
    for i in range(5):
        hammer.box((-.128+i*.067,0,0),(.055,.101,.099),"plum")
    for x in (-.195,.189,.458):
        hammer.box((x,0,0),(.046,.118,.115),"brass")
    hammer.box((.582,0,.032),(.217,.175,.278),"gunmetal")
    hammer.box((.582,0,-.127125),(.205,.185,.05825),"steel")
    hammer.box((.582,0,.194),(.18,.147,.046),"steel")
    hammer.box((.582,0,.032),(.051,.182,.263),"brass")
    hammer.box((.582,0,.032),(.077,.195,.077),"ink",45)
    hammer.box((.582,0,.032),(.048,.201,.048),"core",45)
    hammer.save("Hammer",bevel=.006)
    Model().box((0,0,0),(.218,.218,.218),"amber").save("Target",bevel=.012)
    anvil = Model()
    for z,w,d,h,coat in [(-.042,.89,.53,.084,"steel"),(-.125,.742,.48,.081,"slate"),
                         (-.207,.514,.397,.083,"gunmetal"),(-.315,.35,.342,.135,"slate"),
                         (-.415,.427,.379,.065,"brass"),(-.493,.525,.414,.098,"slate"),
                         (-.612,.75,.551,.14,"gunmetal"),(-.8,1.12,.96,.235,"cherry")]:
        anvil.box((-.069,0,z),(w,d,h),coat)
    anvil.save("Block",1,.011)
    return "Hammer"


def parry():
    blade = Model()
    blade.box((0,0,-.011),(.103,.063,.62),"plum")
    for z in (-.28,-.168,.065,.159):
        blade.box((0,0,z),(.122,.08,.035),"brass")
    blade.box((0,0,-.301),(.152,.089,.103),"steel")
    blade.box((0,0,.261),(.662,.091,.124),"slate")
    for side in (-1,1):
        blade.box((side*.34,0,.317),(.105,.093,.154),"brass")
        blade.box((side*.107,0,.821),(.038,.062,1.015),"mint")
        blade.box((side*.056,0,.821),(.064,.071,1.015),"jade")
    blade.box((0,0,.778),(.05,.081,.91),"gunmetal")
    blade.box((0,0,.295),(.16,.129,.16),"brass",45)
    blade.box((0,0,.295),(.099,.141,.099),"ice",45)
    blade.box((0,0,1.381),(.163,.054,.163),"mint",45)
    blade.box((0,0,1.315),(.121,.068,.135),"jade")
    blade.save("Blade")
    bolt = Model()
    bolt.box((-.592,0,0),(.848,.037,.037),"cherry")
    for x in (-.88,-.34,-.26):
        bolt.box((x,0,0),(.043,.048,.048),"brass")
    bolt.box((-.943,0,0),(.159,.045,.129),"ivory")
    bolt.box((-.912,0,0),(.073,.135,.051),"amber")
    for i,size in enumerate([.075,.128,.092,.061,.028]):
        bolt.box((-.18+.04*i,0,0),(.04,size,size),"amber" if i<3 else "core")
    bolt.save("Bolt",bevel=.002)
    return "Blade"


def bank():
    for name, s in [("Low wing",1),("High wing",-1)]:
        m = Model()
        m.box((s*.084,0,-.126),(.562,.086,.252),"slate")
        m.box((s*.145,0,-.297),(.696,.084,.095),"brass")
        m.box((s*.125,0,-.404),(.688,.076,.121),"gunmetal")
        for i in range(5):
            x = -.032 + i*.136
            length = .48+i*.097
            m.box((s*x,0,-.465-length*.5),(.132,.086,length),
                  ["gunmetal","gunmetal","jade","jade","mint"][i])
            m.box((s*x,0,-.371-length),(.132,.087,.054),"brass" if i < 4 else "core")
        m.box((s*.163,0,-.178),(.116,.11,.116),"ice",45)
        m.save(name,bevel=.006)
    # Build a small keel between the hinges. It follows their midpoint.
    m = Model()
    m.box((0,0,0),(.339,.218,.832),"slate")
    m.box((0,0,.295),(.371,.235,.16),"brass")
    m.box((0,0,.484),(.257,.178,.217),"ivory")
    m.box((0,.113,.124),(.184,.04,.284),"mint")
    m.box((0,0,-.471),(.216,.152,.126),"amber")
    m.save("Keel",bevel=.015)
    path = link(0,"Path",None)
    path.empty_display_type = "PLAIN_AXES"
    path.empty_display_size = .13
    surface = Model()
    surface.box((0,0,-.065),(60,60,.13),"lake")
    for i in range(-15,16):
        surface.box((0,1.5*i,-.001),(51,.021,.004),"stripe")
        surface.box((1.5*i,0,-.001),(.016,51,.003),"stripe")
    surface.save("Waterline",1,0)
    return "Low wing"


def relay():
    rod = Model()
    rod.box((-.05,0,0),(.97,.048,.048),"gunmetal")
    for x in (-.47,.19,.263,.388):
        rod.box((x,0,0),(.045,.064,.064),"brass")
    rod.save("Staff")
    ring = Model()
    for s in (-1,1):
        ring.box((s*.222,0,0),(.06,.071,.294),"brass")
        ring.box((0,0,s*.222),(.294,.071,.06),"brass")
        for v in (-1,1):
            ring.box((s*.167,0,v*.167),(.124,.062,.124),"slate")
            ring.box((s*.167,0,v*.167),(.071,.069,.071),"mint",45)
    ring.box((0,0,0),(.207,.09,.207),"jade",45)
    ring.box((0,0,0),(.123,.107,.123),"ice",45)
    ring.save("Crystal",bevel=.005)
    body = Model()
    body.box((0,.003,0),(.036,.137,.047),"ink")
    body.box((0,.067,.005),(.056,.048,.056),"brass")
    for i in (-1,1):
        body.box((i*.017,.099,.022),(.005,.042,.006),"ink")
    body.save("Visitor",bevel=.003)
    for name, y in [("Forewing",1),("Hindwing",-1)]:
        for letter,x in [("L",1),("R",-1)]:
            m = Model()
            for j,(left,right) in enumerate([(0,6),(0,7),(1,8),(3,8),(5,7)]):
                unit = .0207 if y == 1 else .0187
                for i in range(left,right):
                    key = "slate" if i in (left,right-1) or j == 4 else "jade"
                    if j == 1 and i in (2,3,4,5): key = "mint"
                    if j == 2 and i in (4,5): key = "core"
                    m.box((x*(i+.53)*unit,y*(j+.55)*unit*1.09,y*.004),
                          (unit,unit*1.09,.007),key)
            m.save(name+" "+letter,bevel=.00041)
    return "Visitor"


def stride():
    """A pair of rigid soles, a moving weight and fixed contact marks."""
    for title, shell, trim in [("Lead boot", "jade", "mint"), ("Trail boot", "cherry", "brass")]:
        part = Model()
        part.box((0, 0, -.280), (.243, .249, .543), shell)
        part.box((0, -.002, -.475), (.252, .255, .045), trim)
        part.box((0, 0, -.567), (.237, .242, .03), "ink")
        part.box((0, 0, -.643), (.25, .25, .152), "slate")
        part.box((0, -.127, -.668), (.165, .005, .02), trim)
        # Clear edges allow exact heel and toe measurements in sole.py.
        part.box((0, 0, -.7345), (.25, .25, .031), trim)
        part.save(title, 0, 0)
    bar = Model()
    bar.box((0, 0, -.013), (.106, .545, .106), "gunmetal")
    bar.box((0, 0, .089), (.21, .567, .13), "slate")
    bar.box((0, 0, .166), (.219, .576, .039), "steel")
    bar.box((0, 0, .213), (.19, .533, .056), "ivory")
    bar.box((0, -.288, .096), (.052, .016, .059), "ivory")
    bar.save("Balance")
    ticks = Model()
    for i in range(-20, 21):
        ticks.box((i*.13, -.57, .001), (.012, .085 if i % 3 == 0 else .038, .002), "steel")
    for x, trim in [(-1.17, "brass"), (-.39, "mint"), (.39, "brass"), (1.17, "mint")]:
        for edge in (-.125, .125):
            ticks.box((x+edge, -.416, .001), (.012, .111, .002), trim)
        ticks.box((x, -.466, .001), (.26, .012, .002), trim)
    ticks.save("Ground marks", 1, 0)
    return "Lead boot"


def glance():
    """A small training head with one shared eye control in head space."""
    head = Model()
    head.box((0, 0, 0), (1.31, .78, .98), "slate")
    head.box((0, -.074, .022), (1.335, .48, .93), "jade")
    head.box((0, -.387, .01), (1.26, .085, .91), "brass")
    head.box((0, -.431, .012), (1.225, .076, .873), "ivory")
    head.box((0, -.085, .464), (1.24, .625, .115), "jade")
    head.box((0, -.382, .438), (1.236, .066, .053), "mint")
    for i in (-1, 1):
        head.box((i*.682, -.02, 0), (.123, .43, .455), "gunmetal")
        head.box((i*.744, -.02, 0), (.042, .29, .315), "brass")
        head.box((i*.766, -.02, 0), (.021, .158, .165), "core")
        head.box((i*.424, -.47, -.122), (.145, .009, .043), "brass")
    hub = head.save("Head", bevel=.012)
    neck = Model()
    neck.box((.155, .032, -.652), (.38, .392, .582), "ink")
    neck.box((.155, .032, -.632), (.44, .412, .064), "brass")
    neck.box((.155, .032, -.841), (1.015, .553, .289), "jade")
    neck.box((.155, -.249, -.831), (.52, .023, .049), "mint")
    neck.save("Collar", 1, .011)
    whites, dark, corners = Model(), Model(), Model()
    for i in (-1, 1):
        whites.box((i*.298, 0, 0), (.362, .008, .174), "ice")
        dark.box((i*.298, 0, 0), (.141, .008, .177), "ink")
        corners.box((i*.124, 0, .024), (.052, .008, .055), "cherry")
    # The eye pair inherits the blink, which inherits the head rotation.
    lids = Model()
    for i in (-1, 1):
        lids.box((i*.298, 0, 0), (.371, .009, .021), "cherry")
    lids.save("Lids", bevel=0).parent = hub
    slot = whites.save("Blink", bevel=0)
    slot.parent = hub
    dark.save("Gaze", bevel=0).parent = slot
    corners.save("Smile", bevel=0).parent = hub
    Model().box((0, 0, 0), (.21, .01, .051), "cherry").save("Mouth", bevel=0).parent = hub
    cue = Model()
    cue.box((0, 0, 0), (.153, .135, .153), "brass", 45)
    cue.box((0, -.07, 0), (.117, .03, .117), "core", 45)
    cue.box((-.156, .003, 0), (.045, .04, .045), "amber", 45)
    cue.box((.16, .011, 0), (.045, .04, .045), "amber", 45)
    cue.save("Signal")
    return "Gaze"


def animate(obj, rows, at):
    obj.rotation_mode = "QUATERNION"
    for t,*r in rows:
        obj.location = r[:3]
        obj.rotation_quaternion = Quaternion(r[3:7]).normalized()
        for prop in ("location","rotation_quaternion"):
            obj.keyframe_insert(data_path=prop,frame=at(t))
        if obj.type == "CAMERA":
            for prop,value in zip(("lens","shift_x","shift_y"),r[7:]):
                setattr(obj.data,prop,value)
                obj.data.keyframe_insert(data_path=prop,frame=at(t))
        else:
            obj.scale = r[7:]
            obj.keyframe_insert(data_path="scale",frame=at(t))
    obj.animation_data.action.name = "Study / " + obj.name


def keel(lesson):
    left = lesson["tracks"]["Low wing"]
    right = lesson["tracks"]["High wing"]
    travel = lesson["tracks"]["Path"]
    keys, old = [], None
    for a,b,r in zip(left,right,travel):
        p = (Vector(a[1:4])+Vector(b[1:4]))*.5
        # Local X follows the hinges. The nose follows the sampled flight path.
        x = (Vector(a[1:4])-Vector(b[1:4])).normalized()
        z = (p-Vector(r[1:4])).normalized()
        y = z.cross(x).normalized()
        z = x.cross(y).normalized()
        from mathutils import Matrix
        q = Matrix([x,y,z]).transposed().to_quaternion()
        if old is not None:
            q.make_compatible(old)
        old = q.copy()
        keys.append([a[0],*p,*q,1.,1.,1.])
    return keys


def light(name, pos, color, power, width, focus=(0,0,.17)):
    data = bpy.data.lights.new(name,"AREA")
    data.shape = "DISK"
    data.size = width
    data.color = rgba(color)[:3]
    data.energy = power
    ob = link(2,name,data)
    ob.location = pos
    ob.rotation_euler = (Vector(focus)-ob.location).to_track_quat("-Z","Y").to_euler()
    return ob


def horizon(scene):
    world = scene.world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    def node(code,x):
        ob = nt.nodes.new("ShaderNode"+code)
        ob.location = (x,0)
        return ob
    normal = node("TexCoord",-1100)
    split = node("SeparateXYZ",-900)
    value = node("MapRange",-710)
    value.inputs[1].default_value = -.39
    value.inputs[2].default_value = .14
    gradient = node("ValToRGB",-470)
    ramp = gradient.color_ramp
    ramp.elements[0].color = rgba("061127")
    ramp.elements[1].color = rgba("042842")
    ramp.elements.new(.44).color = rgba("133451")
    ramp.elements.new(.74).color = rgba("4988a1")
    back = node("Background",-120)
    output = node("OutputWorld",120)
    nt.links.new(normal.outputs["Normal"],split.inputs[0])
    nt.links.new(split.outputs["Z"],value.inputs[0])
    nt.links.new(value.outputs[0],gradient.inputs[0])
    nt.links.new(gradient.outputs[0],back.inputs[0])
    nt.links.new(back.outputs[0],output.inputs[0])


def wake(lesson,at):
    # Mark only the submerged tip. The trailing ripples are secondary coaching cues.
    for t,*r in lesson["tracks"]["Low wing"]:
        if not 180 <= t <= 185:
            continue
        p = Vector(r[:3])+Quaternion(r[3:7]) @ Vector((.593,-.043,-1.333))
        m = Model()
        for side in (-1,1):
            m.box((.15*side,0,0),(.25,.054,.009),"ice")
        ob = m.save("Wake " + str(t),1,.001)
        ob.location = (p.x,p.y,.006)
        ob.rotation_euler.z = -.46
        for offset,x,y in [(-1,.0001,.0001),(0,.25,.61),(3,.96,.73),(6,1.47,.43),(9,1.74,.0001)]:
            ob.scale = (x,y,min(1,5*y))
            ob.keyframe_insert(data_path="scale",frame=at(t+offset))


def stage(study, lesson, at):
    far = study == "bank"
    width = 8 if far else 3.9
    floor = {"strike": -.918, "stride": 0.0}.get(study, -1.5)
    if not far:
        wall = Model()
        wall.box((0,width+.1,1.),(38,.2,24),"back")
        wall.box((0,0,floor-.05),(32,14,.1),"back")
        for i in range(-15,16):
            wall.box((i*.94,width-.01,1),(.013,.011,13),"stripe")
        for i in range(-4,9):
            wall.box((0,width-.02,i*.94),(31,.01,.013),"stripe")
        wall.save("Measurement wall",1,0)
    else:
        # Posts retain a sense of speed as the camera follows the wings.
        for side in (-1,1):
            row = Model()
            for y in range(-16,23,3):
                x = side * 8.3
                row.box((x,y,.67),(.18,.18,1.34),"gunmetal")
                row.box((x,y,1.32),(.226,.226,.172),"amber")
            row.save("Posts "+str(side),1,.007)
    scale = 2.5 if far else 1
    light("Cool softbox",(-2*scale,-3*scale,4*scale),"a4dbff",302*scale**2,3*scale)
    light("Amber edge",(2*scale,.89*scale,2.45*scale),"ffa260",428*scale**2,1.71*scale)
    light("Sky",(-1*scale,2*scale,2.3*scale),"43ccff",142*scale**2,2*scale)
    if not far:
        light("Wash",(-1.,.94,1.5),"388ccc",63,2.45,(0,width,.1))
    if study == "glance":
        light("Cheek bounce", (1.75, -2.65, -.55), "ffd59a", 68, 1.85)
        return
    if study == "stride":
        light("Toe bounce", (2.3, -1.7, .66), "99ccfd", 70, 1.7)
        return
    frame, loc, hue, amount = {
        "strike":(23,(0,-.28,.129),"ff8824",19),
        "bank":(182,(0,.16,.24),"a8ffff",18),
        "parry":(265,(0,-.12,.06),"ffc063",51),
        "relay":(191,(0,-.123,.056),"6affed",12),
    }[study]
    lamp = bpy.data.lights.new("Response","POINT")
    lamp.color = rgba(hue)[:3]
    lamp.shadow_soft_size = .182
    ob = link(2,"Response",lamp)
    ob.location = loc
    for i,v in [(-3,0),(-1,0),(0,.57),(1,1),(3,.44),(7,.121),(11,.04)]:
        lamp.energy = v*amount
        lamp.keyframe_insert(data_path="energy", frame=at(frame+i))
    return ob


def pose_file(src, lesson_id, table):
    """Use a single exported study. Only numeric transform values may differ."""
    reference = table["lessons"][lesson_id]
    if src is None:
        return reference
    if not src.is_file() or src.stat().st_size > 1024*1024:
        raise ValueError("Choose a pose JSON file smaller than 1 MiB.")
    data = json.loads(src.read_text(encoding="utf-8-sig"))
    if (not isinstance(data, dict) or data.get("schema") != table["schema"] or
            data.get("layout") != table["layout"] or not isinstance(data.get("lessons"), dict) or
            set(data["lessons"]) != {lesson_id}):
        raise ValueError("Use a single shot atlas export for " + lesson_id + ".")
    study = data["lessons"][lesson_id]
    if not isinstance(study, dict) or set(study) != set(reference):
        raise ValueError("Pose description does not match " + lesson_id)
    for name, value in reference.items():
        if name != "tracks" and study[name] != value:
            raise ValueError("Use the original " + name + " and retime with --start or --stretch.")
    tracks = study["tracks"]
    if not isinstance(tracks, dict) or set(tracks) != set(reference["tracks"]):
        raise ValueError("Unexpected object list.")
    for name, rows in tracks.items():
        original = reference["tracks"][name]
        if not isinstance(rows, list) or len(rows) != len(original):
            raise ValueError("Unexpected number of poses on " + name)
        for row, target in zip(rows, original):
            if (not isinstance(row, list) or len(row) != 11 or
                    type(row[0]) is not int or row[0] != target[0] or
                    any(type(v) not in (int, float) or not -10000 <= v <= 10000 for v in row)):
                raise ValueError("Invalid transform on " + name)
            if not .999 < sum(v*v for v in row[4:8]) < 1.001:
                raise ValueError("Expected a normalized WXYZ quaternion on " + name)
            if name == "Framing":
                if not 1 <= row[8] <= 5000 or max(abs(v) for v in row[9:]) > 5:
                    raise ValueError("Invalid camera lens or shift.")
            elif min(row[8:]) <= 0:
                raise ValueError("Expected a positive scale on " + name)
    return {**reference, "tracks": tracks}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    builders = {"strike":strike, "bank":bank, "parry":parry, "relay":relay, "stride":stride, "glance":glance}
    ap.add_argument("lesson", choices=builders)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--poses", type=Path, help="Single JSON export from the shot atlas")
    ap.add_argument("--start", type=int)
    ap.add_argument("--stretch", type=int, default=1, choices=range(1,9))
    a = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not bpy.app.background or bpy.data.filepath:
        ap.error("Start Blender in a new background session with --factory-startup.")
    if a.out.exists() or a.out.is_symlink() or a.out.suffix.lower() != ".blend" or not a.out.parent.is_dir():
        ap.error("Choose a new .blend file in an existing directory.")
    try:
        lesson = pose_file(a.poses, a.lesson, json.loads(LIBRARY.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError) as err:
        ap.error(str(err))
    origin, last = lesson["range"]
    start = origin if a.start is None else a.start

    def at(f):
        return start + (f-origin)*a.stretch

    if start < 1 or at(last+16) > 1048574:
        ap.error("Choose a range of valid positive Blender frames.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = lesson["title"] + " / " + a.lesson
    for label in ("01  Motion","02  Stage","03  Light","04  Camera"):
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        groups.append(group)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.fps = lesson["fps"]
    scene.render.filepath = "//review/" + a.lesson + "-####"
    scene.render.use_overwrite = False
    scene.frame_start, scene.frame_end = at(origin), at(last)
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.066,.091,.135)
    target = builders[a.lesson]()
    camera = bpy.data.cameras.new("Framing")
    camera.sensor_width = 36.
    camera.sensor_fit = "HORIZONTAL"
    camera.clip_start = .018
    scene.camera = link(3,"Framing",camera)
    for label,rows in lesson["tracks"].items():
        animate(scene.objects[label],rows,at)
    if a.lesson == "bank":
        animate(scene.objects["Keel"], keel(lesson), at)
        wake(lesson,at)
        horizon(scene)
        view = scene.camera.copy()
        view.name = "Wide study"
        view.data = scene.camera.data.copy()
        view.data.name = "Wide study"
        view.data.sensor_width = 55
        groups[3].objects.link(view)
        scene.camera = view
    stage(a.lesson,lesson,at)
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for bucket in strip.channelbags:
                    for curve in bucket.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation = "LINEAR"
    for f,label in lesson["beats"]:
        scene.timeline_markers.new(label,frame=at(f))
    guide = bpy.data.texts.new("Start here.txt")
    guide.write("MOTION STUDY  /  " + lesson["title"] + "\n\n")
    guide.write("Press Numpad 0 for the camera, then Space to play.\n")
    guide.write("Select "+target+" and open the Graph Editor for sampled keys.\n")
    if a.lesson == "glance":
        guide.write("The paired pupils move in Blink space, under Head. Negative local X looks left.\n")
        guide.write("Set playback sync to Play Every Frame for a pose review.\n")
        guide.write("Slide the Head keys later. Keep Gaze and Signal fixed. Watch in camera view.\n")
    elif a.lesson == "stride":
        guide.write("Track the mint sole against its two fixed ground marks.\n")
        guide.write("The near heel holds first. When the sole lies flat, switch to the toe.\n")
        guide.write("These independent teaching shapes use a new camera and stage.\n")
    else:
        guide.write("Practice geometry. Source camera movement in a 16 by 9 study frame.\n")
    guide.write("Position, rotation and scale are local to this study. Inspect contact again after edits.\n\n")
    for f,label in lesson["beats"]:
        guide.write(str(at(f)).rjust(5)+"    "+label+"\n")
    if a.lesson == "bank":
        guide.write("Wide study reveals the far tip. Switch to Framing for the original lens.\n")
    scene.frame_set(at(lesson["focus"]))
    bpy.ops.object.select_all(action="DESELECT")
    ob = scene.objects[target]
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = "CAMERA"
                view.region_3d.view_camera_zoom = 6
                view.overlay.show_overlays = False
                view.shading.type = "SOLID"
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
    if a.out.exists() or a.out.is_symlink():
        raise FileExistsError(a.out)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    print("Saved",a.lesson,scene.frame_start,scene.frame_end,len(bpy.data.actions),"actions")


if __name__ == "__main__":
    main()
