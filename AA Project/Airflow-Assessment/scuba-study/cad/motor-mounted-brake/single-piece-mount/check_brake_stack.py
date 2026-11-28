"""Verify mating faces on the estimated brake assembly and draw true mesh sections."""
import math
import numpy as np
import trimesh as tm
from manifold3d import CrossSection, OpType


def mating_face(mesh, axis, plane, positive_half):
    triangles = mesh.triangles
    ring = triangles[np.all(np.isclose(triangles[:, :, axis], plane, atol=1e-4, rtol=0), axis=1)]
    ring = ring[(ring[:, :, 1].mean(axis=1) > 0) == positive_half]
    polygons = []
    for triangle in np.delete(ring, axis, axis=2):
        a, b = triangle[1:] - triangle[0]
        if a[0]*b[1] - a[1]*b[0] < 0:
            triangle = triangle[::-1]
        polygons.append(CrossSection([triangle]))
    return CrossSection.batch_boolean(polygons, OpType.Add)


def audit_stack(meshes):
    tabs, adapter, caliper, lever = [meshes[k] for k in ('single-piece-mount','adapter','caliper','brake-arm')]
    is_face = float(adapter.bounds[1,2])
    lever_start = float(lever.bounds[0,2])
    disc_front = float(meshes['rotor'].bounds[1,2])
    # The photograph shows the caliper ears and cable lever on one side of the disc.
    # Check the actual ear seat triangles independently for each mounting hole.
    for half in (False,True):
        triangles = caliper.triangles
        seat = triangles[np.all(np.isclose(triangles[:,:,0],115.,atol=1e-4),axis=1)]
        seat = seat[(seat[:,:,1].mean(axis=1) > 0) == half]
        assert len(seat) and seat[:,:,2].min() > disc_front
    assert min(lever_start, is_face, float(meshes['pm-bolts'].bounds[0,2])) > disc_front
    result = {'basis':'Estimated CAD only. Contact areas are nominal planar mesh areas.',
              'same_side_of_disc_verified_in_CAD':True, 'rotor_outer_face_z_mm':disc_front, 'tab_seat_z_mm':is_face, 'adapter_z_range_mm':adapter.bounds[:,2].tolist(),
              'lever_z_range_mm':lever.bounds[:,2].tolist(), 'contacts':[]}
    for name, first, second, axis, plane in [('Tab to A2',tabs,adapter,2,is_face),
                                                ('A2 to caliper ear',adapter,caliper,0,115.)]:
        # At each contact plane compare the coincident metal/printed faces.
        # A zero intersection volume alone would also pass if the parts were apart.
        for half in (False,True):
            face = mating_face(first,axis,plane,half) ^ mating_face(second,axis,plane,half)
            assert face.area() > 25, (name,half,face.area())
            result['contacts'].append(dict(pair=name,y_side='+' if half else '-',area_mm2=round(face.area(),2)))
    overlap = tm.boolean.intersection([adapter,caliper],engine='manifold')
    volume = 0. if overlap.is_empty else abs(float(overlap.volume))
    assert math.isfinite(volume) and volume < .001
    result['adapter_caliper_interference_mm3'] = round(volume,6)
    for a,b in [('pm-bolts','caliper'),('adapter','arm-envelope'),('adapter','brake-wire'),
                ('adapter','barrel-adjuster'),('rotor','caliper'),('rotor','adapter')]:
        overlap=tm.boolean.intersection([meshes[a],meshes[b]],engine='manifold')
        assert overlap.is_empty or abs(float(overlap.volume)) < .001, (a,b)
    return result


def draw_sections(meshes, destination):
    # z runs horizontally away from the motor. x runs upward away from the shaft.
    colors = {'single-piece-mount':'#647983','adapter':'#bd793c','caliper':'#38444d',
              'rotor':'#9daab1','pads':'#85564b','brake-arm':'#167965'}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 480" role="img"><title>Brake assembly sections from the estimated CAD</title>',
           '<rect width="990" height="480" fill="#fff"/>',
           '<g font-family="Arial,sans-serif" fill="#192a30">',
           '<text x="28" y="38" font-size="25" font-weight="bold">How the brake seats</text>',
           '<text x="28" y="67" font-size="15">Three parallel sections through the CAD. Shaft direction runs left to right. Radial distance increases upward.</text>']
    xpos=28
    names=['Printed mount','A2 adapter','Caliper','Disc','Pads','Cable lever']
    for (key,color),name in zip(colors.items(),names):
        svg.append(f'<rect x="{xpos}" y="86" width="12" height="12" fill="{color}"/><text x="{xpos+18}" y="97" font-size="13">{name}</text>')
        xpos+=len(name)*8+42
    for i,(y,title,note) in enumerate([(25.5,'Tab and A2 screw','Tab reaches the outward A2 face.'),(37.085,'Caliper post screw','Ear and lever are on the disc’s outer side.'),(0.,'Lever and pads','The pads straddle the disc.')]):
        left=28+i*318; scale=2.85
        svg.append(f'<text x="{left}" y="143" font-size="17" font-weight="bold">{title}</text><text x="{left}" y="164" font-size="14">{note}</text>')
        def xy(v):
            return left+(v[2]+21)*scale, 182+(132-v[0])*scale
        svg.append(f'<clipPath id="panel{i}"><rect x="{left}" y="182" width="291" height="215"/></clipPath><g clip-path="url(#panel{i})">')
        for key,color in colors.items():
            section=meshes[key].section(plane_origin=[0,y,0],plane_normal=[0,1,0])
            if section is None:continue
            paths=[]
            for line in section.discrete:
                points=' L'.join('%.2f %.2f'%xy(v) for v in line)
                paths.append('M'+points+' Z')
            svg.append(f'<path d="{" ".join(paths)}" fill-rule="evenodd" fill="{color}" stroke="#fff" stroke-width=".4"/>')
        svg.append('</g>')
        for z in [0,28,60]:
            xx=left+(z+21)*scale
            svg.append(f'<path d="M{xx} 399v5" stroke="#849396"/><text x="{xx}" y="421" text-anchor="middle" font-size="12">{z}</text>')
    svg.append('<text x="28" y="457" font-size="14">Axial position in mm from the motor face. Fasteners omitted in section. A2 casting and caliper offsets are estimates.</text></g></svg>')
    destination.write_text(''.join(svg))
