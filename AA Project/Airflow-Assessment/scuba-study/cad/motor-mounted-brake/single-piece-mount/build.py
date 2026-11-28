"""Single-piece open motor/brake mount variant. Static fit geometry; no wall, cover or guard."""
from pathlib import Path
import json,math,zipfile,shutil
import numpy as np
import trimesh as tm
ROOT=Path(__file__).resolve().parent;PARENT=ROOT.parent
snapshot=ROOT/'reference-inputs.json'
if not snapshot.exists():snapshot.write_text(json.dumps({'parameters':json.loads((PARENT/'parameters.json').read_text()),'assembly':json.loads((PARENT/'assembly.json').read_text())},separators=(',',':')))
frozen=json.loads(snapshot.read_text());P=frozen['parameters'];source=frozen['assembly']
if not (ROOT/'brake_reference.py').exists():shutil.copyfile(PARENT/'brake_estimate.py',ROOT/'brake_reference.py')
from brake_reference import make_brake
exact_brake,_,_=make_brake(P['rotor_plane'])
for d in source:
 if d['id'] in exact_brake:
  d['vertices']=exact_brake[d['id']].vertices.tolist();d['faces']=exact_brake[d['id']].faces.tolist()
lookup={d['id']:d for d in source}
def mesh(ident):
 d=lookup[ident];return tm.Trimesh(d['vertices'],d['faces'],process=True)
def cyl(r,h,p,n=64):
 m=tm.creation.cylinder(radius=r,height=h,sections=n);m.apply_translation(p);return m
def cut(m,*b):return tm.boolean.difference([m,*b],engine='manifold')

# The STEP solid is the master for the print and viewer meshes.
import cadquery as cq
from dataclasses import asdict
from mount_cad import Fit, make_mount, fit_coupon
fit = Fit()
solid = make_mount(fit, tuple(y for _,y in P['motor_mount_xy']),
                   tuple(y for _,y in P['is_adapter_xy']))
step_path = ROOT/'motor-brake-mount.step'
cq.exporters.export(solid, str(step_path))
reopened = cq.importers.importStep(str(step_path)).val()
assert reopened.isValid() and len(reopened.Solids()) == 1
assert abs(reopened.Volume()-solid.Volume()) < .01
# Check the clear shank and head cylinders at each nominal travel limit.
for y in (44., -39.):
 for shift in (-fit.motor_travel/2,fit.motor_travel/2):
  shank = cq.Solid.makeCylinder(fit.motor_screw_d/2, 10, cq.Vector(0,y+shift,0))
  assert solid.intersect(shank).Volume() < 1e-5
for y in (-25.5,25.5):
 for shift in (-fit.adapter_travel/2,fit.adapter_travel/2):
  centre = 118+shift
  shank = cq.Solid.makeCylinder(fit.adapter_screw_d/2, 17, cq.Vector(centre,y,57))
  head = cq.Solid.makeCylinder((fit.head_recess_d-.6)/2, 6.8, cq.Vector(centre,y,67))
  assert solid.intersect(shank).Volume() < 1e-5
  assert solid.intersect(head).Volume() < 1e-5
vertices, faces = solid.tessellate(.04, .08)
mount = tm.Trimesh([v.toTuple() for v in vertices], faces, process=True)
mount.process(validate=True)
collar=mesh('hub')
printed={'single-piece-mount':mount}
records=[]
for ident,m in printed.items():
 assert m.is_volume and m.is_watertight and len(m.split())==1,ident
 assert np.all(m.extents<np.array([340,320,340]))
 q=m.copy();q.apply_transform(tm.transformations.rotation_matrix(math.pi/2,[0,1,0]));q.apply_translation([0,0,-q.bounds[0,2]]);q.export(ROOT/(ident+'-FIT-ONLY.stl'))
 reloaded=tm.load(ROOT/(ident+'-FIT-ONLY.stl'));assert reloaded.is_volume and len(reloaded.split())==1
 records.append({'part':ident,'extents_mm':np.round(m.extents,3).tolist(),'single_closed_solid':True,'H2S_bed_fit':True})
coupon = fit_coupon(fit)
coupon_vertices, coupon_faces = coupon.tessellate(.04,.08)
coupon_mesh = tm.Trimesh([v.toTuple() for v in coupon_vertices],coupon_faces)
assert coupon_mesh.is_volume and len(coupon_mesh.split()) == 1
coupon_mesh.apply_transform(tm.transformations.rotation_matrix(math.pi/2,[0,1,0]))
coupon_mesh.apply_translation([0,0,-coupon_mesh.bounds[0,2]])
coupon_mesh.export(ROOT/'bolt-fit-coupon.stl')
q=collar.copy();q.apply_translation([0,0,-q.bounds[0,2]]);q.export(ROOT/'shaft-collar-REFERENCE.stl')
items=[]
frame_d=dict(id='single-piece-mount',label='01 · One-piece motor / brake mount',color='#536871',kind='printed',explode=[0,0,-40],file='single-piece-mount-FIT-ONLY.stl',note='Motor plate and open brake support form one connected solid. The motor-facing underside is flat. Reinforcement runs along the brake-facing outer edges of both arms. The motor hole pattern is retained. Static fit only.',vertices=mount.vertices.tolist(),faces=mount.faces.tolist())
items.append(frame_d)
keep=['hub','motor','shaft','motor-bolts','is-bolts','adapter','rotor','rotor-bolts','caliper','pads','brake-arm','barrel-adjuster','rear-adjuster','brake-pivot','pm-bolts','brake-wire','cable-lead','arm-envelope']
for ident in keep:
 d=dict(lookup[ident])
 if ident=='is-bolts':
  screw=mesh(ident)
  screw.apply_scale([1,1,-1])
  screw.apply_translation([17,0,56])
  d.update(vertices=screw.vertices.tolist(),faces=screw.faces.tolist(),explode=[0,0,60],note='M6 reference. Insert from the exposed tab side towards the A2.')
 if ident=='adapter':d.update(color='#bd793c',note='A2 interface estimate. The printed tabs reach around the disc to the lever side. The two post-mount bosses support the caliper ears. Actual casting offsets need measurement.')
 if ident=='brake-arm':d.update(color='#167965',note='The cable lever shares the outward side of the disc with both caliper mounting ears. The caliper carries the lever and holds one pad on each side of the rotor.')
 if ident=='hub':d.update(label='Shaft collar / disc hub · reference',file='shaft-collar-REFERENCE.stl',reference=True,note='Reference shape only. Plain disc holes and bore; no working threads, clamp, key or axial retention. Metal functional hub still required. Not for powered use.')
 if ident in ['motor','shaft']:d['explode']=[0,0,-110]
 items.append(d)
washers=tm.util.concatenate([cut(cyl(12,1,[x,y,10.5],32),cyl(3.75,3,[x,y,10.5],24)) for x,y in P['motor_mount_xy']])
items.append(dict(id='washers',label='Motor washers',color='#aeb6bc',kind='fastener',explode=[0,0,-20],file=None,note='Metal washer references; motor threads and fastener stack remain unverified.',vertices=washers.vertices.tolist(),faces=washers.faces.tolist()))
allmeshes={d['id']:tm.Trimesh(d['vertices'],d['faces'],process=True) for d in items}
assert all(m.is_volume for m in allmeshes.values()), [(k,m.is_volume) for k,m in allmeshes.items() if not m.is_volume]
checks=[]
for part in [d['id'] for d in items if d['id'] not in ['single-piece-mount','arm-envelope']]:
 for target in ['single-piece-mount']:
  overlap=tm.boolean.intersection([allmeshes[part],allmeshes[target]],engine='manifold');v=0 if overlap.is_empty else float(overlap.volume)
  assert math.isfinite(v) and v<.01,(part,target,v)
  checks.append({'parts':[part,target],'overlap_mm3':round(v,6)})
allowances=[]
for part in ['caliper','barrel-adjuster','rear-adjuster','brake-pivot','arm-envelope']:
 m=allmeshes[part]
 if part!='arm-envelope':m=tm.convex.convex_hull(np.concatenate([m.vertices+np.array([x,y,z]) for x in [-3,3] for y in [-3,3] for z in [-3,3]]))
 for target in ['single-piece-mount']:
  overlap=tm.boolean.intersection([m,allmeshes[target]],engine='manifold');v=0 if overlap.is_empty else float(overlap.volume)
  assert math.isfinite(v) and v<.01,(part,target,v)
  allowances.append({'envelope':part,'target':target,'overlap_mm3':round(v,6)})
manifest={'variant':'OPEN-07-SINGLE','selected_brake_adapter':'Clarks A2 / CB-F160IS, front 160 mm (user confirmed 2026-11-24)','pad_alignment_verified':False,'alignment_audit':'alignment-audit.json','clearance_scope':'Mount non-interference only. Does not establish pad-to-rotor alignment.','basis':'R07 motor datums and R06 image-estimated CMD23. Two-piece OPEN-01 and enclosed R07 retained separately.','status':'Static fit prototype; no powered-use or containment rating.','prints':records,'collar':'Reference only; not a functioning torque/retention design.','selected_interference_checks':checks,'allowance_checks':allowances,'nominal_geometry_pass':True,'real_fit_verified':False,'shaft_z_mm':[15,40],'hub_z_mm':[18,38],'rotor_z_mm':28,'motor_mount_xy_mm':P['motor_mount_xy'],'IS_pitch_mm':51,'print_orientation':'Flat ends of the two outer yokes down, rotor plane vertical. Rounded boss crown and radiused slots.','plate_joint_hardware_removed':True,'open_items':['Actual motor threads and ports','Actual brake/adapter dimensions and cable motion','Functional metal shaft hub and disc bolt retention','Hot strength, bearings, speed, brake duty and guard for powered tests']}
from check_brake_stack import audit_stack, draw_sections
from check_underside import check_underside
manifest['motor_facing_underside'] = check_underside(mount, ROOT/'motor-underside.svg')
manifest['brake_stack'] = audit_stack(allmeshes)
manifest['parametric_fit_mm'] = asdict(fit)
manifest['checked_step'] = {'file':step_path.name,'valid_solids':1,'volume_mm3':round(reopened.Volume(),2),'surface_types':sorted({f.geomType() for f in reopened.Faces()})}
draw_sections(allmeshes, ROOT/'brake-sections.svg')
# Export the same meshes shown in the browser. GLB uses metres.
scene=tm.Scene()
for part in items:
 if part['kind']=='clearance':continue
 model=allmeshes[part['id']].copy()
 model.apply_scale(.001)
 model.visual.face_colors=tm.visual.color.hex_to_rgba(part['color'])
 scene.add_geometry(model,node_name=part['id'],geom_name=part['id'])
scene.export(ROOT/'full-assembly-reference.glb')
(ROOT/'assembly.json').write_text(json.dumps(items,separators=(',',':')))
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'prints':records,'interference_checks':len(checks),'allowance_checks':len(allowances)}))
# The viewer/template are kept local to this variant, so R07 is untouched.
if (ROOT/'viewer.template.html').exists():
 (ROOT/'index.html').write_text((ROOT/'viewer.template.html').read_text().replace('__ASSEMBLY__',json.dumps(items,separators=(',',':'))))
with zipfile.ZipFile(ROOT/'single-piece-mount-fit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ROOT.iterdir():
  if f.is_file() and f.suffix in ['.step','.glb','.3mf','.stl','.json','.html','.js','.py','.md','.png','.svg','.txt']:z.write(f,f.name)

 for artifact in sorted((ROOT/'photo-dimensions').glob('*')):
  if artifact.is_file():
   z.write(artifact, artifact.relative_to(ROOT))
