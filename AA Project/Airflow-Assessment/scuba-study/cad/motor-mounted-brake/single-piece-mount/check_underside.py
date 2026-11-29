"""Check the motor datum in assembly coordinates and export two scaled views."""
from pathlib import Path

import manifold3d as md
import numpy as np


def check_underside(mesh, drawing: Path):
    tolerance = 1e-5
    rear = np.max(abs(mesh.triangles[:, :, 2]), axis=1) <= tolerance
    vertices = mesh.triangles[rear].reshape(-1, 3)
    assert abs(mesh.vertices[:, 2].min()) < tolerance
    assert np.allclose(np.ptp(vertices[:, :2], axis=0), mesh.extents[:2], atol=tolerance)
    assert np.all(mesh.face_normals[rear, 2] < -.999)
    solid = md.Manifold(md.Mesh(mesh.vertices.astype('float32'), mesh.faces.astype('uint32')))
    footprint = solid.slice(0)
    assert len(footprint.decompose()) == 1
    flat_area = mesh.area_faces[rear].sum()
    assert abs(footprint.area() - flat_area) < .01

    def path(section, x, y):
        segments = []
        for polygon in section.to_polygons():
            if len(polygon):
                segments.append('M' + ' L'.join(f'{x+2*px:.2f} {y-2*py:.2f}' for px, py in polygon) + ' Z')
        return ' '.join(segments)

    # An orthographic silhouette along the width shows the lower edge without
    # perspective. The rear view shows only material on the mating plane.
    side = path(solid.rotate((-90, 0, 0)).project(), 158, 240)
    rear_view = path(footprint, 647, 200)
    drawing.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="980" height="365" viewBox="0 0 980 365">
<title>Flat motor-facing underside, OPEN-08</title><rect width="980" height="365" fill="white"/>
<g font-family="Arial,sans-serif" fill="#1c3035">
<text x="38" y="42" font-size="25" font-weight="bold">Motor-facing underside</text>
<text x="38" y="79" font-size="16">Side elevation</text><text x="527" y="66" font-size="16">Rear contact face</text>
<path d="{side}" fill="#657782" fill-rule="evenodd"/><path d="{rear_view}" fill="#217668" fill-rule="evenodd"/>
<path d="M26 240 H475" stroke="#217668" stroke-width="2"/>
<text x="38" y="273" font-size="16">Motor seating plane · z = 0 mm</text>
<text x="527" y="350" font-size="15">Green shows material in contact with the plane.</text>
<text x="38" y="305" font-size="15">210 mm from plate end to yoke end.</text></g></svg>''')
    return {'assembly_datum_z_mm': 0, 'material_below_datum_mm': max(0., -float(mesh.bounds[0, 2])),
            'contact_face_span_xy_mm': np.ptp(vertices[:, :2], axis=0).round(4).tolist(),
            'connected_contact_regions': 1, 'coplanar_area_mm2': round(float(flat_area), 2),
            'mesh_check_tolerance_mm': tolerance}
