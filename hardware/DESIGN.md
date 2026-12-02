# Slugbot MVP: system design

A first build of 10 mecanum-drive robots, about **$118 each** in parts (about **$1,300** for the swarm with shared gear). Touch sensing is real from day one. In the **camera MVP**, an overhead camera stands in for the senses touch can't provide yet. The **decentralized alternative** (end of this file) removes the camera from the control loop for about $40 more per robot.

Prices were checked on Nov 28, 2026. Rows marked ≈ are estimates. See `bom.csv` for the sortable version.

## Unit architecture

![One robot's architecture](img/architecture.png)

Everything hangs off one ESP32-S3: power and drive on the left, sensing and display on the right, the shared camera rig below. The dashed IMU is optional in the camera MVP and required in the decentralized version.

## Drive

- Four 6 V, 50:1 N20 gearmotors (300 rpm, magnetic quadrature encoders) on 48 mm mecanum wheels, driven by two DRV8833 dual H-bridges from the 7.4 V pack. Top speed is about 0.75 m/s, about 5× the sim's slug speed at a 200 mm robot size.
- **Hold heading, translate only.** Each robot holds a fixed yaw, so its 8 touch sectors stay world-aligned (sector S0 always faces arena north). Turning is allowed only to resolve sound direction (decentralized version).
- **Braked robots slide sideways.** Mecanum rollers spin freely, so a stopped robot resists pushes poorly in some directions. This is the sim's "braked pushability" setting; measure it on the bench and feed it back.
- **Floor:** hard and smooth (sealed concrete, vinyl, melamine). Carpet will not work.

## Touch skin

Eight 45° pressure sectors around a ~200 mm bumper ring, each a DIY Velostat sandwich. From the inside out:

1. Rigid printed ring (the chassis wall)
2. Copper foil tape electrode
3. Velostat strip, about 75 × 20 mm
4. Second copper tape electrode
5. 5–10 mm open-cell foam (the sim's compliant "skin margin")
6. Thin printed or fabric outer shell

**Readout:** each sector is a voltage divider with a fixed resistor (start at 10 kΩ) into one channel of a CD74HC4067 mux, read by one ADC1 pin at 200 Hz. Spare mux channels read battery voltage.

**Calibration:** record a no-contact baseline at startup and track it slowly while idle. Declare contact above a threshold with hysteresis; report force as 0–1, the same scale as the sim.

## Global sensing (camera MVP only)

An overhead camera and laptop track a printed ArUco tag on each robot at 30 Hz and send one ESP-NOW broadcast per frame through a USB-tethered ESP32 gateway (about 16 bytes per robot, 10 robots per 250-byte packet):

| Field | Used for |
| --- | --- |
| Yaw error | Heading hold |
| Direction and distance to COM | Cohesion, leash, contact target |
| Scent direction | Slug crawl direction, front detection |
| Food and signal flags | Forage, aggregate |
| Swarm mode | LED color, behavior switch |

Food is virtual: click the laptop's camera view to place it.

## Power

A 2S 1000 mAh LiPo (7.4 Wh) gives about 1.5 h of continuous driving.

| Load | Estimate | Basis |
| --- | --- | --- |
| 4 × N20 motors | 3.6 W | ~150 mA each at 6 V, light load (300 rpm version: 50 mA no-load, 419 mA stall) |
| ESP32-S3 with ESP-NOW | 0.5 W | ~100 mA at 5 V |
| 12-LED ring at 30% | 0.3 W | ~18 mA per LED at full brightness |
| **Total after 90% buck efficiency** | **~4.9 W** | 7.4 Wh / 4.9 W ≈ 1.5 h |

- **7.4 V raw** to both DRV8833s (2.7–10.8 V). Cap PWM at ~80% for the 6 V motors.
- **5 V** from a Mini360 buck to the ESP32 5V pin, LED ring and mux.
- Switch in series with the pack; firmware cuts motors below 3.5 V per cell (no protection circuit). Charge off-robot with a 2S balance charger.

## Mechanical layout

![Mechanical layout](img/mechanical.png)

About 200 mm across: two encoder N20s back to back plus two 24.5 mm wheels need ~135 mm of track, and the bumper must enclose the wheel corners.

1. **Lower deck (z ≈ 52 mm):** motors hang below on printed clamps at axle height; battery on top; the plate rim carries the ring wall behind the bumper.
2. **Upper deck (z ≈ 75 mm):** ESP32-S3-DevKitC-1 plus one protoboard (drivers, mux, buck, divider resistors).
3. **Cap (z ≈ 100 mm):** LED ring with the ArUco tag in its center.

The bumper band sits 40–70 mm above the floor on every robot, so bumpers meet bumpers, never wheels. Worm-gear N20s could roughly halve the track width at lower top speed.

## Wiring (no custom PCB)

![Wiring](img/wiring.png)

| Function | GPIO |
| --- | --- |
| Driver A IN1–4 (FL, FR) | 8, 9, 10, 11 |
| Driver B IN1–4 (RL, RR) | 12, 13, 14, 15 |
| Encoders FL, FR, RL, RR (A/B) | 16/17, 18/21, 39/40, 41/42 |
| Mux select S0–S3 | 4, 5, 6, 7 |
| Mux SIG (ADC1) | 1 |
| LED ring DIN (via 330 Ω) | 2 |
| IMU SDA/SCL | 47, 48 |

Notes:
- Avoid strapping pins 0, 3, 45, 46; USB 19/20; 35–37 (PSRAM on R8 boards); 43/44 (console).
- Touch mux must be on ADC1 (GPIO 1–10): ADC2 is unreliable while the radio runs.
- The DevKitC-1's onboard RGB LED is on GPIO 48 or 38 depending on revision; keep the IMU off it.
- Power the mux and dividers from 3V3. Battery sense: 100 kΩ / 33 kΩ from the 7.4 V bus to mux C8 (~2.1 V at 8.4 V).
- If the LED ring flickers on 3.3 V data, add a 74AHCT125.
- Common grounds; 470 µF across the bus at the drivers. Switch the battery off before plugging in USB unless your board blocks back-feed.
- JST plugs on the bumper harness and each motor so the upper deck lifts off.

## Firmware

FreeRTOS (ESP-IDF or Arduino) around one pure **behavior core**: a C++ function with the same inputs and outputs as the sim's per-unit rule, compiled into both the firmware and a desktop test harness.

| Task | Rate | Job |
| --- | --- | --- |
| Motor control | 1 kHz | Encoder counts (pulse counters), wheel PID, mecanum mixing |
| Touch scan | 200 Hz | Step mux, read ADC, baseline, 0–1 force per sector |
| Behavior | 50 Hz | Behavior core and swarm-mode state machine |
| Yaw hold | 50 Hz | Heading error → yaw-rate command |
| Comms | 30 Hz | Oracle frame in, telemetry out |
| LEDs | 30 Hz | Mode color and growth fade |

Safety: motors stop after 300 ms without data, on low battery, or on an over-force reading.

## Alternative: decentralized control

Robots build their own maps from touch-only messages and gather by clicking; the camera only logs ground truth. See `sims/v3-decentralized.html`.

| Function | Camera MVP | Decentralized |
| --- | --- | --- |
| COM direction, blob size | Camera | Each robot's own map, from neighbors' contact lists |
| Gathering signal | Camera flags | First robot at food clicks; listeners steer by sound; touching a clicker starts clicking |
| Stage changes | Laptop | Rumor: stage rides in each robot's contact list |
| Heading | Camera yaw | IMU, required |
| Finding food 2 | Camera scent | **Open question, application-dependent** (light, heat, chemical, beacon). The sim uses a noisy direction sensor as a stand-in |
| Camera | Required | Optional, ground truth only |

**Gossip:** each robot's entry is its ID, the IDs touching each sector, its compass heading, stage and an at-food flag, with a rising version number (~10–20 bytes; 100 robots ≈ 2 KB). At ~5 Hz a robot passes its entries to robots it touches; receivers keep newer versions; entries older than a few seconds expire. Each robot turns links into positions (one robot-width in the sector's compass direction), walks outward from itself, averages disagreeing paths, and reads off the COM, blob size and food distance.

**Touch-only messaging options:**

| Channel | How | Hardware | Watch for |
| --- | --- | --- | --- |
| Radio + contact pairing | ESP-NOW "I felt contact on sector k at time t"; the robot that felt a matching contact accepts | None | Ambiguity with simultaneous contacts; timing jitter |
| IR per sector | LED + receiver behind each sector | ≈ $8–15 for 8 pairs; likely a helper MCU | Slow; send only changed entries; crosstalk |
| Electrical contacts | Copper pads form a serial link when bumpers press | Pads, wiring | Wear, misalignment |

Recommendation: start with radio plus contact pairing.

**Sound:** two INMP441 I2S mics (left/right stereo pair), one piezo buzzer. Band-pass, time first arrival, compare left/right for direction, rotate in place to resolve front/back (skip if the source is to the side), refractory pause after each click.

**Pin changes:** single-channel encoders (A only on 16, 18, 39, 41) free 17, 21, 40, 42 → I2S BCLK 17, WS 21, SD 40, buzzer 42.

**Extra parts per robot:** BNO085 ($29.50), 2 × INMP441 ($9.60), buzzer ($0.66) = **$39.76**, bringing a robot to about **$158**.

**What the v3 sim says:** at defaults (5 Hz, 10% loss, slow drift), every slug member's map was complete and COM estimates were within about half a robot-width. At 50% loss, 1 Hz and fast drift, maps stayed incomplete, COM error grew to 4–5 robot-widths, and the "arrived" rumor reached few robots before sporulation. Message rate, heading accuracy and entry lifetime set the hardware budget.

## Risks

| Risk | Mitigation |
| --- | --- |
| Mecanum slip under contact | Encoder position hold; low speeds; measure pushability |
| Velostat drift and hysteresis | Running baseline, hysteresis thresholds, bench tests first |
| Contact at sector seams | Overlap sector edges slightly |
| 6 V motors on 7.4 V | Cap PWM at ~80% |
| Unprotected LiPo packs | Firmware cutoff at 3.5 V/cell; charge off-robot |

## Build plan

1. One robot on the bench: drive, encoders, heading hold, touch ring. Measure pushability and touch noise; update the sim.
2. Switch the sim to holonomic motion and extract the behavior core to C++.
3. Camera oracle: ArUco tracking, COM and scent, ESP-NOW gateway, live viewer.
4. Three robots: cohesion, edge crawling, interior hold.
5. Ten robots: aggregation, slug, growth, spore.
6. Replace the oracle piece by piece (or go straight to the decentralized alternative).
