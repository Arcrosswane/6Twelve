import bpy, math
from mathutils import Vector
from pathlib import Path

# Blender-authored warm interior details, expressed in the BlueprintHouseBuilder local frame.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.75, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    return m

wool=mat('Warm oat woven wool',(0.48,.34,.22)); rust=mat('Terracotta accent',(0.48,.16,.075)); cream=mat('Linen ivory',(0.76,.67,.53)); sage=mat('Sage green textile',(.20,.30,.20)); dark=mat('Aged walnut',(.16,.075,.035)); potmat=mat('Glazed forest ceramic',(.09,.20,.17),.32); leafmat=mat('Living leaf green',(.11,.29,.12)); leaflight=mat('Leaf highlights',(.24,.42,.14)); brass=mat('Brushed warm brass',(.47,.29,.095),.32,.65); rugmat=mat('Rug muted blue',(.12,.19,.22)); paper=mat('Art paper',(.82,.70,.49))

def cube(name, loc, scale, material, bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Soft crafted edges','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def cyl(name, loc, radius, depth, material, vertices=32, radius2=None):
    if radius2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    else: bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=radius2, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    mod=o.modifiers.new('Soft edges','BEVEL'); mod.width=.012; mod.segments=2; o.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); return o

def uv_sphere(name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    for p in o.data.polygons:p.use_smooth=True
    return o

def rug(name,x,y,z,sx,sy,material):
    cube(name+' | softly bound wool', (x,y,z+.025),(sx,sy,.05),material,.075)
    for inset, m in ((.12,cream),(.19,rust)):
        cube(name+' | handwoven border',(x,y,z+.053),(sx-inset,sy-inset,.012),m,.06)
    cube(name+' | inset field',(x,y,z+.062),(sx-.30,sy-.30,.012),material,.045)
    # Repeating little diamond rosettes make the rugs read as woven, not flat blocks.
    for ix in range(5):
      for iy in range(3):
        px=x-(sx-.48)/2+ix*(sx-.48)/4; py=y-(sy-.48)/2+iy*(sy-.48)/2
        o=uv_sphere(name+' | woven medallion',(px,py,z+.079),(.075,.11,.012),cream); o.rotation_euler.z=math.pi/4

# Living room rug, under the coffee table and seating cluster
rug('Living room heirloom rug',6.90,7.74,.54,3.50,2.60,rugmat)
# Bedroom rug beside the bed, leaving a soft landing at the bedside
rug('Bedroom bedside rug',5.70,10.35,3.54,1.20,2.20,wool)
# Dining nook rug, compact and clear of kitchen traffic
rug('Dining nook rug',1.85,3.00,.54,2.70,2.35,rust)

# Curtain pairs with a brass rail and softly folded fabric panels in front of the living windows.
def curtain(name,x,y,z,w,h,along_x=True):
    # For y-wall windows, width runs along x. Fabric is pleated from individual gently angled panels.
    rod=cyl(name+' | brass rod',(x,y,z+h+.10),.022,w+.36,brass,24); rod.rotation_euler.y=math.pi/2
    for side in (-1,1):
      panel_w=w*.25; px=x+side*w*.38
      # folded panels modeled as slim vertical cloth strips with slight alternating pleat depth
      for i in range(5):
        xx=px-panel_w/2+(i+.5)*panel_w/5
        o=cube(name+' | stitched linen fold',(xx,y,z+h*.50),(panel_w/5+.015,.07,h),cream if i%3 else wool,.025)
        o.rotation_euler.y=(.035 if i%2 else -.035)
      cube(name+' | tieback',(px,y-.045,z+h*.40),(.10,.12,.055),brass,.025)

curtain('Living window curtains A',4.60,1.46,1.40,1.40,1.35)
curtain('Living window curtains B',9.20,1.46,1.40,1.40,1.35)
curtain('Kitchen window curtains',1.60,12.53,1.60,1.20,1.10)
curtain('Bedroom window curtains',12.40,12.53,4.40,1.50,1.40)

# Three sculpted leafy floor plants to soften corners and add lived-in detail.
def plant(name,x,y,z,scale=1):
    z0=z
    cyl(name+' | saucer',(x,y,z0+.035*scale),.21*scale,.07*scale,brass)
    cyl(name+' | tapered ceramic planter',(x,y,z0+.24*scale),.18*scale,.38*scale,potmat,32,.25*scale)
    cyl(name+' | dark soil',(x,y,z0+.43*scale),.205*scale,.035*scale,dark)
    for i in range(9):
        a=i*2.399; height=(.42+(i%3)*.15)*scale; reach=(.16+(i%2)*.05)*scale
        start=Vector((x,y,z0+.43*scale)); end=Vector((x+math.cos(a)*reach,y+math.sin(a)*reach,z0+height))
        d=end-start; mid=(start+end)*.5
        leaf=uv_sphere(name+' | broad living leaf',mid,(.075*scale,.045*scale,d.length*.50),leaflight if i%3==0 else leafmat)
        leaf.rotation_euler=(0, math.atan2(d.x,d.z), a)
        cyl(name+' | stem',(x+math.cos(a)*reach*.48,y+math.sin(a)*reach*.48,z0+height*.72),.012*scale,height*.60,leafmat,12)

plant('Living room rubber plant',3.85,11.55,.54,1.12)
plant('Dining nook fern',2.85,4.65,.54,.82)
plant('Bedroom leafy plant',9.45,11.65,3.54,.92)

# Framed landscape artwork on clear interior wall runs. Frame, linen mat and inset painted field.
def art(name,x,y,z,w,h,wall_x=False):
    # Wall x position means the picture is mounted on a wall plane normal to X; width runs along Y.
    dims=(.10,w,h) if wall_x else (w,.10,h)
    cube(name+' | walnut frame',(x,y,z),dims,dark,.045)
    inset=(.025,w-.13,h-.13) if wall_x else (w-.13,.025,h-.13)
    offset=(.061,0,0) if wall_x else (0,.061,0)
    cube(name+' | cream mount',(x+offset[0],y+offset[1],z),inset,cream,.015)
    offset=(.077,0,0) if wall_x else (0,.077,0)
    painted=(.022,w-.24,h-.24) if wall_x else (w-.24,.022,h-.24)
    cube(name+' | landscape canvas',(x+offset[0],y+offset[1],z),painted,paper,.008)
    # abstract dusk hills as layered curved low-profile shapes
    for i,(dx,zz,m) in enumerate(((-.12,-.12,sage),(.08,-.24,rust))):
        if wall_x: cube(name+' | painted hill',(x+.091,y+dx,z+zz),(.012,w*.55,h*.20),m,.045)
        else: cube(name+' | painted hill',(x+dx,y+.091,z+zz),(w*.55,.012,h*.20),m,.045)

art('Living room landscape',8.00,12.45,2.15,1.30,.88)
art('Bedroom landscape',6.90,6.48,5.12,1.15,.78)

# A small inhabited side-table vignette: a reading lamp, shade, and a tiny book stack.
# Place it on the existing living room nightstand, not in a walkway.
cyl('Side table lamp | turned walnut base',(8.55,9.40,1.20),.10,.08,dark)
cyl('Side table lamp | brass stem',(8.55,9.40,1.38),.018,.30,brass,16)
cyl('Side table lamp | linen shade',(8.55,9.40,1.62),.15,.24,cream,32,.085)
for i,m in enumerate((rust,rugmat,cream)):
    cube('Living room | stacked paperback',(8.55,9.10,.54+.12+i*.045),(.23,.17,.035),m,.012)

# Apply transforms and export only these hand-authored interior details.
for o in bpy.context.scene.objects:
    bpy.context.view_layer.objects.active=o
    if o.type=='MESH':
      for p in o.data.polygons:p.use_smooth=True
      o.select_set(True)
    else:o.select_set(False)
bpy.ops.object.select_all(action='SELECT')
for o in bpy.context.selected_objects:
    if o.type=='MESH': bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
out=Path(__file__).resolve().parents[1]/'assets'/'models'/'environment'/'cozy_house_details.glb'
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_apply=True,export_yup=True,export_lights=False,export_cameras=False)
print('Exported',out,'objects',len(bpy.context.scene.objects))



# A separate first-person prop: a recognizable metal torch held in a modeled hand.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
black=mat('Flashlight graphite rubber',(.055,.067,.075),.32)
metal=mat('Flashlight brushed aluminum',(.28,.32,.34),.24,.78)
edge=mat('Flashlight knurled dark rings',(.11,.13,.14),.42,.3)
glass=mat('Flashlight clear lens',(.72,.82,.88),.18,.12)
skin=mat('Hand warm skin',(.50,.29,.19),.82)
skinlight=mat('Finger warm skin',(.60,.36,.25),.8)

def along_y(o, angle=0):
    o.rotation_euler.x=-math.pi/2
    o.rotation_euler.y=angle
    return o

# Cylindrical barrel with an enlarged reflector head, lens, bezel and repeated grip rings.
along_y(cyl('Torch | aluminum barrel',(0,.015,0),.047,.38,metal,48))
along_y(cyl('Torch | textured rubber grip',(0,-.115,0),.051,.17,black,48))
for i in range(9):
    along_y(cyl('Torch | grip ridge',(0,-.185+i*.018,0),.054,.008,edge,40))
along_y(cyl('Torch | flared lamp head',(0,.235,0),.078,.14,metal,48))
along_y(cyl('Torch | wide rim',(0,.306,0),.082,.025,edge,48))
along_y(cyl('Torch | glass lens',(0,.322,0),.067,.009,glass,48))
# Bright central LED, visible without relying on the beam to reveal the torch.
along_y(cyl('Torch | warm LED emitter',(0,.329,0),.027,.006,mat('LED ivory',(.95,.81,.52),.24),32))
# Side switch, tail cap, and front rim grooves.
button=cyl('Torch | rubber power button',(.054,-.015,.008),.018,.012,rust,24); button.rotation_euler.x=math.pi/2
along_y(cyl('Torch | tail cap',(0,-.205,0),.053,.035,edge,40))
for i in range(3):
    along_y(cyl('Torch | bezel groove',(0,.28+i*.014,0),.081,.004,black,48))
# Soft sculpted palm under the barrel and four individually shaped fingers curling around it.
uv_sphere('Hand | palm',(0,-.105,-.145),(.068,.112,.076),skin)
for i in range(4):
    x=-.048+i*.032
    uv_sphere('Hand | curled finger',(x,.005,-.105),(.019,.083,.024),skinlight)
    uv_sphere('Hand | fingertip',(x,.072,-.09),(.018,.027,.022),skin)
uv_sphere('Hand | thumb base',(.067,-.02,-.12),(.031,.070,.036),skin)
thumb=uv_sphere('Hand | thumb over torch',(.068,.055,-.072),(.027,.085,.028),skinlight); thumb.rotation_euler.x=-.30
# A subtle cuff at the wrist makes the hand read as an intentional held prop.
uv_sphere('Hand | dark jacket cuff',(0,-.195,-.15),(.073,.045,.079),black)

bpy.ops.object.select_all(action='SELECT')
for o in bpy.context.selected_objects:
    if o.type=='MESH':
        for poly in o.data.polygons: poly.use_smooth=True
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
torch_out=Path(__file__).resolve().parents[1]/'assets'/'models'/'props'/'held_flashlight.glb'
torch_out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(torch_out),export_format='GLB',export_apply=True,export_yup=True,export_lights=False,export_cameras=False)
print('Exported',torch_out,'objects',len(bpy.context.scene.objects))
