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
def box(size,p):
 m=tm.creation.box(size);m.apply_translation(p);return m
def union(*m):return tm.boolean.union(list(m),engine='manifold')
def cut(m,*b):return tm.boolean.difference([m,*b],engine='manifold')
def hull(*m):return tm.convex.convex_hull(tm.util.concatenate(m).vertices)
def holes(points,d,h,z):return [cyl(d/2,h,[x,y,z],32) for x,y in points]
def slot(x,y,d,travel,h,z):return union(box([travel,d,h],[x,y,z]),cyl(d/2,h,[x-travel/2,y,z],32),cyl(d/2,h,[x+travel/2,y,z],32))
plate_points=P['plate_bolt_xy'];mounts=[(118,y) for _,y in P['is_adapter_xy']]
# Build from the common flat ends of the two brake feet towards the motor.
# x decreases upwards on the print bed. Width and axial offsets grow at <= 1:1.
def section(x, y0, y1, z0, z1):
 # R2 edge breaks run along the print direction. Keep the mating lands flat.
 r=min(2.,(z1-z0)/2,(y1-y0)/2)
 points=[]
 for yc,zc,start in [(y1-r,z1-r,0),(y0+r,z1-r,90),(y0+r,z0+r,180),(y1-r,z0+r,270)]:
  for a in np.radians(np.linspace(start,start+90,9)):
   if z0 == 0 and start >= 180:
    # Preserve the full width of the motor-side seating face.
    points.append([x, y0 if start == 180 else y1, 0])
    break
   points.append([x,yc+r*np.cos(a),zc+r*np.sin(a)])
 return np.asarray(points)

def loft(stations):
 return union(*[tm.convex.convex_hull(np.vstack([a,b])) for a,b in zip(stations,stations[1:])])

def root_arc(radius):
 # Circular inside corner. Each layer narrows away from the bed.
 for angle in np.linspace(0,math.pi/2,15):
  yield 136-radius+radius*math.cos(angle), radius*(1-math.sin(angle))

# Keep the A2 mounting face and the rear motor seating face fixed.
heel=loft([section(x,13,42,0,74) for x in [150,136]])
outer_tab=loft([section(x,13,42,57-offset,74) for x,offset in root_arc(5)] +
               [section(120,13,39,57,74),section(110,17,31,57,74),section(108,17,31,57,74),
                # A tapered lip closes the thin edge behind each screw-head recess.
                section(106,17,31,59,74),section(101,17,31,64,74)])
back_arm=loft([section(x,13,42,0,9+offset) for x,offset in root_arc(10)] +
              [section(111,16,52,0,6.5),section(99,18,55,0,6.5),section(76,20,59,0,6.5),
               section(61,11,60,0,6),section(47,-2,61,0,10)])
# Keep depth on the brake side of the datum, along the outer flank of the caliper.
flank=loft([section(136,35,42,0,9),section(126,35,42,0,9),
            section(111,44,52,0,9),section(99,44,55,0,9),
            section(76,44,59,0,8),section(61,44,60,0,6)])
arm=union(heel,outer_tab,back_arm,flank)
mirror=arm.copy();mirror.apply_scale([1,-1,1])
# One transverse rib ties the two tab roots together, clear of the cable and bolts.
tie=loft([section(150,-19,19,64,74),section(141,-19,19,64,74),
          section(134,-19,19,68,74)])

# Blend the shoulder of the plate around the tail with a tangent quadratic arc.
plate_shoulder=[]
for t in np.linspace(0,1,13):
 x,y=(1-t)**2*np.array([-35,61])+2*t*(1-t)*np.array([-40,61])+t*t*np.array([-45,56])
 plate_shoulder.append((x,y))
plate=loft([section(x,-y,y,0,10) for x,y in [(47,61),*plate_shoulder,(-60,41)]])
mount=union(arm,mirror,tie,plate)

def roofed_slot(x,y,d,travel,z0,z1):
 # Tangents to the circular bore meet above it at 45 degrees. The nominal
 # screw clearance is preserved below that small relief at the crown.
 radius=d/2
 def end(cx):
  circle=cyl(radius,z1-z0,[cx,y,(z0+z1)/2],96)
  tip=np.array([[cx-radius*2**.5,y,z] for z in (z0,z1)])
  return tm.convex.convex_hull(np.vstack([circle.vertices,tip]))
 if not travel:return end(x)
 return hull(end(x-travel/2),end(x+travel/2))

mount=cut(mount,roofed_slot(0,0,40,0,-1,11),
          *[roofed_slot(x,y,7.5,0,-1,11) for x,y in P['motor_mount_xy']],
          *[roofed_slot(x,y,6.6,8,56,75) for x,y in mounts],
          *[roofed_slot(x,y,11.6,8,67,75) for x,y in mounts])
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
manifest={'variant':'OPEN-06-SINGLE','selected_brake_adapter':'Clarks A2 / CB-F160IS, front 160 mm (user confirmed 2026-11-24)','pad_alignment_verified':False,'alignment_audit':'alignment-audit.json','clearance_scope':'Mount non-interference only. Does not establish pad-to-rotor alignment.','basis':'R07 motor datums and R06 image-estimated CMD23. Two-piece OPEN-01 and enclosed R07 retained separately.','status':'Static fit prototype; no powered-use or containment rating.','prints':records,'collar':'Reference only; not a functioning torque/retention design.','selected_interference_checks':checks,'allowance_checks':allowances,'nominal_geometry_pass':True,'real_fit_verified':False,'shaft_z_mm':[15,40],'hub_z_mm':[18,38],'rotor_z_mm':28,'motor_mount_xy_mm':P['motor_mount_xy'],'IS_pitch_mm':51,'print_orientation':'Flat ends of the two outer yokes down, rotor plane vertical. Sloped arms and 45-degree hole crowns.','plate_joint_hardware_removed':True,'open_items':['Actual motor threads and ports','Actual brake/adapter dimensions and cable motion','Functional metal shaft hub and disc bolt retention','Hot strength, bearings, speed, brake duty and guard for powered tests']}
from check_brake_stack import audit_stack, draw_sections
from check_underside import check_underside
manifest['motor_facing_underside'] = check_underside(mount, ROOT/'motor-underside.svg')
manifest['brake_stack'] = audit_stack(allmeshes)
manifest['mount_refinement_mm'] = {'outer_edge_radius':2,'tab_root_radius':5,'return_arm_root_radius':10,'return_arm_outer_flank_thickness_at_x76':8,'previous_return_arm_thickness_at_x76':5,'transverse_rib_root_thickness':10}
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
  if f.is_file() and f.suffix in ['.glb','.3mf','.stl','.json','.html','.js','.py','.md','.png','.svg','.txt']:z.write(f,f.name)

 for artifact in sorted((ROOT/'photo-dimensions').glob('*')):
  if artifact.is_file():
   z.write(artifact, artifact.relative_to(ROOT))
