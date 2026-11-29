"""Parametric B-rep for the OPEN-08 static fit mount. Dimensions in mm."""
from dataclasses import dataclass
from math import sqrt
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Fit:
    motor_screw_d: float = 6.0       # Assumed largest shank for this fit print
    motor_diametral_allowance: float = 0.8
    coupon_width_tolerance: float = 0.2  # Proposed acceptance band, verify on print
    motor_travel: float = 4.0       # Total slot centre travel along the motor hole line
    adapter_screw_d: float = 6.0
    adapter_diametral_allowance: float = 0.6
    adapter_travel: float = 8.0     # Radial
    head_recess_d: float = 12.6
    boss_clear_d: float = 42.0
    boss_crown_r: float = 4.0
    tab_root_r: float = 5.0
    return_root_r: float = 10.0


def capsule(x, y, diameter, travel, angle, z, height):
    return (cq.Workplane("XY").workplane(offset=z).center(x, y)
            .slot2D(diameter + travel, diameter, angle).extrude(height))


def footprint():
    # A circular motor end and tangent shoulder curves replace the station facets.
    return (cq.Workplane("XY").moveTo(0, -60).lineTo(52, -60)
            .bezier([(85,-60),(112,-42),(136,-42)], includeCurrent=True)
            .lineTo(145,-42).radiusArc((150,-37),-5).lineTo(150,37)
            .radiusArc((145,42),-5).lineTo(136,42)
            .bezier([(112,42),(85,60),(52,60)], includeCurrent=True)
            .lineTo(0,60).threePointArc((-60,0),(0,-60)).close().extrude(75))


def centre_opening():
    lower = [(48,-3),(60,-13),(76,-19)]
    return (cq.Workplane("XY").moveTo(48,0).bezier(lower,includeCurrent=True)
            .bezier([(92,-25),(118,-13),(136,-13)],includeCurrent=True)
            .lineTo(155,-13).lineTo(155,13).lineTo(136,13)
            .bezier([(118,13),(92,25),(76,19)],includeCurrent=True)
            .bezier([(60,13),(48,3),(48,0)],includeCurrent=True).close().extrude(80))


def boss_opening(fit):
    # A circular clearance envelope with two 45-degree tangent lines and an
    # R4 tangent crown. The small curved cap closes at the top of the edge-down print.
    r, tip = fit.boss_clear_d/2, fit.boss_crown_r
    assert 0 < tip < r
    a, b = r/sqrt(2), tip/sqrt(2)
    centre = -(r-tip)*sqrt(2)
    return (cq.Workplane("XY").workplane(offset=-1).moveTo(-a,-a)
            .threePointArc((r,0),(-a,a)).lineTo(centre-b,b)
            .threePointArc((centre-tip,0),(centre-b,-b)).close().extrude(13))


def cut_motor_slot(body, fit, x, y):
    return body.cut(capsule(x,y,fit.motor_screw_d + fit.motor_diametral_allowance,
                            fit.motor_travel,90,-1,13))


def cut_adapter_slot(body, fit, x, y, seat_z):
    body = body.cut(capsule(x,y,fit.adapter_screw_d + fit.adapter_diametral_allowance,
                            fit.adapter_travel,0,seat_z-1,20))
    return body.cut(capsule(x,y,fit.head_recess_d,fit.adapter_travel,0,seat_z+10,9))


def fit_coupon(fit):
    """Duplicate the two hole features and bearing thicknesses for a hardware check."""
    part = cq.Workplane("XY").rect(32,40).extrude(10)
    step = cq.Workplane("XY").workplane(offset=10).center(0,10).rect(32,20).extrude(7)
    part = part.union(step)
    part = cut_motor_slot(part,fit,0,-10)
    part = cut_adapter_slot(part,fit,0,10,0)
    return part.val()


def make_mount(fit=Fit(), motor_y=(44.,-39.), adapter_y=(-25.5,25.5)):
    if min(fit.motor_screw_d, fit.adapter_screw_d, fit.motor_diametral_allowance,
           fit.adapter_diametral_allowance, fit.motor_travel, fit.adapter_travel) <= 0:
        raise ValueError("Set positive shank sizes, clearances and slot travel")
    if fit.head_recess_d <= fit.adapter_screw_d + fit.adapter_diametral_allowance:
        raise ValueError("The head pocket must leave a bearing shoulder around the shank")
    outer = footprint()
    base_profile = (cq.Workplane("XZ").moveTo(-60,0).lineTo(150,0).lineTo(150,9)
                    .lineTo(123,9).bezier([(119,9),(115,6.5),(111,6.5)],includeCurrent=True)
                    .lineTo(68,6.5).bezier([(61,6.5),(56,10),(49,10)],includeCurrent=True)
                    .lineTo(-60,10).close().extrude(70,both=True))
    base = outer.intersect(base_profile).cut(centre_opening())
    # Two narrow rounded flanks add section depth outside the caliper.
    for sign in (-1,1):
        rail = capsule(84,sign*49,9,43,0,0,8)
        base = base.union(rail.intersect(outer))

    # A single side sketch defines the inside bend of each yoke. Its two circular
    # arcs are structural root fillets, tangent to the adjoining straight edges.
    rt, rb = fit.tab_root_r, fit.return_root_r
    section = (cq.Workplane("XZ").moveTo(112,57).lineTo(136-rt,57)
               .radiusArc((136,57-rt),rt).lineTo(136,9+rb)
               .radiusArc((136-rb,9),rb).lineTo(121,9).lineTo(121,0)
               .lineTo(150,0).lineTo(150,74).lineTo(101,74).lineTo(101,68)
               .lineTo(112,57).close().extrude(60,both=True))
    # The round nose leaves material around the entire adjustable head pocket.
    arms = []
    for y in adapter_y:
        plan = (cq.Workplane("XY").center(0,y).moveTo(117,-14)
                .lineTo(150,-14).lineTo(150,14).lineTo(117,14)
                .threePointArc((103,0),(117,-14)).close().extrude(74))
        arms.append(section.intersect(plan).intersect(outer))
    tie = (cq.Workplane("XZ").moveTo(134,74).lineTo(150,74).lineTo(150,64)
           .lineTo(143,64).threePointArc((136.636,66.636),(134,73)).close()
           .extrude(19,both=True))
    body = base.union(arms[0]).union(arms[1]).union(tie)
    # Small exposed top edge fillets. The flat motor face remains the seating datum.
    body = body.faces(">Z").edges().fillet(1.2)
    body = body.cut(boss_opening(fit))
    for y in motor_y:
        body = cut_motor_slot(body,fit,0,y)
    for y in adapter_y:
        body = cut_adapter_slot(body,fit,118,y,57)
    solid = body.val().Solids()
    if len(solid) != 1 or not solid[0].isValid():
        raise ValueError("Mount must be one valid B-rep solid")
    return solid[0]


if __name__ == "__main__":
    cq.exporters.export(make_mount(), str(Path(__file__).with_name("motor-brake-mount.step")))
