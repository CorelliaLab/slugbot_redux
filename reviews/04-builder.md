# The Builder — Review of "Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold"

**Reviewer:** The Builder (industry robotics engineer: drivetrains, firmware, sensors, batteries, manufacturing, field reliability)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

## Summary
The repo proposes a swarm of small robots that sense each other only through a bumper ring and reproduce the slime-mold life cycle: forage, gather, crawl as a slug, "grow", scatter. It ships three browser sims, a sweep harness, and a hardware starting point (`hardware/DESIGN.md`, `hardware/bom.csv`). That design is a 200 mm mecanum robot on an ESP32-S3 with an 8-sector Velostat skin, about $118 a unit, built from breakout boards on protoboard. A $115 overhead camera "oracle" fills in for the senses touch can't give yet. A $40-per-robot add-on (IMU, two mics, buzzer) drops the camera from the control loop. I judged the hardware as a build package: will ten of these drive, feel each other, talk, and survive a day of demos? Mostly yes for a single bench unit and the camera MVP. The touch skin and the "who am I touching?" problem are not retired, and the sim assumes both away.

## Strengths
- **The BOM math is right.** I summed `bom.csv` per variant: core $118.31, shared $115.00, decentralized add-on $39.76. That gives 10 × 118.31 + 115 = $1,298.10, which matches "about $1,300" (`DESIGN.md:3`, paper Sec. 7), and $158.07 per decentralized unit matches `DESIGN.md:143`. Every qty × unit = line row checks out. Prices are dated (`DESIGN.md:5`) and estimates are flagged. That's better than most BOMs I get from startups.
- **The pin map was done by someone who has been bitten before.** It avoids the strapping pins, USB pins and octal-PSRAM pins, puts the touch mux on ADC1 because ADC2 is unreliable with the radio on, and warns about 3.3 V data into the NeoPixel (`DESIGN.md:90–97`). Four quadrature encoders fit the S3's four pulse-counter units exactly.
- **The drive numbers hold up.** 300 rpm × π × 48 mm = 0.754 m/s (`DESIGN.md:15`). N20 stall at about 0.42 A is far inside the DRV8833's per-channel rating. A 7.4–8.4 V bus with PWM capped at 80% gives about 6.7 V peak on 6 V motors, which is acceptable.
- **The firmware architecture is right.** One pure behavior core compiled into both firmware and a desktop harness (`DESIGN.md:101`), a 300 ms comms watchdog, and stops on low battery and over-force (`DESIGN.md:112`).
- **The build plan is staged sensibly** (`DESIGN.md:159–164`): one robot on the bench, measure, update the sim, then 3, then 10. The risks table names the real problems (mecanum slip, Velostat drift, sector seams).
- **The camera-MVP-first strategy is smart.** It separates "can the robots physically do this" from "can they work out where they are". That is how you de-risk a product.

## Weaknesses

1. **[critical] The sim assumes each robot knows exactly who it's touching. Hardware has no way to do that yet.** In `sims/v3-decentralized.html:215–216`, a contact pushes the true neighbor index `j` into `a.nb`. Gossip (`:224`) then only drops messages at rate `loss`. No message is ever attributed to the wrong neighbor. The recommended hardware channel is "radio + contact pairing", matched on contact timing (`DESIGN.md:133,137`). That approach works for *events*, but in a packed blob most contacts are *persistent*: interior robots brake and hold (AGENTS.md rule 1), so no fresh onset exists to pair on. Contact onset through 5–10 mm of foam, a 200 Hz scan and a baseline-tracking filter will also jitter by tens of ms, while several neighbors touch at once. Wrong edges in the contact graph corrupt every map built on top of it, and Fig. 5 / Sec. 6 never test that. This is the core risk of the decentralized story, and it's listed only as "Watch for: ambiguity" in a table.

2. **[major] The touch skin in the sim is not the touch skin in the BOM.** The sim's compliant margin is `skin: 0.35` r (`sims/v3-decentralized.html:102`, `v1:88`), which is 35 mm on a 100 mm-radius robot, and its contact force is a clean geometric ramp (`v3:214`) with no noise, threshold or drift. The hardware foam is 5–10 mm (`DESIGN.md:28`), or 0.05–0.1 r. That is below the slider minimum of 0.1 (`v1:109`). `DESIGN.md:28` calls the foam "the sim's compliant skin margin", so the doc itself claims a match that the numbers don't show. I ran v1's slug at the tail-lag default with a thinner skin, 2 seeds each (`/tmp/scratch-builder/skin.mjs`). Slug speed as a fraction of v went 0.12 (skin 0.35) → 0.17 (0.1) → 0.22 (0.05), and no robots were lost. So the rules seem to survive a realistic skin, which is good news. Still, the docs claim a correspondence that the default parameters don't have, and no run has injected sensor noise or false contacts.

3. **[major] The Velostat sandwich is the weakest physical link.** Per robot, it's 8 hand-made strips, about 75 × 20 mm, with copper tape, behind foam and an outer shell (`DESIGN.md:22–31`). Issues from experience:
   - **Low signal.** A 300–400 g robot (my estimate; no mass is given anywhere) pushing through mecanum rollers makes contact forces of maybe 1–3 N. Spread over 15 cm² behind foam, that's about 1 kPa, at the bottom of Velostat's useful range, where drift and hysteresis dominate.
   - **Preload.** The shell's tension and the curved wall press on the sandwich at rest. The baseline then varies per sector and per robot, and the fixed 10 kΩ divider (`:31`) may sit near the rail.
   - **Wear.** Copper tape peels and solder joints to the tape crack after a few thousand bumps. Velostat creeps.
   - **Geometry doesn't close.** A 200 mm outer bumper minus 2 × (5–10 mm foam + shell) leaves the wall at about 170–180 mm diameter, roughly 535–565 mm around. Eight 75 mm strips need 600 mm. The strips overlap, and the risk table's "overlap sector edges slightly" (`:153`) would short adjacent sectors' electrodes unless they are insulated.
   Nothing here is fatal for one bench unit. It's a big problem for ten units that must read the same.

4. **[major] Battery safety and charging logistics won't pass a public demo.** The design uses unprotected packs, a firmware cutoff only, and one shared balance charger (`DESIGN.md:62,155`; `bom.csv:22`). Robots that ram each other all day are exactly where you want a protection board, and a firmware cutoff does nothing for a short. One charger at about 1 h a pack means about 10 h to recharge the swarm for a 1.5 h run. Please verify that the SparkFun 7.4 V 1000 mAh pack (`bom.csv:11`) actually has a balance lead. I couldn't check offline, but I recall SparkFun's 2-cell Li-ion packs shipping with a 2-pin JST and a built-in protection circuit. If so, the doc is wrong in either direction: either the pack is protected (good, and the text should say so) or there's no balance lead and the specified charger won't balance it.

5. **[major] The decentralized pin change breaks position hold.** Freeing pins for I²S by going to single-channel encoders (`DESIGN.md:141`) removes direction sensing. The design's main mitigation for being shoved is "encoder position hold" (`:151`), and a single-channel encoder can't tell which way it's being back-driven, which is exactly the case when you're shoved. Find another route: an I²C GPIO expander for the mux select lines frees 4 pins, or move the mux select to a 74HC595.

6. **[major] The ArUco tag is probably too small for the camera.** The tag sits "in the center" of a 37 mm 12-LED ring (`DESIGN.md:72`), so the usable area is under about 23 mm. The 10-robot sim arena is 38 × 24 r, about 3.8 × 2.4 m (I measured `AW`/`AH` via the harness). Seen through a 1080p wide-angle webcam, that's about 2 mm per pixel, so the tag is about 10 px across. A 4×4 ArUco needs 6 cells across, so that's under 2 px per cell. Detection will drop out and yaw will be noisy, and yaw is the heading-hold input in the camera MVP. Use a 60–80 mm tag on the cap and put the LEDs around it or beside it.

7. **[minor] The IMU pin is contradicted by its own note.** IMU SCL is on GPIO 48 (`DESIGN.md:88`), but `:93` says the onboard RGB LED may be on 48 and to "keep the IMU off it". Pick 38/47, or say which board revision you assume.

8. **[minor] Power-budget bookkeeping.** The 90% buck efficiency is applied to the motors (`DESIGN.md:58`), but the motors run straight off the pack (`:60`). "18 mA per LED at full brightness" (`:57`) is one color channel; white is about 3× that. The net result, about 1.5 h, is plausible for gentle driving. Pushing contacts runs motors toward stall (0.42 A each, about 10 W for four), so heavy-contact runtime could be closer to 45 min. Nobody has measured it.

9. **[minor] The 10-robot build is below the swarm sizes the paper studies.** `cycle_vs_n.json` starts at N=20. I ran v3 at N=10/15/20 (3 seeds each, `/tmp/scratch-builder/n10.mjs`). Every run completed the cycle (N=10 finished at 40–63 s of sim time, max slug fraction 0.70–0.90), and the N=20 seeds 11/22 reproduced the committed JSON exactly. So the plan works in sim at 10. But a 10-robot "slug" has one or two interior robots, which makes the teardrop visually weak. The money shot needs 20–30 units, and that changes the build-cost math (see below).

10. **[minor] Sound and EMI.** No snubber caps on the N20s, and two MEMS mics about 100 mm from four brushed motors and rattling mecanum rollers (`DESIGN.md:139`). Expect to stop and listen. Put 100 nF across each motor and run the click detector only while the wheels are still.

## Requests for the next version
1. Add a "misidentified contact" rate to v3 gossip (assign a wrong ID to a fraction of edges, not just drop them) and sweep it next to `loss` in Fig. 5. State the pairing error rate the hardware must hit. (W1)
2. Bench-test radio pairing on **persistent** contacts. Better: add an active handshake. Each robot modulates its own push in a short ID-coded "wiggle" (or its LED/IR), and neighbors correlate it on the matching sector. That keeps it touch-only, which is on-theme. (W1)
3. Set the sim's default `skin` to the hardware foam thickness (or change the foam), lower the slider minimum, and add per-sector noise, threshold and drift to the contact model. Then rerun Figs. 2 and 5. (W2)
4. Build one bumper sector and publish a force-vs-ADC curve plus a 1,000-bump drift log before cloning it ten times. Keep a plan B in the BOM (W3; see "Will it fly?").
5. Specify protected packs or a $1–2 2S BMS per robot, and charge in the robot through a dock or pogo pins. Fix the pack/charger mismatch. (W4)
6. Keep quadrature encoders in the decentralized variant (I/O expander). (W5)
7. Resize the tag and check the camera's pixels per tag for the arena size. (W6)
8. Fix GPIO 48 and the power table. Give a target robot mass. (W7, W8)

## Questions for the authors
- What is the target robot mass, and the actual push force a crawler can apply through the rollers? Everything about touch sensitivity hangs on that number.
- Is the 0–1 force value actually used by the rules, or only contact/no-contact per sector? If the latter, the skin can be much simpler (see below).
- For radio pairing in a jammed blob: what fresh event do interior robots pair on?
- Is the BNO085's world-aligned heading meant to come from the magnetometer (unreliable indoors near motors and rebar) or the gyro (drifts per robot)? The map builder needs a common "north" for all robots (`DESIGN.md:127`).

## Will it fly?
Component by component, for a 10-unit build:

| Item | Verdict | Notes |
| --- | --- | --- |
| BOM totals | **Flies** | Arithmetic verified (above). Add 15–25% for shipping, tax, spares and the motors you'll burn. Real cash is about $1,500–1,700 for ten. Labor is the hidden cost: 8 hand-made Velostat sectors, 4 encoder harnesses and about 40 protoboard joints per robot is 4–6 h a unit, so a week for ten. |
| ESP32-S3 DevKitC + pin map | **Flies, with fixes** | Clean except GPIO 48 (W7) and the single-channel encoder swap (W5). LEDC has 8 channels and the motors use all 8 if every IN pin gets PWM. Put motors on MCPWM so the buzzer has a channel. |
| N20 + 48 mm mecanum + DRV8833 | **Flies** | Ratings match. Mecanum on hard floors only, as stated. Mecanum hubs on 3 mm N20 D-shafts loosen; use set-screw or epoxied adapters, not a press fit. Note on "braked robots slide": with all four motors actually holding (brake mode, 50:1 gearbox), a mecanum base resists translation better than the doc suggests. Creep comes from roller play and floor slip. Measure it; don't assume it. |
| Velostat skin | **Shaky** | W3. For the demo, the most reliable cheap alternative is a *floating rigid bumper* on springs with 8 microswitches or slotted optical interrupters (Roomba-style: binary per sector, effectively zero drift, about $3 a robot). If you need force magnitude, mount the rigid ring on 3–4 small load cells or use Hall sensors + magnets on a compliant mount. Either way the sensors sit off the wear surface. Velostat stays a fine research option, but not plan A for ten identical units. |
| Mux + ADC readout | **Flies** | 9 channels at 200 Hz is trivial. Add a 100 nF cap at SIG and a few µs of settle time after each mux switch; the 25 kΩ battery-divider source impedance needs it. |
| Power | **Flies electrically, fails operationally** | 1.5 h is plausible on paper, but unprotected packs plus one charger is a safety and logistics problem (W4). The Mini360 is fine for this load, though its real continuous rating is well below the "3A" on the label. |
| Camera oracle + ESP-NOW | **Flies, after the tag fix** | 160 B per frame at 30 Hz is nothing. ESP-NOW broadcast has no ACK; the 300 ms watchdog covers it. The tag size is the problem (W6). |
| Decentralized gossip | **Flies at 10, not at 100** | Entries are 10–20 B, so the full table is about 2 KB at 100 robots (`DESIGN.md:127`). Full-table exchange at 5 Hz across 100 robots is about 1 MB/s of shared 2.4 GHz air. ESP-NOW's default rate won't carry that; send deltas only. IR per sector (`:134`) with TSOP-style receivers gives a few hundred bytes/s at best and works only with deltas. |
| Contact pairing | **Unproven** | W1. This is *the* risk. |
| Mics + buzzer | **Probably flies** | A 200 mm baseline gives about 0.58 ms max TDOA, about 28 samples at 48 kHz: enough. Stop-and-listen and motor caps are needed (W10). |
| Mechanical | **Flies** | Track width math is plausible. Bumpers at 40–70 mm on every unit so bumpers meet bumpers is the right call. Sector strips don't fit the wall circumference (W3). The top deck lifts off on JSTs, which is good for service. |

**Bottom line:** one bench robot and a 3–10 robot camera-MVP demo are buildable from this doc in a few weeks by a competent hobbyist. The decentralized version is a research project gated on contact identification.

## Where this could make money or make noise
Ranked by how close it is:

1. **Museum, science-center and art installation (closest).** Twenty to thirty glowing pucks that clump, crawl as a slug and scatter is a crowd-pleaser, and touch-only means visitors can safely shove them and become part of the swarm. *Missing:* a robust bumper (switch-based), protected batteries with auto-docking for unattended operation, 20+ units, enclosed shells, and a fault mode where a dead robot gets treated as an obstacle.
2. **Education kit (swarm robotics / emergent behavior / biology crossover).** At $118 it lands in the same price band as existing classroom robots, and the browser sims are already the curriculum. *Missing:* a $5 custom PCB to replace the protoboard (assembly drops from hours to minutes), a snap-fit chassis, a block-coding layer over the behavior core, and lesson plans.
3. **Research platform for dense-contact swarms.** Most lab swarm platforms avoid contact; this one is built around it. *Missing:* measured skin characteristics, the C++ behavior core with a sim-in-the-loop test, and a published repeatability dataset (same seed, same start, ten runs).
4. **Industrial: cooperative pushing and dense-packing logistics** (many small units moving a pile or bulk goods as a blob, or squeezing through clutter where line-of-sight sensing fails), plus spill/leak search per AGENTS.md Q8. *Missing:* almost everything: payload, a real-world sensor for the "food" gradient (`DESIGN.md:124` admits it's open), floors that aren't melamine. Treat this as a pitch slide, not a roadmap.

## Small additions with big payoff
The shortest path to a demo that wins over industry people:
1. **One robot, one video, one plot.** Drive it into a wall on each sector and show eight clean, repeatable contact traces, plus a 1,000-bump drift log. That single plot answers the first question every hardware person will ask.
2. **Three robots doing interior-hold plus edge-crawl under the camera oracle,** filmed overhead with the sim playing side by side. Sim-to-real agreement on one behavior beats a paper full of sweeps.
3. **Switch-bumper fallback in the BOM** (about $3 a unit), so the demo doesn't depend on Velostat calibration.
4. **A $5 two-layer carrier PCB** (DevKit socket, drivers, mux, buck, JSTs, BMS). It turns a weekend of soldering per unit into 20 minutes, and it's what makes "20 units" believable.
5. **A pairing-error sweep in v3** (Request 1). It tells you whether the cheap radio route is good enough before anyone builds IR rings.
6. **A charging dock or pogo-pin pad** where sporulation sends robots home. It fits the life-cycle story and fixes the logistics.

## Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 3 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | n/a |
| Practicality / buildability | 3 |
