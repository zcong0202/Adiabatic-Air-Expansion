# One-piece motor / brake mount · OPEN-08

Motor plate and brake support are one connected printed solid. No walls or cover. A transverse rib ties the brake tabs together. The tab roots have 5 mm fillets and the return-arm roots have 10 mm fillets. Rounded outer flanks reinforce the return arms. The full motor-facing underside shares one plane. The reinforcement sits on the brake side. Motor and brake attachment bolts remain.

- Mount: **210 × 120 × 74 mm**. File: `single-piece-mount-FIT-ONLY.stl`.
- Collar: separate `shaft-collar-REFERENCE.stl`. It rotates with the shaft and must not be joined to the stationary mount.
- Viewer: `index.html`. Mount only / full assembly / exploded views.

## Print and fit

Open `H2S-mount-fit.3mf` in Bambu Studio. Keep the saved orientation with both outer yokes on the bed. The rotor plane is vertical. Use the H2S 0.4 mm profile, generic PLA, a textured PEI plate and 0.2 mm layers. Supports are off. The 10 mm outer brim aids adhesion. The STL also ships in print orientation.

Bambu Studio estimated 3 h 28 min and 98.66 g. The STL is one closed solid. Local bridges close the rounded slot roofs. The slice contains zero support paths. See `support-free-check.json`. This is a static fit print. Physical fit, print quality and strength under load still need tests.

Motor estimates remain Ø108 × 48 mm body, Ø35 × 15 mm boss and Ø12 × 25 mm exposed shaft. The center opening accepts a nominal Ø42 mm circle beneath its print crown. With the estimated Ø35 mm boss centred, radial clearance is 3.5 mm. Motor holes remain at (0,+44) and (0,−39) mm, with adjustable slots. Brake adapter slots retain 51 mm pitch and ±4 mm radial adjustment. Rotor plane remains 28 mm from the motor face. The brake adapter is separate metal hardware. Actual threads, adapter offsets and motor ports remain unverified.

## Slot dimensions and hardware fit

All dimensions are nominal CAD dimensions in mm. The motor slots are 6.8 wide × 10.8 long at the estimated 83 mm pitch. Each slot has 4 mm of centre travel along the hole line. The design assumes a motor shank up to 6 mm, with 0.8 mm diametral printing allowance. Select screws that actually match the metal motor threads. Use flat metal washers that span the slot. Smaller shanks have greater lateral play.

The A2 slots are 6.6 wide × 14.6 long. Their axes run radially, at 51 mm transverse pitch. A nominal M6 screw has 0.6 mm diametral allowance and both screws can shift together ±4 mm. Each head pocket is 12.6 wide × 20.6 long × 7 deep. The remaining seating thickness is 10 mm. Compare the real head, washer and available thread depth with that stack. Printed clearance depends on the printer and material. These allowances do not establish the hardware threads or guarantee a fit.

For this prototype, the proposed acceptance band on each printed slot width is ±0.2 mm. Check 6.6–7.0 mm on the motor slot and 6.4–6.8 mm on the A2 slot. A 6.0 mm shank then has 0.6–1.0 mm and 0.4–0.8 mm total clearance, respectively. Check the head pocket at 12.4–12.8 mm for the reference head up to 12 mm diameter. These are inspection targets. Measure the narrowest width through the printed passage, then slide the real fastener through the full adjustment range.

Print `bolt-fit-coupon.stl` in its saved orientation. The H2S slice estimates 32 min and 7.51 g. The thin half copies the motor slot. The stepped half copies the A2 slot and head pocket. Check the loose screws, head seating, and travel before printing the mount. Confirm the motor thread separately on the metal part.

## Brake mounting faces

IMG_5282 shows the cable lever and both caliper mounting ears on the same side of the disc. The mount carries the printed tabs around the disc rim to that side. It replaces the earlier support-free mount. The ear axes sit at z = 38 mm and the modeled A2 seating face at z = 57 mm on the outward side of the z = 28 mm disc midplane. The two A2 slots are centred at x = 118 mm and y = ±25.5 mm relative to the shaft. These absolute positions are layout estimates. The photograph establishes orientation only. The caliper straddles the disc. Open **Photo and CAD sections** in the viewer for sections through each interface. The model checks both tab contacts, both caliper ear contacts and interference between the adapter and caliper. These checks apply to an estimated reference for the purchased A2. Measure the real A2 with the brake assembled before accepting its radial and axial location.

## Alignment audit · 24 Nov 2026

User selected the front 160 mm A2 / CB-F160IS adapter. See `alignment-review.html`. The estimated rectangular pad corners overhang the rotor by 0.753 mm. Nominal axial clearances are 1.1 mm per side, not manufacturer setup values. Mount clearance checks do not verify pad alignment. Actual A2 hole-to-rotor transform and pad outline remain required. The projected pad outline remains an estimate.

## Evidence and limits

`manifest.json` records the connected-solid check, bed envelope, selected non-interference checks and 3 mm local brake/control allowances. These apply to the estimated CMD23 model. Actual brake fit remains unverified. No structural or thermal qualification is claimed.

The collar has a plain 12.4 mm bore and six plain disc holes on a 44 mm pitch circle. It has no working shaft clamp, key, thread or axial retention. It remains a reference, not a powered coupling. The open mount provides no rotor guard.

Next: check actual hardware fit, specify a functional shaft hub, then validate strength and hot duty before powered use.

## Editable CAD

Open `motor-brake-mount.step` in a mechanical CAD editor. The STEP contains one boundary-representation solid. The editable feature source is `mount_cad.py`. Change the shank, diametral allowance, centre travel, head size and root radii in `Fit`. Run `python build.py` to regenerate the STEP, STL and assembly. Re-slice the exported STL after changing parameters.

## Rebuild

Python with CadQuery 2.8, numpy, trimesh, networkx, scipy and manifold3d; Pillow for previews. Run `python build.py`, `python render_preview.py`, then `python build.py` to pack images. Frozen `reference-inputs.json` and `brake_reference.py` preserve source geometry. Viewer uses the included offline Three.js bundle (0.170.0).

Previous two-piece variant: `../open-mount/index.html`. Enclosed variant: `../index.html`.
