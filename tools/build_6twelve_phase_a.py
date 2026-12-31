"""Create the Phase A architectural shell for 6TWELVE in the active Blender file.

Run from Blender's Python Console. Uses metres, X=house width, Y=front-to-back,
Z=up. Architecture is kept procedural and grouped for later refinement/export.
"""
import bpy
import math
from mathutils import Vector

OUT = bpy.path.abspath('//')

# Fresh, empty startup scene was inspected before running this script.
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for coll in list(bpy.data.collections):
    if coll.name != 'Collection':
        bpy.data.collections.remove(coll)
root = bpy.context.scene.collection
base_coll = bpy.data.collections.get('Collection')
if base_coll:
    base_coll.name = 'Architecture_Exterior'

def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        root.children.link(c)
    return c

EXTERIOR = coll('Architecture_Exterior')
GROUND = coll('Architecture_GroundFloor')
FIRST = coll('Architecture_FirstFloor')
ATTIC = coll('Architecture_Attic')
DOORS = coll('Doors')
WINDOWS = coll('Windows')
STAIRS = coll('Staircases')
GARAGE = coll('Garage')
LIGHTS = coll('Lighting')

def mat(name, color, rough=0.75, metallic=0.0, transmission=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Base Color'].default_value = (*color, 1.0)
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metallic
        if 'Transmission Weight' in bs.inputs:
            bs.inputs['Transmission Weight'].default_value = transmission
    return m

MAT_PLASTER = mat('Plaster | warm off-white', (0.72, 0.69, 0.62), .88)
MAT_BRICK = mat('Masonry | muted red brick', (0.34, 0.12, 0.085), .82)
MAT_TRIM = mat('Painted trim | ivory', (0.82, 0.79, 0.70), .58)
MAT_FLOOR = mat('Floor | oak boards', (0.34, 0.20, 0.105), .62)
MAT_CONCRETE = mat('Concrete | garage and steps', (0.30, 0.31, 0.30), .9)
MAT_ROOF = mat('Roof | charcoal shingles', (0.075, 0.09, 0.105), .78)
MAT_WOOD = mat('Door | stained timber', (0.22, 0.105, 0.048), .48)
MAT_METAL = mat('Metal | dark hardware', (0.10, 0.115, 0.12), .32, .75)
MAT_GLASS = mat('Window glass | clear', (0.35, 0.52, 0.59), .16, .05, .72)

def link_obj(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def box(name, loc, dims, material, collection, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new('Small eased edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    link_obj(o, collection)
    return o

def beam(name, a, b, width, depth, material, collection):
    a, b = Vector(a), Vector(b)
    delta = b - a
    o = box(name, (a+b)*0.5, (width, depth, delta.length), material, collection, .015)
    o.rotation_euler[1] = math.atan2(delta.x, delta.z)
    return o

def wall_x(name, x0, x1, y, z0, z1, material, collection):
    return box(name, ((x0+x1)/2, y, (z0+z1)/2), (x1-x0, .24, z1-z0), material, collection, .012)

def wall_y(name, x, y0, y1, z0, z1, material, collection):
    return box(name, (x, (y0+y1)/2, (z0+z1)/2), (.24, y1-y0, z1-z0), material, collection, .012)

def x_open_wall(name, x0, x1, y, z0, z1, openings, material, collection):
    """Build a wall along X. Opening tuples are (center,width,sill,head)."""
    openings = sorted(openings)
    cuts = [(c-w/2, c+w/2, sill, head) for c,w,sill,head in openings]
    xs = [x0] + [v for lo,hi,_,_ in cuts for v in (lo,hi)] + [x1]
    xs = sorted(set(max(x0, min(x1, v)) for v in xs))
    for i in range(len(xs)-1):
        a,b = xs[i],xs[i+1]
        mid=(a+b)/2
        cut=next((c for c in cuts if c[0] <= mid <= c[1]), None)
        if cut:
            sill,head=cut[2],cut[3]
            if sill>z0+.001: wall_x(name+'_sill',a,b,y,z0,sill,material,collection)
            if z1>head+.001: wall_x(name+'_header',a,b,y,head,z1,material,collection)
        elif b-a>.001:
            wall_x(name,a,b,y,z0,z1,material,collection)

def y_open_wall(name, x, y0, y1, z0, z1, openings, material, collection):
    """Build a wall along Y. Opening tuples are (center,width,sill,head)."""
    cuts = [(c-w/2,c+w/2,sill,head) for c,w,sill,head in sorted(openings)]
    ys=[y0]+[v for lo,hi,_,_ in cuts for v in (lo,hi)]+[y1]
    ys=sorted(set(max(y0,min(y1,v)) for v in ys))
    for i in range(len(ys)-1):
        a,b=ys[i],ys[i+1]; mid=(a+b)/2
        cut=next((c for c in cuts if c[0] <= mid <= c[1]),None)
        if cut:
            sill,head=cut[2],cut[3]
            if sill>z0+.001: wall_y(name+'_sill',x,a,b,z0,sill,material,collection)
            if z1>head+.001: wall_y(name+'_header',x,a,b,head,z1,material,collection)
        elif b-a>.001:
            wall_y(name,x,a,b,z0,z1,material,collection)

def frame_x(name, x, y, z, w, h, collection, wood=MAT_TRIM, pane=True):
    t=.075
    box(name+'_Frame_L',(x-w/2+t/2,y,z),(t,.10,h),wood,collection,.012)
    box(name+'_Frame_R',(x+w/2-t/2,y,z),(t,.10,h),wood,collection,.012)
    box(name+'_Frame_T',(x,y,z+h/2),(w,.10,t),wood,collection,.012)
    box(name+'_Frame_Sill',(x,y,z-h/2),(w,.16,t),wood,collection,.012)
    if pane:
        box(name+'_Glass',(x,y+.015,z),(w-t,.025,h-t),MAT_GLASS,collection)
        box(name+'_Mullion',(x,y,z),(t*.55,.11,h-t),wood,collection,.008)

def frame_y(name, x, y, z, w, h, collection, wood=MAT_TRIM, pane=True):
    t=.075
    box(name+'_Frame_L',(x,y-w/2+t/2,z),(.10,t,h),wood,collection,.012)
    box(name+'_Frame_R',(x,y+w/2-t/2,z),(.10,t,h),wood,collection,.012)
    box(name+'_Frame_T',(x,y,z+h/2),(.10,w,t),wood,collection,.012)
    box(name+'_Frame_Sill',(x,y,z-h/2),(.16,w,t),wood,collection,.012)
    if pane:
        box(name+'_Glass',(x-.015,y,z),(.025,w-t,h-t),MAT_GLASS,collection)
        box(name+'_Mullion',(x,y,z),(.11,t*.55,h-t),wood,collection,.008)

def door_x(name, x, y, zfloor, width, height, collection, open_angle=0.0):
    # Door leaf remains a separate, pivot-ready object with origin at hinge.
    hinge_x=x-width/2
    leaf=box(name+'_Leaf',(x,y,zfloor+height/2),(width,.065,height),MAT_WOOD,collection,.025)
    leaf.location.x=hinge_x+width/2
    leaf.rotation_euler[2]=math.radians(open_angle)
    # frame jambs and lintel, opening itself remains clear in the wall
    box(name+'_Jamb_L',(x-width/2-.055,y,zfloor+height/2),(.11,.18,height+.06),MAT_TRIM,collection,.01)
    box(name+'_Jamb_R',(x+width/2+.055,y,zfloor+height/2),(.11,.18,height+.06),MAT_TRIM,collection,.01)
    box(name+'_Lintel',(x,y,zfloor+height+.05),(width+.22,.18,.10),MAT_TRIM,collection,.01)
    box(name+'_Handle',(x+width*.32,y-.055,zfloor+1.0),(.045,.045,.12),MAT_METAL,collection,.012)

def door_y(name, x, y, zfloor, width, height, collection, open_angle=0.0):
    box(name+'_Leaf',(x,y,zfloor+height/2),(.065,width,height),MAT_WOOD,collection,.025)
    box(name+'_Jamb_A',(x,y-width/2-.055,zfloor+height/2),(.18,.11,height+.06),MAT_TRIM,collection,.01)
    box(name+'_Jamb_B',(x,y+width/2+.055,zfloor+height/2),(.18,.11,height+.06),MAT_TRIM,collection,.01)
    box(name+'_Lintel',(x,y,zfloor+height+.05),(.18,width+.22,.10),MAT_TRIM,collection,.01)
    box(name+'_Handle',(x-.055,y+width*.32,zfloor+1.0),(.045,.045,.12),MAT_METAL,collection,.012)

# Site datum and slabs: floor tops match the project blueprint exactly.
box('GF_Floor_Slab',(5.3,5.0,.44),(10.6,8.6,.20),MAT_CONCRETE,GROUND,.03)
box('Garage_Floor_Slab',(12.3,2.7,.10),(3.4,5.4,.20),MAT_CONCRETE,GARAGE,.03)
# Floor slabs wrap around the 3.4 x 4.6 m stairwell so the flights remain open.
box('F1_Floor_Slab_Main',(5.3,5.0,3.44),(10.6,10.0,.20),MAT_CONCRETE,FIRST,.03)
box('F1_Floor_Slab_HallWing',(12.3,2.7,3.44),(3.4,5.4,.20),MAT_CONCRETE,FIRST,.03)
box('F2_Floor_Slab_Main',(5.3,5.0,6.44),(10.6,10.0,.20),MAT_CONCRETE,ATTIC,.03)
box('F2_Floor_Slab_HallWing',(12.3,2.7,6.44),(3.4,5.4,.20),MAT_CONCRETE,ATTIC,.03)

# Ground floor walls with real door/window apertures.
z0,z1=.54,3.34
x_open_wall('GF_Front_Exterior_Wall',0,10.6,1.40,z0,z1,[(6.9,1.0,.54,2.69),(4.6,1.4,1.40,2.75),(9.2,1.4,1.40,2.75)],MAT_BRICK,EXTERIOR)
x_open_wall('GF_Back_Exterior_Wall',0,10.6,10.0,z0,z1,[(1.6,1.2,1.60,2.70)],MAT_BRICK,EXTERIOR)
wall_y('GF_Left_Exterior_Wall',0,1.40,10.0,z0,z1,MAT_BRICK,EXTERIOR)
y_open_wall('GF_Living_Garage_Wall',10.6,0,5.4,z0,z1,[(4.6,.92,.54,2.64)],MAT_PLASTER,GROUND)
y_open_wall('GF_Kitchen_Partition',3.2,1.4,10.0,z0,z1,[(4.2,1.2,.54,2.69)],MAT_PLASTER,GROUND)
# Garage three exterior edges and header above sectional shutter opening.
wall_y('Garage_Right_Exterior_Wall',14.0,0,5.4,0,2.8,MAT_BRICK,GARAGE)
wall_x('Garage_Back_Exterior_Wall',10.6,14.0,5.4,0,2.8,MAT_BRICK,GARAGE)
x_open_wall('Garage_Front_Shutter_Header',10.6,14.0,0,0,2.8,[(12.3,2.8,0,2.25)],MAT_BRICK,GARAGE)
# Sectional shutter panels, parked closed in the opening.
for i in range(5):
    box(f'Exterior_Garage_Shutter_Panel_{i+1}',(12.3,-.03,.225+i*.45),(2.76,.095,.42),MAT_METAL,GARAGE,.035)
    box(f'Garage_Shutter_Seam_{i+1}',(12.3,-.087,.225+i*.45),(2.70,.012,.018),MAT_TRIM,GARAGE,.004)
# Main entrance, kitchen opening, garage connection door and frames.
door_x('D_MAIN',6.9,1.40,.54,1.0,2.15,DOORS,0)
door_y('D_KITCHEN',3.2,4.2,.54,1.2,2.15,DOORS,0)
door_y('D_GARAGE_ENTRY',10.6,4.6,.54,.92,2.10,DOORS,0)

# Ground windows and trim.
frame_x('W_LR1',4.6,1.40,2.075,1.4,1.35,WINDOWS)
frame_x('W_LR2',9.2,1.40,2.075,1.4,1.35,WINDOWS)
frame_x('W_K1',1.6,10.0,2.15,1.2,1.10,WINDOWS)

# First floor exterior and room partitions.
z0,z1=3.54,6.34
x_open_wall('F1_Front_Exterior_Wall',0,14.0,0,z0,z1,[(11.8,1.5,4.40,5.80)],MAT_BRICK,EXTERIOR)
x_open_wall('F1_Back_Exterior_Wall',0,14.0,10,z0,z1,[(6.9,1.5,4.45,5.80)],MAT_BRICK,EXTERIOR)
y_open_wall('F1_Left_Exterior_Wall',0,0,10,z0,z1,[(5.0,.90,4.25,5.05)],MAT_BRICK,EXTERIOR)
wall_y('F1_Right_Exterior_Wall',14.0,0,10,z0,z1,MAT_BRICK,EXTERIOR)
y_open_wall('F1_Bathroom_Partition',3.2,0,10,z0,z1,[(2.7,.95,3.54,5.66)],MAT_PLASTER,FIRST)
x_open_wall('F1_Bedroom_Partition',3.2,10.6,5.4,z0,z1,[(6.9,.95,3.54,5.66)],MAT_PLASTER,FIRST)
wall_y('F1_Stair_Outer_Wall',10.6,5.4,10,z0,z1,MAT_PLASTER,FIRST)
door_y('D_BATHROOM',3.2,2.7,3.54,.95,2.12,DOORS,0)
door_x('D_BEDROOM',6.9,5.4,3.54,.95,2.12,DOORS,0)
frame_x('W_H2',11.8,0,5.10,1.5,1.40,WINDOWS)
frame_x('W_BR1',6.9,10,5.125,1.5,1.35,WINDOWS)
frame_y('W_BA1',0,5.0,4.65,.90,.80,WINDOWS)

# Attic level: reduced rear storage wing, front hall, stair shaft.
z0,z1=6.54,9.34
x_open_wall('F2_Front_Exterior_Wall',0,14.0,0,z0,z1,[],MAT_BRICK,EXTERIOR)
x_open_wall('F2_Back_Exterior_Wall',0,10.6,10,z0,z1,[],MAT_BRICK,EXTERIOR)
wall_y('F2_Left_Exterior_Wall',0,0,10,z0,z1,MAT_BRICK,EXTERIOR)
wall_y('F2_Right_Exterior_Wall',14.0,0,10,z0,z1,MAT_BRICK,EXTERIOR)
x_open_wall('F2_Attic_Hall_Partition',0,10.6,5.4,z0,z1,[(2.4,.95,6.54,8.66)],MAT_PLASTER,ATTIC)
wall_y('F2_Stair_Outer_Wall',10.6,5.4,10,z0,z1,MAT_PLASTER,ATTIC)
door_x('D_ATTIC',2.4,5.4,6.54,.95,2.12,DOORS,0)

# Foundation skirt and exterior trim bands.
box('Exterior_Foundation_Skirting',(5.3,1.40,.43),(10.6,.28,.22),MAT_CONCRETE,EXTERIOR,.02)
for z,n in [(3.30,'GF'),(6.30,'F1'),(9.30,'F2')]:
    box(f'{n}_Exterior_Cornice_Front',(5.3,1.40,z),(10.6,.32,.10),MAT_TRIM,EXTERIOR,.015)
    box(f'{n}_Exterior_Cornice_Back',(5.3,10,z),(10.6,.32,.10),MAT_TRIM,EXTERIOR,.015)

# Raised covered porch and exactly three 0.18 m risers.
box('Exterior_Porch_Deck',(5.3,.70,.54),(10.6,1.4,.16),MAT_FLOOR,EXTERIOR,.025)
for i in range(3):
    top=.18*(i+1)
    y=-.16-i*.32
    box(f'Exterior_Entrance_Step_{i+1}',(6.9,y,top/2),(2.2,.32,top),MAT_CONCRETE,EXTERIOR,.025)
box('Porch_Ceiling',(5.3,.68,3.18),(10.6,1.50,.16),MAT_TRIM,EXTERIOR,.02)
for x in (.55,10.05):
    box(f'Porch_Column_{x:.2f}',(x,.20,1.85),(.24,.24,2.62),MAT_TRIM,EXTERIOR,.035)

# Roof planes, ridge and gutters. Main gable has a 1.56 m rise from eave to ridge.
eave=9.34; ridge=10.90; half=5.30
length=math.hypot(half,ridge-eave)
ang=math.atan2(ridge-eave,half)
for side,cx,a in [('Left',half/2,-ang),('Right',half+half/2,ang)]:
    r=box(f'Exterior_Roof_{side}_Pitch',(cx,5.0,(eave+ridge)/2),(length,10.6,.18),MAT_ROOF,EXTERIOR,.025)
    r.rotation_euler[1]=a
box('Exterior_Roof_Ridge',(half,5.0,ridge),( .24,10.7,.22),MAT_ROOF,EXTERIOR,.035)
for x in (0,10.6):
    box(f'Exterior_Gutter_X{x:.1f}',(x,5.0,9.25),(.12,10.65,.10),MAT_METAL,EXTERIOR,.02)
    box(f'Exterior_Downpipe_X{x:.1f}',(x,-.05,4.85),(.08,.08,8.8),MAT_METAL,EXTERIOR,.018)
# Garage low pitched roof.
box('Garage_Roof',(12.3,2.7,2.90),(3.8,5.9,.18),MAT_ROOF,EXTERIOR,.025)

# Stair flights: 15 real treads per 3 m rise, switchback around a clear landing.
def flight(prefix, x, y_start, y_end, z_start, z_end, direction):
    rise=(z_end-z_start)/15.0
    tread=.25
    width=1.20
    for i in range(15):
        ztop=z_start+(i+1)*rise
        y=y_start+direction*(i+.5)*tread
        box(f'{prefix}_Tread_{i+1:02d}',(x,y,ztop-.09),(width,tread,.18),MAT_FLOOR,STAIRS,.015)
        box(f'{prefix}_Riser_{i+1:02d}',(x,y-direction*tread/2,ztop-rise/2),(width,.04,rise),MAT_TRIM,STAIRS,.008)
    ytop=y_start+direction*15*tread
    # Guardrails follow each flight and stay separate from the steps.
    for side in (-.69,.69):
        beam(f'{prefix}_Handrail_{side:+.2f}',(x+side,y_start,z_start+.92),(x+side,ytop,z_end+.92),.09,.09,MAT_WOOD,STAIRS)
        for j in range(0,15,3):
            z=z_start+(j+1)*rise
            yy=y_start+direction*(j+.5)*tread
            beam(f'{prefix}_Baluster_{side:+.2f}_{j+1:02d}',(x+side,yy,z+.08),(x+side,yy,z+.88),.045,.045,MAT_TRIM,STAIRS)
    return ytop

# Ground to first-floor landing and first to attic; separate parallel flights.
flight('Stair_Ground_to_F1',11.55,9.50,5.75,.54,3.54,-1)
box('Stair_F1_Mid_Landing',(12.45,5.72,3.54),(2.55,.90,.18),MAT_FLOOR,STAIRS,.025)
flight('Stair_F1_to_Attic',13.00,5.95,9.70,3.54,6.54,1)
box('Stair_Attic_Landing',(12.95,9.75,6.54),(2.05,.90,.18),MAT_FLOOR,STAIRS,.025)

# The undersides of the floor slabs form the ceilings; the stairwell remains open.

# Warm inspection lights in independent collection; game lighting remains dynamic.
def area(name, loc, power, color, size):
    data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.color=color; data.shape='DISK'; data.size=size
    ob=bpy.data.objects.new(name,data); LIGHTS.objects.link(ob); ob.location=loc
    return ob
area('Inspection_Key_Light',(7.0,4.8,9.0),1800,(1.0,.83,.68),8.0)
area('Inspection_Fill_Light',(2.0,1.0,5.6),800,(.70,.82,1.0),6.0)

# Scene, units, view and camera are kept as Blender defaults; no camera is created in Phase A.
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=1.0
bpy.context.scene.render.engine='CYCLES'
bpy.context.scene.cycles.samples=24
bpy.context.scene.render.resolution_x=1280
bpy.context.scene.render.resolution_y=720
bpy.context.scene.render.resolution_percentage=100

# Set the 3D cursor to the house-local origin and select no geometry.
bpy.context.scene.cursor.location=(0,0,0)
bpy.ops.object.select_all(action='DESELECT')
print('6TWELVE Phase A shell created. Objects:',len(bpy.context.scene.objects))
