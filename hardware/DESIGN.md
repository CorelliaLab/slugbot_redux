# Slugbot MVP: system design (v2)

A first build of mecanum-drive robots. Parts cost about **$121 per robot in the camera-assisted build** and about **$164 in the decentralized build** (see `bom.csv`; shared gear is extra). Touch sensing is real from day one. In the **camera-assisted build**, an overhead camera stands in for the senses that touch can't provide yet. The **decentralized build** (end of this file) takes the camera out of the control loop and matches the sensing contract of `sims/v4-relay-cycle.html`.

Prices were checked on Nov 28, 2026. Rows marked ≈ are estimates. See `bom.csv` for the sortable version.

**What changed since v1.** The v1 self-review (`reviews/v1/`) found errors in this document. They are fixed here: the GPIO 48 conflict, the mux supply, single-channel encoders breaking position hold, the power budget, the battery protection, the ArUco tag size, the Velostat strip geometry, motor noise, and an unscripted claim about the sim. Each fix is listed in `reviews/RESPONSE.md`.

## Unit architecture

![One robot's architecture](img/architecture.png)

Everything hangs off one ESP32-S3: power and drive on the left, sensing and display on the right, the shared camera rig below. *The diagram is from v1. It still shows the mux select lines on GPIO 4–7; v2 moves them to an I²C expander (see Wiring).*

## Drive

- Four 6 V, 50:1 N20 gearmotors (300 rpm, magnetic quadrature encoders) on 48 mm mecanum wheels, driven by two DRV8833 dual H-bridges from the 7.4 V pack. Top speed is about 0.75 m/s. The sim's wheel speed is 1.6 r/s, which is 160 mm/s for a 100 mm-radius robot, so the motors have about 4.7× headroom. Slugs in the sim move at 10–25% of wheel speed (paper, Sec. 4 and Table 1).
- **Hold heading, translate only.** Each robot holds a fixed yaw, so its 8 touch sectors stay world-aligned. Turning is allowed only to resolve sound direction (decentralized build).
- **Braked robots slide sideways.** Mecanum rollers spin freely, so a stopped robot resists pushes poorly in some directions. This is the sim's "braked pushability". Measure it on the bench (build plan step 1) and feed it back.
- **Floor:** hard and smooth (sealed concrete, vinyl, melamine). Carpet will not work.

## Touch skin

Eight 45° pressure sectors around a ~200 mm bumper ring, each a DIY Velostat sandwich. From the inside out:

1. Rigid printed ring (the chassis wall, about 176 mm across, so about 550 mm around)
2. Copper foil tape electrode
3. Velostat strip, **about 60 × 20 mm** (eight 60 mm strips plus 7–8 mm insulated gaps fit the 550 mm wall; v1's 75 mm strips did not)
4. Second copper tape electrode
5. 5–10 mm open-cell foam (the sim's compliant "skin")
6. Thin printed or fabric outer shell

The v2 sim uses a skin of **0.08 r** (8 mm on a 100 mm-radius robot), which matches this foam. v1's sims used 0.35 r (35 mm). The paper reports both: a thin skin keeps the slug and costs some elongation.

**Readout:** each sector is a voltage divider with a fixed resistor (start at 10 kΩ) into one channel of a CD74HC4067 mux, read by one ADC1 pin at 200 Hz. The **mux and dividers run from 3V3**, because the ESP32-S3 ADC tops out near 3.1 V. Spare mux channels read battery voltage.

**Calibration:** record a no-contact baseline at startup and track it slowly while idle. Declare contact above a threshold with hysteresis; report force as 0–1, the same scale as the sim (`tthr` and `tnoise` in v4).

**Seams:** leave insulated gaps between strips, never overlaps (overlapping electrodes short adjacent sectors). A contact on a seam splits between two sectors; the sim already rounds a contact to the nearest sector.

**Fallback:** if Velostat calibration stalls the build, eight microswitches behind the foam (about $3 a robot, in `bom.csv`) give binary touch per sector. The rules only need "touched or not" plus a rough force.

## Global sensing (camera-assisted build only)

An overhead camera and laptop track a printed ArUco tag on each robot at 30 Hz and send one ESP-NOW broadcast per frame through a USB-tethered ESP32 gateway (about 16 bytes per robot, 10 robots per 250-byte packet):

| Field | Used for |
| --- | --- |
| Yaw error | Heading hold |
| Direction and distance to the COM | Cohesion, leash, contact target |
| Target direction | Slug crawl direction, front detection |
| Food and signal flags | Feed, aggregate |
| Swarm mode | LED color, behavior switch |

**Tag size.** Use a **60–80 mm** 4×4 ArUco tag on the cap. At 2 mm per pixel (a 1080p wide-angle webcam over a 3.8 × 2.4 m arena) that is 30–40 px across, enough for stable detection and yaw. v1 put a tag under 23 mm inside the LED ring, which is about 10 px and too small. Mount the LED ring under the tag's edge or swap it for a short LED strip around the cap rim.

Food and the dispersal site are virtual: click the laptop's camera view to place them.

## Power

A 2S 1000 mAh pack (7.4 Wh).

| Load | Estimate | Basis |
| --- | --- | --- |
| 4 × N20 motors, light driving | 3.6 W | ~150 mA each at 6 V, straight from the pack (no buck) |
| 4 × N20 motors, pushing in a slug | up to ~8 W | toward 0.3–0.4 A each near stall |
| ESP32-S3 with ESP-NOW | 0.5 W | ~100 mA at 5 V, through the buck |
| 12-LED ring at 30% | ~1.1 W | ~60 mA per LED at full white (3 channels × 20 mA), through the buck |
| **Total, light driving** | **~5.4 W** | 3.6 W + (0.5 + 1.1) W / 0.9 buck efficiency |

That is **about 1.4 h of light driving and roughly 50 minutes when the robot spends its time pushing**. Neither number has been measured.

- **7.4 V raw** to both DRV8833s (2.7–10.8 V). Cap PWM at ~80% for the 6 V motors.
- **5 V** from a Mini360 buck to the ESP32 5V pin and the LED ring. The mux and dividers take 3V3 from the DevKit.
- **Battery protection is required.** Robots ram each other all day, and a firmware cutoff does nothing for a short. Before ordering, check the pack's datasheet: use a pack with a built-in protection circuit, or add a 2S protection board (≈ $1, in `bom.csv`). Keep the firmware cutoff at 3.5 V per cell as a second layer, and a switch in series with the pack.
- **Charging.** If the pack has a balance lead, use a 2S balance charger; if it only has a 2-pin JST, use a charger meant for protected 2S packs. One charger at about 1 h per pack takes about 10 h for ten robots, so plan one charger per three or four robots, or swap packs.

## Mechanical layout

![Mechanical layout](img/mechanical.png)

About 200 mm across: two encoder N20s back to back plus two 24.5 mm wheels need ~135 mm of track, and the bumper must enclose the wheel corners.

1. **Lower deck (z ≈ 52 mm):** motors hang below on printed clamps at axle height; battery on top; the plate rim carries the ring wall behind the bumper.
2. **Upper deck (z ≈ 75 mm):** ESP32-S3-DevKitC-1 plus one protoboard (drivers, mux, expander, buck, divider resistors).
3. **Cap (z ≈ 100 mm):** the 60–80 mm ArUco tag, with the LED ring or strip around it.

The bumper band sits 40–70 mm above the floor on every robot, so bumpers meet bumpers, never wheels. Worm-gear N20s could roughly halve the track width at lower top speed.

## Wiring (no custom PCB)

![Wiring](img/wiring.png)

*Diagram from v1; the table below is current.* One pin plan serves both builds. The mux select lines move to an MCP23008 I²C expander, which keeps all four encoders in quadrature (needed for position hold when shoved) and frees pins for the microphones.

| Function | GPIO |
| --- | --- |
| Driver A IN1–4 (FL, FR) | 8, 9, 10, 11 |
| Driver B IN1–4 (RL, RR) | 12, 13, 14, 15 |
| Encoders FL, FR, RL, RR (A/B, quadrature) | 16/17, 18/21, 39/40, 41/42 |
| I²C SDA/SCL (IMU + MCP23008 mux select) | 4, 5 |
| Mux SIG (ADC1) | 1 |
| LED ring DIN (via 330 Ω) | 2 |
| I²S BCLK, WS, SD (two INMP441, decentralized) | 6, 7, 47 |
| Buzzer (decentralized) | 38 or 48, whichever is **not** the RGB LED on your board |
| Light sensors and floor sensor (decentralized) | mux channels C9–C13 (no extra pins) |

Notes:
- The DevKitC-1's onboard RGB LED is on **GPIO 48 on v1.0 boards and GPIO 38 on v1.1 boards**. Nothing else in this plan uses 38 or 48, so the buzzer takes the free one.
- Avoid strapping pins 0, 3, 45, 46; USB 19/20; 35–37 (PSRAM on R8 boards); 43/44 (console).
- The touch mux must be on ADC1 (GPIO 1–10): ADC2 is unreliable while the radio runs.
- The four light-sensor phototransistors and the floor reflectance sensor read through spare mux channels (C9–C13), so they need no extra pins. Battery sense: 100 kΩ / 33 kΩ from the 7.4 V bus to mux C8 (~2.1 V at 8.4 V).
- If the LED ring flickers on 3.3 V data, add a 74AHCT125.
- **Motor noise:** solder 100 nF across each motor's terminals. Run click detection while the wheels are stopped or slow; the sim's relay only needs a robot to listen between moves.
- Common grounds; 470 µF across the bus at the drivers. Switch the battery off before plugging in USB unless your board blocks back-feed.
- JST plugs on the bumper harness and each motor so the upper deck lifts off.

## Firmware

FreeRTOS (ESP-IDF or Arduino) around one pure **behavior core**: a C++ port of `makeBrain()` from `sims/v4-relay-cycle.html`, with the same observation in and the same action out. The sim's sensing contract is the firmware's input struct, so the contract test's recorded observations can be replayed against the C++ core.

| Task | Rate | Job |
| --- | --- | --- |
| Motor control | 1 kHz | Encoder counts (pulse counters), wheel PID, mecanum mixing, odometry |
| Touch scan | 200 Hz | Step mux, read ADC, baseline, 0–1 force per sector |
| Behavior | 50 Hz | Behavior core and swarm-stage state machine |
| Yaw hold | 50 Hz | Heading error → yaw-rate command |
| Comms | 5–30 Hz | Touch gossip (decentralized) or oracle frame in (camera-assisted), telemetry out |
| LEDs | 30 Hz | Mode color and culmination fade |

Safety: motors stop after 300 ms without a behavior update, on low battery, or on an over-force reading.

## Alternative: decentralized control

Robots build their own maps from touch-only messages and aggregate by relaying click pulses; the camera only logs ground truth. This is the sensing contract of `sims/v4-relay-cycle.html`.

| Function | Camera-assisted | Decentralized |
| --- | --- | --- |
| COM direction, blob size | Camera | Each robot's own map, from neighbors' contact lists |
| Aggregation signal | Camera flags | Hunger timer; excitable click relay with a refractory period |
| Stage changes | Laptop | Rumor: the stage rides in each robot's contact list; slug onset when a robot's own map stops growing |
| Heading | Camera yaw | IMU (BNO085), required |
| Target (dispersal site) | Camera | Light: four phototransistors at 90° on the cap give direction and intensity of a lamp |
| Food | Camera | Floor patches read by a downward reflectance sensor; "smell" is application-dependent and an open question |
| Own motion | Encoders | Encoders (quadrature), integrated as odometry |
| Camera | Required | Optional, ground truth only |

**Gossip:** each robot's entry is its ID, the IDs touching each sector with compass bearings, its stage and an at-site flag, with a rising version number (6 + 3 bytes per link in the sim's byte count). At the default 5 Hz a robot offers every fresh entry it holds to every robot it touches. The sweep measures what that costs (`experiments/results/maps_vs_comms.json`, field `bytesPerRobotPerS`; the paper quotes the figure). That is well within ESP-NOW's throughput but not within IR at 38 kHz carrier rates, so an IR channel would need to send only changed entries.

**Touch-only messaging options:**

| Channel | How | Hardware | Watch for |
| --- | --- | --- | --- |
| Radio + contact pairing | ESP-NOW "I felt contact on sector k at time t"; the robot that felt a matching contact accepts | None | Misidentified contacts when several start at once; timing jitter |
| Active handshake | Each robot "wiggles" or blinks an ID code; the neighbor correlates it on the matching sector | None (motors or LED) | Slow; needs a short pause |
| IR per sector | LED + receiver behind each sector | ≈ $8–15 for 8 pairs; likely a helper MCU | Bandwidth; crosstalk |
| Electrical contacts | Copper pads form a serial link when bumpers press | Pads, wiring | Wear, misalignment |

**The number the hardware must hit is the pairing error.** The v2 sim assigns a wrong ID to a set fraction of reported contacts and measures map quality (`pairerr` axis in `maps_vs_comms.json`; Fig. 4 of the paper). Bench-test radio pairing on persistent contacts first and compare the measured error rate with that figure. If it is too high, add the active handshake.

**Sound:** two INMP441 I²S mics (left/right), one piezo buzzer. Band-pass, time first arrival, compare left/right for direction. With no earlier bearing, turn 45° and use the next pulse to pick front or back. After each click, a refractory pause.

**Extra parts per robot** (see `bom.csv`): BNO085 ($29.50), 2 × INMP441 ($9.60), buzzer ($0.66), four phototransistors and a floor reflectance sensor (≈ $3), bringing a robot to about **$164**.

**What the v4 sim says.** All numbers come from `node experiments/run_sweeps.mjs maps` and `cycle`, plotted by `experiments/plot.py`; the paper (Secs. 6–7, Fig. 4–6) quotes them with seeds and confidence intervals. In short: message rate is the budget that matters, the knee follows the hop-count law of Sec. 6.3, and the pairing error is the named open risk. v1's sentence here about "4–5 robot-widths" had no script behind it and is gone.

## Risks

| Risk | Mitigation |
| --- | --- |
| Mecanum slip under contact | Quadrature encoder position hold; low speeds; measure pushability |
| Velostat drift and hysteresis | Running baseline, hysteresis thresholds, bench tests first; microswitch fallback |
| Contact at sector seams | Insulated gaps; the sim rounds to the nearest sector |
| Misidentified contacts | Measure pairing error; active handshake if it's too high |
| 6 V motors on 7.4 V | Cap PWM at ~80% |
| LiPo damage in collisions | Protected packs or a 2S protection board, plus firmware cutoff |
| Motor noise in the microphones | 100 nF snubbers; listen while stopped |

## Build plan

1. One robot on the bench: drive, encoders, heading hold, touch ring. Drive into a wall on each sector for a force-vs-ADC curve, run a 1,000-bump drift log, and measure pushability. Set the sim's `skin`, `tnoise`, `tthr` and `brake` from the numbers.
2. Port `makeBrain()` to C++ and replay the sim's observations against it.
3. Camera oracle: ArUco tracking, COM and target, ESP-NOW gateway, live viewer.
4. Three robots: cohesion, edge crawling, interior hold, filmed beside the sim.
5. Radio contact pairing on persistent contacts: measure the pairing error.
6. Ten to twenty robots: aggregation, slug, culmination, stalk and spores. Twenty or more make a visibly teardrop-shaped slug.
7. Replace the oracle piece by piece, or go straight to the decentralized build.
