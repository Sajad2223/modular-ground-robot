"""Fresh editable UGV geometry; inputs in mm, Fusion storage in cm.

Every cut explicitly specifies its target body. No prior designs are imported.
"""
import adsk.core as C
import adsk.fusion as F
import json
import math

NEW=F.FeatureOperations.NewBodyFeatureOperation
JOIN=F.FeatureOperations.JoinFeatureOperation
CUT=F.FeatureOperations.CutFeatureOperation

def point(x=0,y=0,z=0):
    return C.Point3D.create(x/10,y/10,z/10)

def value(expression):
    return C.ValueInput.createByString(str(expression))

def collection(items):
    result=C.ObjectCollection.create()
    for item in items: result.add(item)
    return result

def evaluate(design,expression):
    return design.unitsManager.evaluateExpression(str(expression),'mm')*10

def sketch_at(comp,z='0 mm'):
    if str(z) in ('0','0 mm'): plane=comp.xYConstructionPlane
    else:
        inp=comp.constructionPlanes.createInput()
        inp.setByOffset(comp.xYConstructionPlane,value(z))
        plane=comp.constructionPlanes.add(inp)
    return comp.sketches.add(plane)

def circle(sketch,radius,x='0 mm',y='0 mm'):
    design=sketch.parentComponent.parentDesign
    xx,yy,rr=[evaluate(design,a) for a in (x,y,radius)]
    curve=sketch.sketchCurves.sketchCircles.addByCenterRadius(point(xx,yy),rr/10)
    center=curve.centerSketchPoint
    if abs(xx)<1e-8 and abs(yy)<1e-8:
        sketch.geometricConstraints.addCoincident(center,sketch.originPoint)
    else: center.isFixed=True
    dim=sketch.sketchDimensions.addDiameterDimension(curve,point(xx+rr,yy+rr))
    dim.parameter.expression=f'2*({radius})'
    return curve

def rectangle(sketch,x,y,width,height):
    design=sketch.parentComponent.parentDesign
    xx,yy,ww,hh=[evaluate(design,a) for a in (x,y,width,height)]
    lines=sketch.sketchCurves.sketchLines.addTwoPointRectangle(point(xx,yy),point(xx+ww,yy+hh))
    dims=sketch.sketchDimensions
    corner=lines.item(0).startSketchPoint
    if abs(xx)<1e-8: sketch.geometricConstraints.addVerticalPoints(sketch.originPoint,corner)
    else:
        d=dims.addDistanceDimension(sketch.originPoint,corner,F.DimensionOrientations.HorizontalDimensionOrientation,point(xx/2,yy-10))
        d.parameter.expression=f'abs({x})'
    if abs(yy)<1e-8: sketch.geometricConstraints.addHorizontalPoints(sketch.originPoint,corner)
    else:
        d=dims.addDistanceDimension(sketch.originPoint,corner,F.DimensionOrientations.VerticalDimensionOrientation,point(xx-10,yy/2))
        d.parameter.expression=f'abs({y})'
    d=dims.addDistanceDimension(lines.item(0).startSketchPoint,lines.item(0).endSketchPoint,F.DimensionOrientations.HorizontalDimensionOrientation,point(xx+ww/2,yy-5))
    d.parameter.expression=width
    d=dims.addDistanceDimension(lines.item(1).startSketchPoint,lines.item(1).endSketchPoint,F.DimensionOrientations.VerticalDimensionOrientation,point(xx+ww+5,yy+hh/2))
    d.parameter.expression=height
    return lines

def extrude(comp,sketch,distance,operation=NEW,body=None,name='Extrusion'):
    profiles=collection([sketch.profiles.item(i) for i in range(sketch.profiles.count)])
    inp=comp.features.extrudeFeatures.createInput(profiles,operation)
    inp.setDistanceExtent(False,value(distance))
    if operation==CUT:
        if body is None: raise ValueError('Every cut requires its intended body')
        inp.participantBodies=[body]
    feature=comp.features.extrudeFeatures.add(inp)
    feature.name=name; sketch.isVisible=False
    return feature

def annulus(comp,outer,inner,z,thickness,operation=NEW,body=None,name='Ring'):
    sketch=sketch_at(comp,z)
    circle(sketch,outer)
    if evaluate(comp.parentDesign,inner)>0: circle(sketch,inner)
    profile=max([sketch.profiles.item(i) for i in range(sketch.profiles.count)],key=lambda p:p.profileLoops.count)
    inp=comp.features.extrudeFeatures.createInput(profile,operation)
    inp.setDistanceExtent(False,value(thickness))
    if operation==CUT: inp.participantBodies=[body]
    feat=comp.features.extrudeFeatures.add(inp); feat.name=name; sketch.isVisible=False
    return feat

def pattern(comp,feature,count,name):
    inp=comp.features.circularPatternFeatures.createInput(collection([feature]),comp.zConstructionAxis)
    inp.quantity=value(count); inp.totalAngle=value('360 deg'); inp.isSymmetric=False
    p=comp.features.circularPatternFeatures.add(inp); p.name=name
    return p

def label(comp,body,text,x,y,z,height=4):
    sketch=sketch_at(comp,z)
    inp=sketch.sketchTexts.createInput2(text,height/10)
    inp.setAsMultiLine(point(x,y),point(x+18,y+6),C.HorizontalAlignments.LeftHorizontalAlignment,C.VerticalAlignments.BottomVerticalAlignment,0)
    txt=sketch.sketchTexts.add(inp)
    ei=comp.features.extrudeFeatures.createInput(txt,CUT)
    ei.setDistanceExtent(False,value('-0.4 mm'))
    ei.participantBodies=[body]
    feat=comp.features.extrudeFeatures.add(ei); feat.name='Modeled part ID '+text
    sketch.isVisible=False

def round_circular_shoulders(comp,body,radius,fillet_radius,name):
    target=evaluate(comp.parentDesign,radius)/10
    edges=[]
    for edge in body.edges:
        curve=C.Circle3D.cast(edge.geometry)
        if curve and abs(curve.radius-target)<1e-6: edges.append(edge)
    if edges:
        inp=comp.features.filletFeatures.createInput()
        inp.addConstantRadiusEdgeSet(collection(edges),value(fillet_radius),True)
        feature=comp.features.filletFeatures.add(inp); feature.name=name

def box(comp,x,y,z,width,length,height,name,operation=NEW,body=None):
    sk=sketch_at(comp,z); rectangle(sk,x,y,width,length)
    return extrude(comp,sk,height,operation,body,name)

def plate(root,pid,name,width,length,thickness,holes=(),label_pos=None):
    comp=add_component(root,f'{pid} {name}').component
    feat=box(comp,'0 mm','0 mm','0 mm',width,length,thickness,name)
    body=feat.bodies.item(0); body.name=f'{pid} {name}'
    # Vertical outside edges only; do not round holes or mating planes.
    edges=[]
    for e in body.edges:
        a,b=e.startVertex.geometry,e.endVertex.geometry
        if abs(a.x-b.x)<1e-7 and abs(a.y-b.y)<1e-7 and abs(a.z-b.z)>1e-5: edges.append(e)
    fi=comp.features.filletFeatures.createInput(); fi.addConstantRadiusEdgeSet(collection(edges),value('3 mm'),False)
    comp.features.filletFeatures.add(fi).name='Rounded exposed plan corners'
    if holes:
        sk=sketch_at(comp)
        for x,y,r in holes: circle(sk,f'{r} mm',f'{x} mm',f'{y} mm')
        extrude(comp,sk,thickness,CUT,body,'Clearance fastener holes')
    if label_pos is None: label_pos=(8,8)
    label(comp,body,pid,*label_pos,thickness)
    return comp

def add_component(root,name):
    occurrence=root.occurrences.addNewComponent(C.Matrix3D.create())
    occurrence.component.name=name
    return occurrence

def bore_pattern(comp,body,radius,bolt_radius,count,z,depth,name):
    sk=sketch_at(comp,z); circle(sk,radius,bolt_radius)
    feat=extrude(comp,sk,depth,CUT,body,name)
    return pattern(comp,feat,count,name+' pattern')

def make_drive_core(root):
    comp=add_component(root,'101 Drive core ABS').component
    f=annulus(comp,'core_radius+6 mm','core_radius-8 mm','0 mm','flange_t',name='Open inboard retaining flange')
    body=f.bodies.item(0); body.name='101 Drive core'
    annulus(comp,'core_radius','core_radius-8 mm','flange_t','wheel_width-2*flange_t',JOIN,name='Rigid tire barrel')
    annulus(comp,'core_radius','6.3 mm','drive_web_z','web_t',JOIN,name='Torque carrying web')
    ks=sketch_at(comp,'flange_t')
    rectangle(ks,'core_radius-1 mm','-key_width/2','key_height+1 mm','key_width')
    k=extrude(comp,ks,'wheel_width-2*flange_t',JOIN,name='Positive external tire key')
    pattern(comp,k,'key_count','Twelve axial torque keys')
    bs=sketch_at(comp,'0 mm'); circle(bs,'6 mm','50 mm')
    boss=extrude(comp,bs,'wheel_width-flange_t',JOIN,name='Flange compression column')
    pattern(comp,boss,'6','Six flange compression columns')
    bore_pattern(comp,body,'1.7 mm','50 mm','6','0 mm','wheel_width','M3 retaining through hole')
    # Hub locating pilot is distinct from its 26 mm body, which sits in the cavity.
    annulus(comp,'7.15 mm','0 mm','drive_web_z','2.2 mm',CUT,body,'14.3 mm hub locating pilot recess')
    sk=sketch_at(comp,'drive_web_z')
    for x in (-8,8):
        for y in (-8,8): circle(sk,'2.2 mm',f'{x} mm',f'{y} mm')
    extrude(comp,sk,'web_t',CUT,body,'Four M4 hub bolts on 16 mm square')
    # Six lightening openings leave radial webs and a continuous outer barrel.
    bore_pattern(comp,body,'9 mm','34 mm','6','drive_web_z','web_t','Web ventilation opening')
    label(comp,body,'101',-9,-52,'drive_web_z+web_t')
    return comp

def make_drive_tire(root):
    comp=add_component(root,'102 Drive tire TPU95A HF').component
    f=annulus(comp,'wheel_radius','core_radius+tire_clearance','flange_t+tire_clearance','wheel_width-2*flange_t-2*tire_clearance',name='Replaceable tire band')
    body=f.bodies.item(0); body.name='102 Drive tire'
    round_circular_shoulders(comp,body,'wheel_radius','2 mm','Rounded rolling shoulders')
    sk=sketch_at(comp,'flange_t+tire_clearance')
    rectangle(sk,'core_radius-1 mm','-key_width/2-tire_clearance','key_height+1 mm+tire_clearance','key_width+2*tire_clearance')
    k=extrude(comp,sk,'wheel_width-2*flange_t',CUT,body,'Matching internal key groove')
    pattern(comp,k,'key_count','Twelve tire key grooves')
    # Shallow transverse shoulder sipes retain a continuous smooth centre land.
    for z in ['flange_t+tire_clearance','wheel_width-flange_t-tire_clearance-13 mm']:
        sk=sketch_at(comp,z)
        rectangle(sk,'wheel_radius-tread_depth','-1 mm','tread_depth+2 mm','2 mm')
        cut=extrude(comp,sk,'13 mm',CUT,body,'Shallow shoulder traction sipe')
        pattern(comp,cut,'24','Twenty-four shoulder sipes')
    label(comp,body,'102',-8,66,'wheel_width-flange_t-tire_clearance')
    return comp

def make_drive_flange(root):
    comp=add_component(root,'103 Removable drive flange ABS').component
    f=annulus(comp,'core_radius+6 mm','43 mm','wheel_width-flange_t','flange_t',name='Removable tire retainer')
    body=f.bodies.item(0); body.name='103 Removable flange'
    bore_pattern(comp,body,'1.7 mm','50 mm','6','wheel_width-flange_t','flange_t','M3 retaining bolt')
    label(comp,body,'103',-9,-57,'wheel_width')
    return comp

def make_caster_parts(root):
    core=add_component(root,'111 Caster core ABS').component
    f=annulus(core,'caster_core_r+3 mm','10 mm','0 mm','1 mm',name='Rear bearing retaining lip')
    body=f.bodies.item(0); body.name='111 Caster core'
    annulus(core,'caster_core_r+3 mm','bearing_seat_r','1 mm','1 mm',JOIN,name='Fixed caster tire flange')
    annulus(core,'caster_core_r','bearing_seat_r','2 mm','caster_width-6 mm',JOIN,name='Caster bearing barrel')
    sk=sketch_at(core,'2 mm'); rectangle(sk,'caster_core_r-1 mm','-2.5 mm','3 mm','5 mm')
    k=extrude(core,sk,'caster_width-6 mm',JOIN,name='External caster tire key')
    pattern(core,k,'8','Eight caster tire keys')
    bore_pattern(core,body,'1.7 mm','19 mm','4','0 mm','caster_width','Caster flange M3 through hole')
    # Deep, accessible square-nut pockets allow M3x25 countersunk screws to finish
    # inside the fork envelope. Pocket seat z=6 mm; DIN562 nut thickness 2 mm.
    for x,y in [(19,0),(0,19),(-19,0),(0,-19)]:
        sk=sketch_at(core); rectangle(sk,f'{x-2.9} mm',f'{y-2.9} mm','5.8 mm','5.8 mm')
        extrude(core,sk,'6 mm',CUT,body,'Recessed M3 square nut pocket')
    label(core,body,'111',-8,-27,'caster_width-4 mm')
    tire=add_component(root,'112 Caster tire TPU95A HF').component
    f=annulus(tire,'caster_radius','caster_core_r+tire_clearance','2 mm+tire_clearance','caster_width-6 mm-2*tire_clearance',name='Replaceable caster tire')
    body=f.bodies.item(0); body.name='112 Caster tire'
    round_circular_shoulders(tire,body,'caster_radius','1.5 mm','Rounded caster shoulders')
    sk=sketch_at(tire,'2 mm+tire_clearance')
    rectangle(sk,'caster_core_r-1 mm','-2.5 mm-tire_clearance','3 mm+tire_clearance','5 mm+2*tire_clearance')
    f=extrude(tire,sk,'caster_width',CUT,body,'Caster matching key groove'); pattern(tire,f,'8','Caster groove pattern')
    sk=sketch_at(tire,'2 mm+tire_clearance')
    rectangle(sk,'caster_radius-0.7 mm','-0.6 mm','2 mm','1.2 mm')
    f=extrude(tire,sk,'5 mm',CUT,body,'Shallow caster shoulder sipe'); pattern(tire,f,'20','Caster shoulder tread')
    # Smaller lettering fits the narrow sidewall, outside the keys.
    label(tire,body,'112',-3,32.7,'caster_width-4 mm-tire_clearance',2.5)
    flange=add_component(root,'113 Caster removable flange ABS').component
    f=annulus(flange,'caster_core_r+3 mm','bearing_seat_r','caster_width-4 mm','3 mm',name='Removable caster tire flange')
    body=f.bodies.item(0); body.name='113 Caster flange'
    annulus(flange,'caster_core_r+3 mm','10 mm','caster_width-1 mm','1 mm',JOIN,name='Front bearing retaining lip')
    bore_pattern(flange,body,'1.7 mm','19 mm','4','caster_width-4 mm','4 mm','Caster retaining fasteners')
    # Countersink with a lofted 90 degree cone, restricted to this flange body.
    for x,y in [(19,0),(0,19),(-19,0),(0,-19)]:
        low=sketch_at(flange,'caster_width-1.6 mm'); circle(low,'1.7 mm',f'{x} mm',f'{y} mm')
        high=sketch_at(flange,'caster_width'); circle(high,'3.3 mm',f'{x} mm',f'{y} mm')
        li=flange.features.loftFeatures.createInput(CUT)
        li.loftSections.add(low.profiles.item(0)); li.loftSections.add(high.profiles.item(0)); li.participantBodies=[body]
        flange.features.loftFeatures.add(li).name='Recessed M3 countersunk head'
        low.isVisible=False; high.isVisible=False
    label(flange,body,'113',-8,-27,'caster_width')
    return [core,tire,flange]

def locate(root,occ,x,y,z,axis='Z',flip=False,angle='0 deg'):
    """Locate an occurrence using editable joint-origin offset expressions."""
    try: occ.isGrounded=False
    except RuntimeError: pass
    if hasattr(occ,'isGroundToParent'):
        try: occ.isGroundToParent=False
        except RuntimeError: pass
    frame=root.sketches.itemByName('Assembly datum')
    if not frame:
        frame=root.sketches.add(root.xYConstructionPlane); frame.name='Assembly datum'; frame.isVisible=False
    geom=F.JointGeometry.createByPoint(frame.originPoint)
    oi=root.jointOrigins.createInput(geom)
    oi.xAxisEntity=root.xConstructionAxis
    oi.zAxisEntity=root.yConstructionAxis if axis=='Y' else root.zConstructionAxis
    oi.offsetX=value(x); oi.offsetY=value(y); oi.offsetZ=value(z)
    target=root.jointOrigins.add(oi); target.name=occ.component.name+' location'; target.isLightBulbOn=False
    sk=occ.component.sketches.add(occ.component.xYConstructionPlane); sk.name='Assembly origin'; sk.isVisible=False
    child_point=sk.originPoint.createForAssemblyContext(occ)
    inp=root.joints.createInput(F.JointGeometry.createByPoint(child_point),target)
    inp.setAsRigidJointMotion(); inp.isFlipped=flip; inp.angle=value(angle)
    joint=root.joints.add(inp); joint.name=occ.component.name+' fixed placement'; joint.isLightBulbOn=False
    return joint

def first_occ(parent,comp):
    return next(o for o in parent.occurrences if o.component==comp)

def place_part(parent,comp,x,y,z,axis='Z',flip=False,angle='0 deg',reuse=False):
    occ=parent.occurrences.addExistingComponent(comp,C.Matrix3D.create()) if reuse else first_occ(parent,comp)
    locate(parent,occ,x,y,z,axis,flip,angle)
    return occ

def cut_rect(comp,body,x,y,z,w,h,depth,name):
    return box(comp,x,y,z,w,h,depth,name,CUT,body)

def make_battery_tray(parent):
    comp=plate(parent,'124','Battery cradle half ABS','118 mm','100 mm','1.5 mm',[(8,8,2.2),(110,8,2.2),(8,92,2.2),(110,92,2.2)],(40,42))
    body=comp.bRepBodies.item(0)
    for y in ('0 mm','95 mm'):
        box(comp,'0 mm',y,'1.5 mm','118 mm','5 mm','10 mm','Battery lateral retaining wall',JOIN)
    for y in ('5 mm','91.5 mm'):
        cut_rect(comp,body,'38 mm',y,'0 mm','24 mm','3.5 mm','1.5 mm','Webbing slot through base')
    return comp

def make_battery_stop(parent):
    comp=plate(parent,'125','Removable battery end stop ABS','12 mm','100 mm','3 mm',[(4,10,2.2),(4,90,2.2)],(0.5,40))
    box(comp,'9 mm','0 mm','3 mm','3 mm','100 mm','17 mm','Vertical battery stop',JOIN)
    return comp

def make_control_cover(parent):
    comp=plate(parent,'137','Vented power bay cover ABS','150 mm','116 mm','3 mm',[(6,6,2.2),(144,6,2.2),(6,110,2.2),(144,110,2.2)],(12,8))
    body=comp.bRepBodies.item(0)
    for y in range(22,100,10):
        cut_rect(comp,body,'16 mm',f'{y} mm','0 mm','118 mm','4 mm','3 mm','Vent slot')
    return comp

def create_chassis(design):
    root=design.rootComponent
    group=add_component(root,'Chassis - metal load path and printed modules').component
    printed=[]
    # All metal plates and rails are separately purchased/fabricated.
    floor=plate(group,'701','FABRICATE aluminum lower plate','frame_length','frame_width','3 mm',[],(12,12))
    body=floor.bRepBodies.item(0)
    for yy in (33, -83):
        cut_rect(floor,body,'38 mm',f'{yy+180} mm','0 mm','84 mm','50 mm','3 mm','Motor and mounting bracket service relief')
    floor_holes=[]
    # Four post joints and channel hanger bolts have separate load paths.
    for x in (20,400):
        for y in (20,340): floor_holes.append((x,y,2.75))
    for x in (48,112):
        for y in (24,336): floor_holes.append((x,y,2.75))
    for cx,cy in [(350,180),(350,70),(350,290)]:
        for dx in (-24,24):
            for dy in (-24,24): floor_holes.append((cx+dx,cy+dy,3.3))
    sk=sketch_at(floor)
    for x,y,r in floor_holes: circle(sk,f'{r} mm',f'{x} mm',f'{y} mm')
    extrude(floor,sk,'3 mm',CUT,body,'Post, hanger and three optional caster patterns')
    # Slots accommodate two battery straps without trapping them between the tray and plate.
    for x in (170,288):
        for y in (135,221.5): cut_rect(floor,body,f'{x} mm',f'{y} mm','0 mm','24 mm','3.5 mm','3 mm','Battery strap passage')
    place_part(group,floor,'-frame_length/2','-frame_width/2','lower_plate_z')
    top=plate(group,'702','FABRICATE aluminum payload support','frame_length','frame_width','3 mm',[],(12,12))
    body=top.bRepBodies.item(0); sk=sketch_at(top)
    for x in (20,400):
        for y in (20,340): circle(sk,'2.75 mm',f'{x} mm',f'{y} mm')
    # Printed covers use accessible through screws and metal nuts below the sheet.
    for ox in (1,211):
        for oy in (1,181):
            for dx in (10,198):
                for dy in (10,168): circle(sk,'2.2 mm',f'{ox+dx} mm',f'{oy+dy} mm')
    extrude(top,sk,'3 mm',CUT,body,'Payload cover and frame bolts')
    place_part(group,top,'-frame_length/2','-frame_width/2','top_plate_z')
    deck=plate(group,'121','Modular payload deck ABS','208 mm','178 mm','4 mm',[(10,10,2.2),(198,10,2.2),(10,168,2.2),(198,168,2.2)],(20,20)); printed.append(deck)
    for i,(x,y) in enumerate([(-209,-179),(1,-179),(-209,1),(1,1)]):
        place_part(group,deck,f'{x} mm',f'{y} mm','top_plate_z+3 mm',reuse=i>0)
    # Simplified vendor 2020 rail envelopes. Slot detail is omitted, cut lengths exact.
    rail_specs=[('B820','2020 rail 400 mm',400),('B821','2020 rail 300 mm',300),('B822','2020 rail 360 mm',360),('B823','2020 post 106 mm',106)]
    rails={}
    for pid,name,length in rail_specs:
        c=add_component(group,pid+' '+name).component
        if pid=='B823': box(c,'0 mm','0 mm','0 mm','20 mm','20 mm',f'{length} mm',name)
        else: box(c,'0 mm','0 mm','0 mm',f'{length} mm','20 mm','20 mm',name)
        rails[pid]=c
    used={k:0 for k in rails}
    def rail(pid,x,y,z,angle='0 deg'):
        place_part(group,rails[pid],f'{x} mm',f'{y} mm',f'{z} mm',angle=angle,reuse=used[pid]>0); used[pid]+=1
    for z in (98,227):
        rail('B820',-200,-170,z); rail('B820',-200,150,z)
        rail('B821',-180,-150,z,'90 deg'); rail('B821',200,-150,z,'90 deg')
    rail('B821',10,-150,98,'90 deg')
    rail('B822',-180,-10,227)
    for x in (-200,180):
        for y in (-170,150): rail('B823',x,y,121)
    tray=make_battery_tray(group); printed.append(tray)
    place_part(group,tray,'-78 mm','-50 mm','lower_plate_z+3 mm')
    place_part(group,tray,'40 mm','-50 mm','lower_plate_z+3 mm',reuse=True)
    stop=make_battery_stop(group); printed.append(stop)
    place_part(group,stop,'160 mm','-50 mm','lower_plate_z+3 mm')
    place_part(group,stop,'-80 mm','50 mm','lower_plate_z+3 mm',angle='180 deg',reuse=True)
    # Front and rear bumpers remain above the entire caster fork sweep.
    bumper=plate(group,'141','Bumper half TPU95A HF','178 mm','20 mm','4 mm',[(20,15,2.75),(158,15,2.75)],(65,12)); printed.append(bumper)
    box(bumper,'0 mm','0 mm','4 mm','178 mm','10 mm','20 mm','Rounded soft impact strip',JOIN)
    for i,(x,y,a) in enumerate([(220,-179,'90 deg'),(220,1,'90 deg'),(-220,-1,'-90 deg'),(-220,179,'-90 deg')]):
        place_part(group,bumper,f'{x} mm',f'{y} mm','121 mm',angle=a,reuse=i>0)
    return printed

def create_electronics(design):
    root=design.rootComponent
    group=add_component(root,'Electronics - removable trays, cooling and sensors').component
    printed=[]
    pi=plate(group,'131','Raspberry Pi 5 carrier ABS','100 mm','72 mm','3 mm',[(5,5,2.2),(95,5,2.2),(5,67,2.2),(95,67,2.2),(10.5,10.5,1.4),(68.5,10.5,1.4),(10.5,59.5,1.4),(68.5,59.5,1.4)],(77,28)); printed.append(pi)
    place_part(group,pi,'-180 mm','60 mm','124 mm')
    stand=add_component(group,'B842 Purchased M2.5 nylon spacer 6 mm').component
    annulus(stand,'4 mm','1.4 mm','0 mm','6 mm',name='Purchased through-bolted Pi spacer')
    for i,(x,y) in enumerate([(-169.5,70.5),(-111.5,70.5),(-169.5,119.5),(-111.5,119.5)]): place_part(group,stand,f'{x} mm',f'{y} mm','127 mm',reuse=i>0)
    esp=plate(group,'133','Adjustable ESP32 carrier ABS','82 mm','48 mm','3 mm',[(5,5,2.2),(77,5,2.2),(5,43,2.2),(77,43,2.2)],(30,4)); printed.append(esp)
    for x in ('8 mm','68 mm'):
        cut_rect(esp,esp.bRepBodies.item(0),x,'14 mm','0 mm','6 mm','20 mm','3 mm','M3 sliding edge clamp slot')
    place_part(group,esp,'-75 mm','73 mm','124 mm')
    clamp=plate(group,'134','ESP32 edge clamp ABS','18 mm','10 mm','5 mm',[(5,5,1.7)],(8,3)); printed.append(clamp)
    for i,x in enumerate([-67,-7]): place_part(group,clamp,f'{x} mm','92 mm','127 mm',reuse=i>0)
    sensor=plate(group,'135','IMU and sensor adapter ABS','60 mm','40 mm','3 mm',[(5,5,1.7),(55,5,1.7),(5,35,1.7),(55,35,1.7)],(15,24)); printed.append(sensor)
    place_part(group,sensor,'-85 mm','5 mm','124 mm')
    power=plate(group,'136','Service power tray ABS','150 mm','116 mm','4 mm',[(6,6,2.2),(144,6,2.2),(6,110,2.2),(144,110,2.2)],(15,8)); printed.append(power)
    # Universal through-grid lets the DIN carrier and terminals be remounted after measurement.
    for x in range(20,141,20):
        for y in range(24,105,20):
            sk=sketch_at(power); circle(sk,'1.7 mm',f'{x} mm',f'{y} mm'); extrude(power,sk,'4 mm',CUT,power.bRepBodies.item(0),'Universal M3 equipment grid')
    place_part(group,power,'-5 mm','-176 mm','124 mm')
    cover=make_control_cover(group); printed.append(cover)
    place_part(group,cover,'-5 mm','-176 mm','238 mm')
    # Printed camera plate with slots. Exact camera hole pattern is a measurement gate.
    camera=plate(group,'138','Camera interface plate ABS','112 mm','52 mm','5 mm',[(8,8,2.2),(104,8,2.2)],(8,36)); printed.append(camera)
    for x in ('25 mm','72 mm'):
        cut_rect(camera,camera.bRepBodies.item(0),x,'15 mm','0 mm','20 mm','4.5 mm','5 mm','Camera mounting adjustment slot')
    place_part(group,camera,'204 mm','-56 mm','254 mm',angle='90 deg')
    # Vendor bounding envelopes are explicitly marked, rather than invented PCB hole patterns.
    envelopes=[('B830','Pi5 PCB',85,56,1.6,-173,67,133),('B831','Pi5 active cooler keepout',60,45,25,-165,72,134.6),('B832','ESP32 board provisional envelope',70,30,12,-69,82,130),('B833','Bioenno BLF-2410A current enclosure',214,84,89,-70,-42,123),('B834','Dold relay upright envelope',121,22.5,90,0,-170,128),('B835','SD15B24 regulated control supply',78,51,28,0,-118,128),('B836','Depth camera provisional envelope',40,100,35,180,-50,266),('B837','IMU breakout envelope',25.6,22.7,4.6,-76,10,130)]
    for pid,name,w,l,h,x,y,z in envelopes:
        comp=add_component(group,pid+' '+name).component; box(comp,'0 mm','0 mm','0 mm',f'{w} mm',f'{l} mm',f'{h} mm',name)
        place_part(group,comp,f'{x} mm',f'{y} mm',f'{z} mm')
    return printed

def load_helper(work,name):
    import importlib.util
    spec=importlib.util.spec_from_file_location(name,work/'cad'/(name+'.py'))
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def printed_components(design):
    return [c for c in design.allComponents if c.name[:3].isdigit() and 100<=int(c.name[:3])<200]

def export_candidate(app,design,work):
    out=work/'cad'/'wheel_development.f3d'
    design.exportManager.execute(design.exportManager.createFusionArchiveExportOptions(str(out)))
    mesh_dir=work/'cad'/'development_meshes'; mesh_dir.mkdir(exist_ok=True)
    parts=printed_components(design)
    for comp in parts:
        stl=design.exportManager.createSTLExportOptions(comp,str(mesh_dir/(comp.name[:3]+'.stl')))
        stl.meshRefinement=F.MeshRefinementSettings.MeshRefinementHigh
        design.exportManager.execute(stl)
    return inspect_design(design,work)

def inspect_design(design,work):
    result={'parameters':{p.name:p.expression for p in design.userParameters},'timeline_count':design.timeline.count,'issues':[],'occurrences':[]}
    for c in design.allComponents:
        for f in c.features:
            if f.healthState!=F.FeatureHealthStates.HealthyFeatureHealthState:
                result['issues'].append({'component':c.name,'feature':f.name,'message':f.errorOrWarningMessage,'state':f.healthState})
        for kind,entities in [('sketch',c.sketches),('plane',c.constructionPlanes),('axis',c.constructionAxes),('point',c.constructionPoints)]:
            for entity in entities:
                if entity.healthState!=F.FeatureHealthStates.HealthyFeatureHealthState:
                    result['issues'].append({'component':c.name,kind:entity.name,'message':entity.errorOrWarningMessage,'state':entity.healthState})
        for joint in c.joints:
            try:
                if joint.healthState!=F.FeatureHealthStates.HealthyFeatureHealthState:
                    result['issues'].append({'component':c.name,'joint':joint.name,'message':joint.errorOrWarningMessage,'state':joint.healthState})
            except RuntimeError as error:
                result['issues'].append({'component':c.name,'joint':joint.name,'message':str(error)})
    for o in design.rootComponent.allOccurrences:
        bb=o.preciseBoundingBox
        result['occurrences'].append({'name':o.fullPathName,'component':o.component.name,'component_id':o.component.id,'bodies':o.component.bRepBodies.count,'bounds':[[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]],'transform':o.transform2.asArray()})
    (work/'verification'/'assembly_inspection.json').write_text(json.dumps(result,indent=2))
    return {'timeline_count':result['timeline_count'],'issues':result['issues'],'occurrences':len(result['occurrences'])}

def main(app,work):
    job=(work.parent/'tmp'/'fusion_job.txt').read_text()
    actions=job.split('-')
    if job.startswith('final'):
        import types
        design=F.Design.cast(app.activeProduct);b=types.SimpleNamespace(**globals());helper=load_helper(work,'finalize')
        variant='B' if 'B' in actions else 'A'
        if 'correctpattern' in actions:
            pattern=design.rootComponent.features.rectangularPatternFeatures.itemByName('Second front caster at twice caster B offset')
            pattern.quantityTwo.expression='1'
            design.computeAll()
        if variant=='B':helper.make_variant_b(design,work,b)
        if 'createonly' in actions:return inspect_design(design,work)
        return helper.export_variant(app,design,work,b,variant)
    if job.startswith('verify'):
        import types
        design=F.Design.cast(app.activeProduct);helper=load_helper(work,'verify_export')
        if 'handoff' in actions:
            return {'interference':helper.native_interference(design,work,types.SimpleNamespace(**globals())),
                    'cloud':helper.verify_cloud_saves(app,work)}
        if 'cloud' in actions:return helper.verify_cloud_saves(app,work)
        if 'joints' in actions:return helper.diagnose_joints(design,work)
        if 'visual' in actions: return helper.visual_setup(app,design,work)
        if 'appearance' in actions: return helper.appearance_inventory(app,design)
        return helper.native_interference(design,work,types.SimpleNamespace(**globals()))
    if job.startswith('debug'):
        design=F.Design.cast(app.activeProduct);design.computeAll();app.activeViewport.refresh()
        result=[]
        for c in design.allComponents:
            if c.name.startswith(('704','703','B807','161')):
                row={'name':c.name,'id':c.id,'bodies':[],'features':[],'occurrences':[]}
                for body in c.bRepBodies:
                    bb=body.preciseBoundingBox
                    row['bodies'].append({'name':body.name,'volume':body.volume,'bounds':[[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]]})
                for f in c.features: row['features'].append({'name':f.name,'health':f.healthState,'message':f.errorOrWarningMessage})
                for o in design.rootComponent.allOccurrences:
                    if o.component==c:
                        bb=o.preciseBoundingBox
                        row['occurrences'].append({'path':o.fullPathName,'transform':o.transform2.asArray(),'bounds':[[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]]})
                result.append(row)
        (work/'verification'/'native_debug.json').write_text(json.dumps(result,indent=2));return result
    if job.startswith('inspect'):
        app.activeViewport.fit()
        return inspect_design(F.Design.cast(app.activeProduct),work)
    if job.startswith('resume'):
        import types
        design=F.Design.cast(app.activeProduct)
        if 'orphans' in actions: load_helper(work,'assembly_finish').remove_superseded_spacer_joint(design,work,types.SimpleNamespace(**globals()))
        if 'drivefasteners' in actions: load_helper(work,'drive_hardware').create_drive_fastener_envelopes(design,work,types.SimpleNamespace(**globals()))
        if 'bearingpockets' in actions: load_helper(work,'drive_hardware').repair_bearing_pockets_and_fasteners(design,work,types.SimpleNamespace(**globals()))
        if 'finishpower' in actions: load_helper(work,'electrical_hardware').repair_final_mounts(design,work,types.SimpleNamespace(**globals()))
        if 'thermalfix' in actions: load_helper(work,'electrical_hardware').repair_resistor_distance(design,work,types.SimpleNamespace(**globals()))
        if 'repairhardware' in actions: load_helper(work,'drive_hardware').repair_existing_drive_features(design,work,types.SimpleNamespace(**globals()))
        if 'motorfoot' in actions: load_helper(work,'drive_hardware').repair_motor_foot_mounting(design,work,types.SimpleNamespace(**globals()))
        if 'baranchors' in actions: load_helper(work,'drive_hardware').repair_bar_anchors(design,work,types.SimpleNamespace(**globals()))
        if 'deckaccess' in actions: load_helper(work,'drive_hardware').finish_deck_access(design,work,types.SimpleNamespace(**globals()))
        if 'upperframe' in actions: load_helper(work,'drive_hardware').restore_upper_frame(design,work,types.SimpleNamespace(**globals()))
        if 'batteryraise' in actions: load_helper(work,'assembly_finish').raise_battery_bay(design,work,types.SimpleNamespace(**globals()))
        if 'powercover' in actions: load_helper(work,'electrical_hardware').lower_power_cover(design,work,types.SimpleNamespace(**globals()))
        if 'barclearance' in actions: load_helper(work,'drive_hardware').repair_rear_bar_anchor_clearance(design,work,types.SimpleNamespace(**globals()))
        if 'gnssraise' in actions: load_helper(work,'electrical_hardware').raise_gnss_carrier(design,work,types.SimpleNamespace(**globals()))
        if 'electricalclearance' in actions: load_helper(work,'electrical_hardware').repair_electrical_clashes(design,work,types.SimpleNamespace(**globals()))
        if 'payloadcontrols' in actions: load_helper(work,'assembly_finish').clear_payload_and_controls(design,work,types.SimpleNamespace(**globals()))
        if 'casterspacing' in actions: load_helper(work,'assembly_finish').prepare_b_caster_spacing(design,work,types.SimpleNamespace(**globals()))
        if 'frameconnections' in actions: load_helper(work,'drive_hardware').finish_frame_connections(design,work,types.SimpleNamespace(**globals()))
        if 'consolebolts' in actions: load_helper(work,'assembly_finish').finish_console_bolts(design,work,types.SimpleNamespace(**globals()))
        if 'consoleclearance' in actions: load_helper(work,'assembly_finish').clear_console_rear_washers(design,work,types.SimpleNamespace(**globals()))
        if 'deckesp' in actions: load_helper(work,'assembly_finish').finish_deck_and_esp_retention(design,work,types.SimpleNamespace(**globals()))
        if 'sensorretention' in actions: load_helper(work,'sensor_retention').finish_sensor_retention(design,work,types.SimpleNamespace(**globals()))
        if 'collarfix' in actions: load_helper(work,'sensor_retention').repair_collar_fastener_clearance(design,work,types.SimpleNamespace(**globals()))
        if 'electricalretention' in actions: load_helper(work,'electrical_hardware').complete_electrical_mounting(design,work,types.SimpleNamespace(**globals()))
        if 'powerlid' in actions: load_helper(work,'electrical_hardware').complete_power_lid_retention(design,work,types.SimpleNamespace(**globals()))
        if 'mass' in actions: load_helper(work,'sensor_retention').refresh_fabricated_mass(design,work)
        if 'piraise' in actions: load_helper(work,'assembly_finish').raise_pi_carrier(design,work,types.SimpleNamespace(**globals()))
        if 'stiffener' in actions: load_helper(work,'drive_hardware').create_stiffeners(design,work,types.SimpleNamespace(**globals()))
        if 'resetdrive' in actions:
            for o in list(design.rootComponent.occurrences):
                if o.component.name=='Drive system - bearing supported metal load path': o.deleteMe()
        if 'drive' in actions or 'resetdrive' in actions: load_helper(work,'drive_hardware').create_drive_hardware(design,work,types.SimpleNamespace(**globals()))
        if 'wheels' in actions: load_helper(work,'assembly_finish').finish_wheels(design,work,types.SimpleNamespace(**globals()))
        if 'meshlabels' in actions: load_helper(work,'assembly_finish').repair_labels(design,work,types.SimpleNamespace(**globals()),force_ids=('161','704','710'))
        if 'payload' in actions: load_helper(work,'assembly_finish').add_payload_strap_slots(design,work,types.SimpleNamespace(**globals()))
        if 'labels' in actions: load_helper(work,'assembly_finish').repair_labels(design,work,types.SimpleNamespace(**globals()))
        if 'countersink' in actions: load_helper(work,'caster_hardware').repair_existing_caster_flange(design,types.SimpleNamespace(**globals()))
        if 'frame' in actions: load_helper(work,'assembly_finish').repair_lower_frame(design,work,types.SimpleNamespace(**globals()))
        if 'service' in actions: load_helper(work,'assembly_finish').finish_service_mounts(design,work,types.SimpleNamespace(**globals()))
        if 'caster' in actions: load_helper(work,'caster_hardware').create_casters(design,work,types.SimpleNamespace(**globals()),[next(c for c in design.allComponents if c.name.startswith(pid)) for pid in ['111','112','113']],variant='A')
        if 'camera' in actions: load_helper(work,'assembly_finish').finish_camera(design,work,types.SimpleNamespace(**globals()))
        if 'bumper' in actions: load_helper(work,'assembly_finish').round_bumpers(design,work,types.SimpleNamespace(**globals()))
        if 'electrical' in actions: load_helper(work,'electrical_hardware').create_electrical_hardware(design,work,types.SimpleNamespace(**globals()))
        if 'export' in actions: return export_candidate(app,design,work)
        return inspect_design(design,work)

    if (work.parent/'tmp'/'fusion_job.txt').read_text().startswith('vendor'):
        doc=app.documents.add(C.DocumentTypes.FusionDesignDocumentType)
        doc.name='UGV Fresh vendor interface inspection'
        design=F.Design.cast(app.activeProduct); design.designIntent=F.DesignIntentTypes.HybridDesignIntentType
        result=[]
        for name in ['AK60-6-V3-vendor.step','1120-0003-0096-vendor.step','1310-0016-0012-vendor.step','1622-0032-0012-vendor.step']:
            comp=add_component(design.rootComponent,name).component
            opts=app.importManager.createSTEPImportOptions(str(work/'research'/'vendor'/name))
            app.importManager.importToTarget(opts,comp)
            bounds=comp.boundingBox
            result.append({'file':name,'min':[bounds.minPoint.x*10,bounds.minPoint.y*10,bounds.minPoint.z*10],'max':[bounds.maxPoint.x*10,bounds.maxPoint.y*10,bounds.maxPoint.z*10],'bodies':comp.bRepBodies.count,'occurrences':comp.occurrences.count})
        return result
    project_file=work/'cad'/'fusion_project.json'
    if project_file.exists():
        saved=json.loads(project_file.read_text()); project=app.data.dataProjects.itemById(saved['id'])
    else:
        project=app.data.dataProjects.add('UGV Fresh 2026-09-27','Independent dual UGV design; engineering prototype')
        project_file.write_text(json.dumps({'id':project.id,'name':project.name},indent=2))
    doc=app.documents.add(C.DocumentTypes.FusionDesignDocumentType)
    design=F.Design.cast(app.activeProduct)
    design.designType=F.DesignTypes.ParametricDesignType
    design.designIntent=F.DesignIntentTypes.HybridDesignIntentType
    doc.name='UGV Fresh - Wheel development'
    parameters={'wheel_radius':'75 mm','core_radius':'63 mm','key_height':'3 mm','key_width':'8 mm','tire_clearance':'0.3 mm','wheel_width':'46 mm','flange_t':'3 mm','web_t':'8 mm','drive_web_z':'21.5 mm','key_count':'12','tread_depth':'1 mm','caster_radius':'37.5 mm','caster_core_r':'30 mm','caster_width':'28.5 mm','bearing_seat_r':'11.1 mm','frame_length':'420 mm','frame_width':'360 mm','lower_plate_z':'118 mm','top_plate_z':'247 mm','rear_axle_x':'-130 mm','front_pivot_x':'140 mm','drive_inner_y':'190 mm','caster_trail':'29 mm'}
    for name,expr in parameters.items():
        design.userParameters.add(name,value(expr),'' if name=='key_count' else 'mm','Prototype; fit validation required')
    parts=[make_drive_core(design.rootComponent),make_drive_tire(design.rootComponent),make_drive_flange(design.rootComponent)]
    parts+=make_caster_parts(design.rootComponent)
    if (work.parent/'tmp'/'fusion_job.txt').read_text().startswith('assembly'):
        parts+=create_chassis(design)
        parts+=create_electronics(design)
        import importlib.util, types
        spec=importlib.util.spec_from_file_location("drive_hardware",work/"cad"/"drive_hardware.py")
        hardware=importlib.util.module_from_spec(spec);spec.loader.exec_module(hardware)
        hardware.create_drive_hardware(design,work,types.SimpleNamespace(**globals()))
    if (work.parent/'tmp'/'fusion_job.txt').read_text().startswith('joint'):
        occ=design.rootComponent.occurrences.item(0)
        locate(design.rootComponent,occ,'-130 mm','-75 mm','190 mm','Y')
        design.computeAll(); app.activeViewport.refresh()
        bb=occ.boundingBox
        return {'transform':occ.transform2.asArray(),'min':[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],'max':[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]}
    app.activeViewport.fit()
    out=work/'cad'/'wheel_development.f3d'
    design.exportManager.execute(design.exportManager.createFusionArchiveExportOptions(str(out)))
    mesh_dir=work/'cad'/'development_meshes'; mesh_dir.mkdir(exist_ok=True)
    for comp in parts:
        stl=design.exportManager.createSTLExportOptions(comp,str(mesh_dir/(comp.name[:3]+'.stl')))
        stl.meshRefinement=F.MeshRefinementSettings.MeshRefinementHigh
        design.exportManager.execute(stl)
    return {'project':project.name,'file':str(out),'parts':[{ 'name':c.name,'bodies':c.bRepBodies.count,'features':c.features.count} for c in parts]}
