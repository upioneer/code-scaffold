# Joint Retention, Fastening & Adhesion Reference

Geometric contact alone NEVER secures two manufactured parts. Two surfaces touching at `0.0 mm` (or resting inside a loose slot) will slip, rattle, creep, or fall apart immediately after printing. Every multi-part assembly MUST select and model a positive retention strategy at each mating interface before committing to a multi-hour print.

---

## 1. The Eight Engineered Retention Strategies

| ID | Strategy | Serviceable | Load Rating | Typical Clearance (FDM) | Min Wall / Boss | Hardware / Consumable |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `heat_set_inserts` | Heat-Set Brass Inserts + Machine Screws | Yes (100+ cycles) | Heavy | Top bore = `FASTENER_VAULT.md` table (M3: `4.4 mm`, 8 deg draft, `0.5 mm` lead-in chamfer) | `>= 1.6 mm` around M3 boss (`>= 40%` insert OD) | Knurled brass inserts + ISO 4762 SHCS |
| `captive_nut_bolts` | Captive Hex / Square Nut Pockets + Through Bolts | Yes (high cycle) | Heavy | Hex pocket flat-to-flat = nut AF + `0.20 mm`; through hole = normal fit (`+0.4 mm`) | `>= 2.0 mm` behind nut pocket | Standard hex/square nut + bolt |
| `self_tapping_plastic` | Self-Tapping Plastic / Thread-Forming Screws | Limited (2 to 5 cycles) | Medium | Pilot bore = screw OD x `0.85` (M3 plastite: `2.5 mm`) | `>= 2.0 x` screw OD | Thread-forming plastic screws |
| `snap_fit_cantilever` | Cantilever Snap-Fit Hooks & Catch Ledges | Yes (occasional) | Light to Medium | Hook clearance = `0.20 to 0.30 mm`; catch undercut = `0.8 to 1.4 mm`; beam length/thickness `>= 6:1` | Base fillet `>= 0.5 x` beam thickness | Zero hardware |
| `dovetail_taper_lock` | Wedged Dovetail / Taper Interlock + End Stop | Yes (slide-out) | Medium | Side flank clearance = `0.15 to 0.25 mm` per side; `1 to 2 deg` self-wedging taper | Cheek wall `>= 3.0 mm` | Optional pin or set screw stop |
| `bayonet_twist_lock` | Bayonet / Quarter-Turn Twist Lock | Yes (rapid) | Medium | Axial ramp clearance = `0.25 mm`; radial lug clearance = `0.30 mm`; detent bump = `0.4 mm` | Collar wall `>= 2.4 mm` | Zero hardware |
| `friction_press_fit` | Crush-Rib Press / Friction Fit | Semi-permanent | Light to Medium | Nominal hole = peg OD + `0.05 to 0.15 mm` with 3 to 4 crush ribs protruding `0.20 to 0.30 mm` | Housing wall `>= 2.5 mm` | Zero hardware (needs calibrated printer) |
| `adhesive_registered` | Keyed Adhesive Joint (Alignment Pins + Glue Channel) | Permanent | Medium to Heavy | Bondline glue gap = `0.10 to 0.20 mm`; alignment pin slip fit = `+0.25 mm` | Overlap flange `>= 8 mm` | Material-matched adhesive (see matrix below) |

---

## 2. Print Orientation & Anisotropy Rules

* **Never print cantilever snap beams upright along Z:** Layer lines sit perpendicular to bending tension and snap cleanly on the first deflection cycle. Always orient snap arms flat in XY (or angled 45 degrees with gussets).
* **Crush ribs beat bare interference cylinders:** Bare press-fit holes crack along layer lines or vary wildly across filament brands. Add 3 or 4 narrow longitudinal crush ribs that deform plastically during insertion without splitting the outer boss.
* **Captive nut printability:** Use teardrop tops or a `0.2 mm` sacrificial bridge layer inside blind horizontal nut traps so internal overhangs print cleanly without supports.
* **Heat-set insert bottom well:** Always leave at least `1.0 mm` clear bore depth beneath the insert so excess molten polymer and the screw tip do not jack the insert back out.
* **Threaded holes in printed plastic:** Avoid tiny direct-printed threads below M8 unless using `heat_set_inserts` or `captive_nut_bolts`. Printed small threads strip quickly and creep under preload.

---

## 3. Adhesive Compatibility Matrix

Surface prep rule: scuff mating faces with 180 to 220 grit sandpaper and degrease with isopropyl alcohol before bonding. Always add mechanical registration keys (pins, steps, or rabbets) so parts cannot slide while curing.

| Material | Best Adhesive | Good Alternative | Avoid / Caveats |
| :--- | :--- | :--- | :--- |
| **PLA / PLA+** | Medium CA (superglue) + activator | 2-part epoxy (structural) | Solvent welds weakly; brittle under shock without fillets or pin shear keys |
| **PETG** | 2-part urethane / toughened epoxy | Thick CA + primer (scuffed) | Standard thin CA forms brittle bonds that pop off smooth PETG |
| **ABS / ASA** | Acetone slurry / solvent cement | Medium CA or 2-part epoxy | Solvent welding requires good ventilation; test seam gap (`<= 0.1 mm`) |
| **PA12 / PA12-CF (Nylon)** | Mechanical fasteners strongly preferred | Specialty polyolefin primer + toughened epoxy | Low surface energy: CA and standard epoxies peel off under light load |
| **Baltic Birch Plywood** | PVA wood glue (tight clamp) | 2-part epoxy or construction adhesive | Needs clamping pressure and mechanical alignment (dowels, tenons, or tabs) |

---

## 4. Mandatory Agent Decision Gate (Before Multi-Hour Prints)

Before finalizing CAD code or exporting print files for ANY multi-part model, the agent MUST:

1. **Identify every mating interface:** Pull-apart axis, shear load, vibration, material, print orientation, and whether the user needs to disassemble it later.
2. **Present 3 to 5 viable securing options** tailored to the actual joint (never dump a generic textbook list with no judgment).
3. **Highlight ONE Best Recommendation** explaining why it wins for this part's material, load, and serviceability.
4. **State explicit caveats & failure modes** for each option (layer-line snap risk, polymer creep, boss splitting, glue incompatibility, required hardware, disassembly limits).
5. **Wait for the user's choice** before generating the retention bosses, pockets, ribs, hooks, or glue channels.
6. **Offer a Fit Test Coupon before multi-hour prints:** For press fits, snap fits, dovetails, bayonets, or insert bores, emit a tiny test block (~10 to 15 min print) matching the exact clearances and orientation so the user verifies secure locking before committing spool and time.

---

## 5. Day-0 Dynamic Fit, PETG Clearance Defaults & Banned Anti-Patterns

Nominal `0.000 mm^3` collision checks pass `0.10 mm` pinched gaps that jam on real printers. Verify every joint with `scripts/joint_audit.py`:

* **PETG Defaults (`0.4 mm` nozzle, `300 to 420 mm` beds):** `0.40 to 0.50 mm/side` perpendicular for blind/drop-in dovetails and large interlocking bars; `0.25 to 0.35 mm/side` for small precision sliding bars/clips; `0.45 to 0.65 mm` for blind socket end clearances.
* **4-Part Dynamic Joint Audit:** (1) `>= 6` stations at both mid-body height and leading bottom bevel rim (`bottom_bevel_clearance >= mid_body_clearance`); (2) lateral + longitudinal wiggle envelope (`+/- 85 to 90%` of clearance, `0.000 mm^3` overlap); (3) full physical insertion-path sweep; (4) pullout-lock bite test (`+3 to +5 mm` along failure axis, positive interlock volume).
* **Banned Geometry Anti-Patterns:**
  * NEVER use `Manifold.hull()` on concave profiles (dovetails, hourglass tie bars, T-slots, notched bars) for bottom lead-in bevels: use exact inward 2D vertex-miter offsets (`0.60 to 0.80 mm x 45 deg`) asserting `ov_gt50_cm2 == 0.00`.
  * NEVER evaluate dovetail tip chamfer shoulder width at full `tenon_depth`: evaluate strictly at `tenon_depth - cham`.
  * NEVER use stair-stepped Z layers for `> 0.40 mm` chamfers: always generate true `45 deg` sloped faces.
* **Stiffness & Zero "Mystery Friction":** Split assemblies with `>= 0.25 mm` radial slip fit require explicit positive retention or specified gap-filling adhesive (e.g., 2-part epoxy for PETG with wire-bore masking). Prefer rigid captive cross-bars (hard stop head + split-tip detent barb + `< 1.5%` low-strain integrated leaf-spring pads) over squeezed friction clips, and bridge cable cutouts behind slots with continuous `45 deg` ramped stiffening beams.
* **SHA-256 Retrofit Immutability Guard:** When editing companion parts after main bodies are printed, freeze all shared socket parameters and run `joint_audit.py hash-lock` before edits and `hash-verify` after.
