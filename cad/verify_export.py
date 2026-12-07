"""Native inspection/export helpers. Never declare physical verification here."""
from pathlib import Path
import json
import adsk.core as C
import adsk.fusion as F


def native_interference(design,work,b):
    design.computeAll();C.Application.get().activeViewport.refresh()
    objects=[];invalid=[]
    for occurrence in design.rootComponent.allOccurrences:
        for body in occurrence.bRepBodies:
            native=body.nativeObject or body
            try:
                if not native.isSolid or native.volume<=1e-9:invalid.append({'body':occurrence.fullPathName+' / '+body.name,'reason':'Non-solid or zero volume'})
                else:objects.append(body)
            except RuntimeError as error:
                invalid.append({'body':occurrence.fullPathName+' / '+body.name,'reason':str(error)})
    (Path(work)/'verification'/'interference_inputs.json').write_text(json.dumps({'valid_solids':len(objects),'excluded':invalid},indent=2))
    request=design.createInterferenceInput(b.collection(objects))
    request.areCoincidentFacesIncluded=False
    result=design.analyzeInterference(request)
    rows=[]
    for interference in result:
        first,second=interference.entityOne,interference.entityTwo
        def identity(entity):
            context=getattr(entity,'assemblyContext',None)
            parent=getattr(entity,'parentComponent',None)
            return (context.fullPathName+' / ' if context else (parent.name+' / ' if parent else ''))+entity.name
        volume=interference.interferenceBody.volume*1000
        if volume>0.001:
            bb=interference.interferenceBody.preciseBoundingBox
            rows.append({'first':identity(first),'second':identity(second),'intersection_mm3':volume,'bounds_mm':[[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]]})
    rows.sort(key=lambda x:-x['intersection_mm3'])
    data={'status':'Native solid intersection results. Classify intentional thread/envelope overlaps separately; no physical test or clearance certification.','body_count':len(objects),'zero_volume_bodies':invalid,'positive_intersections':rows}
    variant='B' if design.rootComponent.attributes.itemByName('UGV','variant_B_created') else 'A'
    data['variant']=variant
    (Path(work)/'verification'/'native_interferences.json').write_text(json.dumps(data,indent=2))
    (Path(work)/'verification'/f'native_interferences_{variant}.json').write_text(json.dumps(data,indent=2))
    return {'bodies':len(objects),'excluded_surface_count':len(invalid),'intersections':len(rows),'largest':rows[:10]}


def visual_setup(app,design,work):
    for c in design.allComponents:
        for s in c.sketches:s.isVisible=False
        for p in c.constructionPlanes:p.isLightBulbOn=False
        for j in c.joints:
            try:j.isLightBulbOn=False
            except RuntimeError:pass
        for j in c.jointOrigins:j.isLightBulbOn=False
    cam=app.activeViewport.camera
    cam.viewOrientation=C.ViewOrientations.IsoTopRightViewOrientation
    cam.isFitView=True;cam.isSmoothTransition=False
    app.activeViewport.camera=cam;app.activeViewport.refresh()
    out=Path(work)/'results'/'previews';out.mkdir(parents=True,exist_ok=True)
    app.activeViewport.saveAsImageFile(str(out/'assembly_A_native.png'),1800,1300)
    return {'image':str(out/'assembly_A_native.png')}


def appearance_inventory(app,design):
    result=[]
    for lib in app.materialLibraries:
        result.append({'name':lib.name,'appearances':[a.name for a in lib.appearances][:150]})
    return result


def diagnose_joints(design,work):
    """Identify failed joint references before deciding whether to repair/remove them."""
    rows=[]
    for comp in design.allComponents:
        for joint in comp.joints:
            if joint.healthState==F.FeatureHealthStates.HealthyFeatureHealthState:continue
            row={'component':comp.name,'joint':joint.name,'message':joint.errorOrWarningMessage}
            for attr in ('occurrenceOne','occurrenceTwo','geometryOrOriginOne','geometryOrOriginTwo'):
                try:
                    entity=getattr(joint,attr)
                    row[attr]=None if entity is None else {'type':entity.objectType,'name':getattr(entity,'name',None),'valid':entity.isValid,'path':getattr(entity,'fullPathName',None)}
                except RuntimeError as error:row[attr]={'error':str(error)}
            rows.append(row)
    (Path(work)/'verification'/'joint_diagnostics.json').write_text(json.dumps(rows,indent=2))
    return rows


def verify_cloud_saves(app, work):
    """Confirm both distinct saved native files finished cloud processing."""
    work=Path(work)
    project_info=json.loads((work/'cad'/'fusion_project.json').read_text())
    project=app.data.dataProjects.itemById(project_info['id'])
    files={f.id:f for f in project.rootFolder.dataFiles}
    rows=[]
    for variant in ('A','B'):
        evidence=json.loads((work/'cad'/f'UGV_{variant}'/'native_save.json').read_text())
        f=files.get(evidence['dataFile_id'])
        rows.append({'variant':variant,'id':evidence['dataFile_id'],'name':f.name if f else None,
                     'found_in_project':f is not None,'processing_complete':bool(f and f.isComplete)})
    result={'project':project.name,'files':rows,'distinct_ids':rows[0]['id']!=rows[1]['id']}
    (work/'verification'/'cloud_save_verification.json').write_text(json.dumps(result,indent=2))
    return result
