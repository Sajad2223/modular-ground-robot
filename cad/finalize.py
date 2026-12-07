"""Save native editable variants and their exact derived exchange files."""
from pathlib import Path
import json
import shutil
import adsk.core as C
import adsk.fusion as F


CASTER_PREFIXES=('111 ','112 ','113 ','161 ','B90','B91')
AXIAL_PREFIXES=('111 ','112 ','113 ','B903','B904','B905','B906','B907','B908','B909','B910','B915','B916')


def make_variant_b(design,work,b):
    """Reuse the exact A components and parametric placement history for B."""
    root=design.rootComponent
    if root.attributes.itemByName('UGV','variant_B_created'):return
    if abs(design.userParameters.itemByName('caster_b_offset').value*10-80)>1e-6:
        raise RuntimeError('Prepare shared +/-80mm caster mount patterns before saving A or creating B')
    originals=[j for j in root.jointOrigins if j.name.startswith(CASTER_PREFIXES)]
    rows=[]
    for origin in originals:
        name=origin.name.rsplit(' location',1)[0]
        component=next(c for c in design.allComponents if c.name==name)
        axis='Y' if name.startswith(AXIAL_PREFIXES) else 'Z'
        x,y,z=origin.offsetX.expression,origin.offsetY.expression,origin.offsetZ.expression
        if axis=='Y':
            origin.offsetZ.expression=f'({z})-caster_b_offset'
            z=f'({z})+caster_b_offset'
        else:
            origin.offsetY.expression=f'({y})-caster_b_offset'
            y=f'({y})+caster_b_offset'
        rows.append((component,x,y,z,axis))
    occurrences=[o for o in root.occurrences if o.component.name.startswith(CASTER_PREFIXES)]
    pattern_input=root.features.rectangularPatternFeatures.createInput(
        b.collection(occurrences),root.yConstructionAxis,b.value('2'),
        b.value('2*caster_b_offset'),F.PatternDistanceType.SpacingPatternDistanceType)
    pattern_input.quantityTwo=b.value('1')
    root.features.rectangularPatternFeatures.add(pattern_input).name='Second front caster at twice caster B offset'
    root.attributes.add('UGV','variant_B_created','yes')
    design.computeAll()
    (Path(work)/'verification'/'variant_B_creation.json').write_text(json.dumps({'copied_caster_occurrences':len(rows),'pivot_y_mm':[-80,80],'method':'Original parametric joints at minus caster_b_offset; native occurrence pattern at2*caster_b_offset creates the second caster. A cloud file/local archive preserved before variant modification.'},indent=2))


def save_views(app,design,work,variant):
    design.activateRootComponent()
    output=Path(work)/'results'/'previews';output.mkdir(parents=True,exist_ok=True)
    for comp in design.allComponents:
        for sketch in comp.sketches:
            if sketch.isVisible:sketch.isVisible=False
        for plane in comp.constructionPlanes:
            if plane.isLightBulbOn:plane.isLightBulbOn=False
        for joint in comp.joints:
            try:
                if joint.isLightBulbOn:joint.isLightBulbOn=False
            except RuntimeError:pass
        for origin in comp.jointOrigins:
            if origin.isLightBulbOn:origin.isLightBulbOn=False
    camera=app.activeViewport.camera
    camera.cameraType=C.CameraTypes.OrthographicCameraType
    camera.eye=C.Point3D.create(80,-100,90)
    camera.target=C.Point3D.create(0,0,22)
    camera.upVector=C.Vector3D.create(0,0,1)
    camera.viewExtents=85
    camera.isFitView=False;camera.isSmoothTransition=False
    app.activeViewport.visualStyle=C.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
    app.activeViewport.camera=camera;app.activeViewport.refresh()
    app.activeViewport.saveAsImageFile(str(output/f'assembly_{variant}_native.png'),1800,1300)
    hidden=[]
    for occ in design.rootComponent.allOccurrences:
        if occ.component.name.startswith(('121 ','702 ','137 ','B820','B821','B822')) and occ.isLightBulbOn:
            hidden.append(occ);occ.isLightBulbOn=False
    app.activeViewport.refresh()
    app.activeViewport.saveAsImageFile(str(output/f'assembly_{variant}_service.png'),1800,1300)
    for occ in hidden:occ.isLightBulbOn=True
    app.activeViewport.refresh()


def export_variant(app,design,work,b,variant):
    work=Path(work);out=work/'cad'/f'UGV_{variant}';out.mkdir(parents=True,exist_ok=True)
    design.computeAll();inspection=b.inspect_design(design,work)
    # User requested immediate handoff. Preserve the editable current work with
    # every issue recorded; this is explicitly not a manufacturing release.
    review_status='DESIGN REVIEW ONLY — NOT PRINT READY; unresolved native clashes and unexecuted electrical/lid revisions'
    shutil.copy2(work/'verification'/'assembly_inspection.json',work/'verification'/f'assembly_{variant}_inspection.json')
    b.load_helper(work,'drive_hardware').refresh_drive_manifest(design,work)
    b.load_helper(work,'caster_hardware').refresh_caster_manifest(design,work,b,variant)
    project_info=json.loads((work/'cad'/'fusion_project.json').read_text())
    project=app.data.dataProjects.itemById(project_info['id'])
    save_views(app,design,work,variant)
    name=f'UGV {variant} - Fresh 2026-09-27 - Engineering prototype'
    document=app.activeDocument
    if not document.dataFile or document.dataFile.name!=name:
        if not document.saveAs(name,project.rootFolder,review_status,''):
            raise RuntimeError('Fusion cloud saveAs returned false')
    elif not document.save(review_status):
        raise RuntimeError('Fusion cloud save returned false')
    manager=design.exportManager
    archive=out/f'UGV_{variant}.f3d'
    if not manager.execute(manager.createFusionArchiveExportOptions(str(archive))):raise RuntimeError('Native archive export failed')
    step_ok=manager.execute(manager.createSTEPExportOptions(str(out/f'UGV_{variant}.step'),design.rootComponent))
    if not step_ok:
        (out/f'UGV_{variant}.step').unlink(missing_ok=True)
    materials={p['id']:('TPU' if 'TPU' in p['material_grade'] else 'ABS') for p in json.loads((work/'research'/'printed_parts.json').read_text())['parts']}
    metal=work/'cad'/'Purchased_fabrication';metal.mkdir(exist_ok=True)
    previews=work.parent/'tmp'/'final_component_meshes';previews.mkdir(exist_ok=True)
    mesh_catalog=[]
    # B changes shared occurrence placements only. Reuse the exact inspected
    # local A part files; its complete assembly STEP is still freshly exported.
    reuse_local_parts = variant=='B' and (work/'cad'/'UGV_A'/'native_save.json').exists()
    for comp in design.allComponents:
        if not comp.bRepBodies.count or comp.name.startswith('REFERENCE '):continue
        pid=comp.name.split(' ',1)[0]
        if pid in materials:
            dest=out/materials[pid];dest.mkdir(exist_ok=True)
            if reuse_local_parts:
                for suffix in ('stl','step'):
                    shutil.copy2(work/'cad'/'UGV_A'/materials[pid]/f'{pid}.{suffix}',dest/f'{pid}.{suffix}')
            else:
                opts=manager.createSTLExportOptions(comp,str(dest/f'{pid}.stl'));opts.meshRefinement=F.MeshRefinementSettings.MeshRefinementHigh
                if not manager.execute(opts):raise RuntimeError('STL export failed: '+pid)
                if not manager.execute(manager.createSTEPExportOptions(str(dest/f'{pid}.step'),comp)):raise RuntimeError('STEP export failed: '+pid)
        elif (pid.isdigit() and 700<=int(pid)<800) or pid in ('B820','B823','B824','B905','B906','B907','B911','B960','B1010'):
            if not reuse_local_parts or not (metal/f'{pid}.step').exists():
                if not manager.execute(manager.createSTEPExportOptions(str(metal/f'{pid}.step'),comp)):raise RuntimeError('Fabrication STEP failed: '+pid)
        # Root-context placements in the inspection report position these local meshes.
        safe=''.join(c if c.isalnum() or c in '-_ ' else '_' for c in str(comp.id)+'_'+comp.name)
        if not reuse_local_parts or not (previews/(safe+'.stl')).exists():
            opts=manager.createSTLExportOptions(comp,str(previews/(safe+'.stl')))
            opts.meshRefinement=F.MeshRefinementSettings.MeshRefinementLow
            if not manager.execute(opts):raise RuntimeError('Preview mesh failed: '+comp.name)
        mesh_catalog.append({'component':comp.name,'component_id':comp.id,'file':safe+'.stl'})
    (previews/'catalog.json').write_text(json.dumps(mesh_catalog,indent=2))
    row={'project':project.name,'document':name,'archive':str(archive),'step':str(out/f'UGV_{variant}.step') if step_ok else None,'assembly_STEP_export_succeeded':step_ok,'saveAs_returned':True,'release_status':review_status,'shared_local_parts_copied_from_A':reuse_local_parts,'health_issues':json.loads((work/'verification'/'assembly_inspection.json').read_text())['issues']}
    datafile=document.dataFile
    if datafile:row.update({'dataFile_id':datafile.id,'dataFile_name':datafile.name,'cloud_processing_complete':datafile.isComplete})
    if variant=='B':
        previous=json.loads((work/'cad'/'UGV_A'/'native_save.json').read_text())
        if previous.get('dataFile_id')==row.get('dataFile_id'):raise RuntimeError('A and B cloud identifiers unexpectedly match')
    (out/'native_save.json').write_text(json.dumps(row,indent=2))
    return row
