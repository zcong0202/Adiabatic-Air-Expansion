# One-piece motor / brake mount · OPEN-06

Motor plate and brake support are one connected printed solid. No walls or cover. A transverse rib ties the brake tabs together. The tab roots have 5 mm fillets and the return-arm roots have 10 mm fillets. Each return arm has an 8 mm outer flank at the former thin section. The full motor-facing underside shares one plane. The reinforcement sits on the brake side. Motor and brake attachment bolts remain.

- Mount: **210 × 122 × 74 mm**. File: `single-piece-mount-FIT-ONLY.stl`.
- Collar: separate `shaft-collar-REFERENCE.stl`. It rotates with the shaft and must not be joined to the stationary mount.
- Viewer: `index.html`. Mount only / full assembly / exploded views.

## Print and fit

Open `H2S-mount-fit.3mf` in Bambu Studio. Keep the saved orientation with both outer yokes on the bed. The rotor plane is vertical. Use the H2S 0.4 mm profile, generic PLA, a textured PEI plate and 0.2 mm layers. Supports are off. The 10 mm outer brim aids adhesion. The STL also ships in print orientation.

Bambu Studio estimated 3 h 27 min and 105.70 g. The STL is one closed solid. Its steepest downward face above the bed is 45° from vertical. The slice contains normal bridge paths and zero support paths. See `support-free-check.json`. This is a static fit print. Physical fit, print quality and strength under load still need tests.

Motor estimates remain Ø108 × 48 mm body, Ø35 × 15 mm boss and Ø12 × 25 mm exposed shaft. Motor holes remain at (0,+44) and (0,−39) mm, with 7.5 mm printed clearance. Brake adapter slots retain 51 mm pitch and ±4 mm radial adjustment. Rotor plane remains 28 mm from the motor face. The brake adapter is separate metal hardware. Actual threads, adapter offsets and motor ports remain unverified.

## Brake mounting faces

IMG_5282 shows the cable lever and both caliper mounting ears on the same side of the disc. OPEN-06 carries the printed tabs around the disc rim to that side. It replaces the earlier support-free mount. The ear axes sit at z = 38 mm and the modeled A2 seating face at z = 57 mm on the outward side of the z = 28 mm disc midplane. The two A2 slots are centred at x = 118 mm and y = ±25.5 mm relative to the shaft. These absolute positions are layout estimates. The photograph establishes orientation only. The caliper straddles the disc. Open **Photo and CAD sections** in the viewer for sections through each interface. The model checks both tab contacts, both caliper ear contacts and interference between the adapter and caliper. These checks apply to an estimated reference for the purchased A2. Measure the real A2 with the brake assembled before accepting its radial and axial location.

## Alignment audit · 24 Nov 2026

User selected the front 160 mm A2 / CB-F160IS adapter. See `alignment-review.html`. The estimated rectangular pad corners overhang the rotor by 0.753 mm. Nominal axial clearances are 1.1 mm per side, not manufacturer setup values. Mount clearance checks do not verify pad alignment. Actual A2 hole-to-rotor transform and pad outline remain required. The projected pad outline remains an estimate.

## Evidence and limits

`manifest.json` records the connected-solid check, bed envelope, selected non-interference checks and 3 mm local brake/control allowances. These apply to the estimated CMD23 model. Actual brake fit remains unverified. No structural or thermal qualification is claimed.

The collar has a plain 12.4 mm bore and six plain disc holes on a 44 mm pitch circle. It has no working shaft clamp, key, thread or axial retention. It remains a reference, not a powered coupling. The open mount provides no rotor guard.

Next: check actual hardware fit, specify a functional shaft hub, then validate strength and hot duty before powered use.

## Rebuild

Python: numpy, trimesh, manifold3d; Pillow for previews. Run `python build.py`, `python render_preview.py`, then `python build.py` to pack images. Frozen `reference-inputs.json` and `brake_reference.py` preserve source geometry. Viewer uses the included offline Three.js bundle (0.170.0).

Previous two-piece variant: `../open-mount/index.html`. Enclosed variant: `../index.html`.
