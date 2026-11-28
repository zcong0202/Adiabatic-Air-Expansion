# One-piece motor / brake mount · OPEN-03

Motor plate and brake support are one connected printed solid. No walls or cover. Two tapered arms connect the brake feet to the motor plate. Motor and brake attachment bolts remain.

- Mount: **174 × 122 × 28 mm**. File: `single-piece-mount-FIT-ONLY.stl`.
- Collar: separate `shaft-collar-REFERENCE.stl`. It rotates with the shaft and must not be joined to the stationary mount.
- Viewer: `index.html`. Mount only / full assembly / exploded views.

## Print and fit

Open `H2S-mount-fit.3mf` in Bambu Studio. Keep the saved orientation with both brake feet on the bed. The rotor plane is vertical. Use the H2S 0.4 mm profile, generic PLA, a textured PEI plate and 0.2 mm layers. Supports are off. The 10 mm outer brim aids adhesion. The STL also ships in print orientation.

Bambu Studio estimated 2 h 29 min and 70.93 g. The STL is one closed solid. Its steepest downward face above the bed is 45° from vertical. The slice contains normal bridge paths and zero support paths. See `support-free-check.json`. This is a static fit print. Physical fit, print quality and strength under load still need tests.

Motor estimates remain Ø108 × 48 mm body, Ø35 × 15 mm boss and Ø12 × 25 mm exposed shaft. Motor holes remain at (0,+44) and (0,−39) mm, with 7.5 mm printed clearance. Brake adapter slots retain 51 mm pitch and ±4 mm radial adjustment. Rotor plane remains 28 mm from the motor face. The brake adapter is separate metal hardware. Actual threads, adapter offsets and motor ports remain unverified.

## Brake mounting faces

The two printed tabs seat on the motor-facing side of the front A2 adapter. The cable lever sits beyond the outward side. The caliper straddles the disc. Open **See brake sections** in the viewer for sections through each interface. The model checks both tab contacts, both caliper ear contacts and interference between the adapter and caliper. These checks apply to an estimated reference for the purchased A2. Measure the real A2 with the brake assembled before accepting its radial and axial location.

## Alignment audit · 24 Nov 2026

User selected the front 160 mm A2 / CB-F160IS adapter. See `alignment-review.html`. The estimated rectangular pad corners overhang the rotor by 0.753 mm. Nominal axial clearances are 1.1 mm per side, not manufacturer setup values. Mount clearance checks do not verify pad alignment. Actual A2 hole-to-rotor transform and pad outline remain required. No guessed geometry correction applied.

## Evidence and limits

`manifest.json` records the connected-solid check, bed envelope, selected non-interference checks and 3 mm local brake/control allowances. These apply to the estimated CMD23 model. Actual brake fit remains unverified. No structural or thermal qualification is claimed.

The collar has a plain 12.4 mm bore and six plain disc holes on a 44 mm pitch circle. It has no working shaft clamp, key, thread or axial retention. It remains a reference, not a powered coupling. The open mount provides no rotor guard.

Next: check actual hardware fit, specify a functional shaft hub, then validate strength and hot duty before powered use.

## Rebuild

Python: numpy, trimesh, manifold3d; Pillow for previews. Run `python build.py`, `python render_preview.py`, then `python build.py` to pack images. Frozen `reference-inputs.json` and `brake_reference.py` preserve source geometry. Viewer uses the included offline Three.js bundle (0.170.0).

Previous two-piece variant: `../open-mount/index.html`. Enclosed variant: `../index.html`.
