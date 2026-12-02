# The Builder — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Builder (industry engineer: small mobile robots, embedded firmware, consumer hardware, low-cost sensors) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary
v2 swaps v1's oracle-driven life cycle for a decentralized one. Robots starve, relay click pulses, stream into a mound, gossip touch-contact lists into private maps, crawl as a slug toward a lamp, then culminate and scatter. All robot logic sits in `makeBrain()` and sees only `observe()`. The hardware (`hardware/DESIGN.md`, `bom.csv`) is the same 200 mm mecanum, ESP32-S3, Velostat-ring robot, now with the v1 errata fixed, plus a $43 add-on (IMU, two mics, buzzer, light and floor sensors) for the decentralized build.

My test is simple: if I hand this repo to a firmware engineer and a tech, does the sim's robot match the robot they can build? For the touch skin, the answer is now mostly yes, and I checked that by stressing the sim. For three other channels the sim gives the robot something the hardware cannot easily deliver: the click relay (heard while driving), the light sensor (bearing at any range) and the compass (a shared zero at power-up). The ESP-NOW airtime claim also doesn't hold for a 50-robot slug. None of this kills the idea, but the decentralized build is not yet ready for hardware.

## Strengths
- **The BOM sums are right.** Per variant from `bom.csv`: core $121.31, decentralized add-on $42.76, so $164.07 per decentralized robot, which matches `DESIGN.md:3` and paper Sec. 8. Every qty × unit = line row checks out (script in my scratch dir).
- **The v1 hardware errata are actually fixed.** The pin table (`DESIGN.md` Wiring) has no conflicts I can find. It avoids the strapping pins (0/3/45/46), USB (19/20), octal PSRAM (35–37) and console (43/44). The touch mux is on ADC1 (GPIO1). The buzzer takes whichever of 38/48 is free. All four encoders keep quadrature through the MCP23008 move. With 8 touch + battery + 5 light/floor channels the 16-channel mux is full at 14, with 2 spare. The power table now adds up: 3.6 + 1.6/0.9 = 5.38 W, and 7.4 Wh / 5.4 W = 1.37 h, both honestly marked unmeasured. The tag is now 60–80 mm, and the battery now needs a protection circuit.
- **The touch skin finally matches the BOM**, and the rules survive a harsher skin. Default skin is 0.08 r ≈ 8 mm (`v4-relay-cycle.html:279`). I made touch worse and reran the life cycle at N=20 over the paper's 10 seeds. Baseline reproduced at 6/10 (committed `succOwnNTwenty` = 60%). A 4× higher contact threshold (`tthr` 0.4) gave 8/10. Adding 3× the noise (`tnoise` 0.15) gave 6/10. A 5 mm skin gave 7/10. Fully pushable braked robots (`brake` 1) gave 8/10. Given how much I worried about Velostat in v1, this is the best news in the repo: the rules only need a rough "touched or not".
- **The cycle is short enough to demo.** Slug onset is about 55–85 s and spores come at about 90 s at N=20 (my reruns, `tSlug`/`tSpore`). On a ~1.4 h pack that is dozens of cycles per charge.
- The **sense / brain / physics split** with a contract test is exactly what a C++ port needs. `DESIGN.md` Firmware says the recorded observations replay against the port. That is the right way to do sim-to-firmware.

## Weaknesses

1. **[critical] The click relay only works if robots hear while driving, and the hardware plan says they can't.** `DESIGN.md:114` says to "run click detection while the wheels are stopped or slow; the sim's relay only needs a robot to listen between moves." The sim never stops to listen. `observe()` hands every robot the nearest click within `hear` = 15 r, with 10° bearing noise, regardless of speed (`v4-relay-cycle.html:359`), and streaming robots drive at full `v`. I made robots deaf above 0.3 r/s (≈30 mm/s, a world-side change in `observe()` in a scratch copy only) and ran N=20 over 10 seeds. Success fell from **6/10 to 2/10**. Joined share fell from 0.64 to 0.15. Slug onset moved from about 70 s to 316–655 s, or never (6 of 10 seeds formed no slug at all). So the relay as written depends on hearing while moving through brushed-motor and roller noise, which no one has shown is possible. Either show it on the bench or add a stop-and-listen duty cycle to the brain and re-measure.

2. **[major] The light sensor gives a perfect bearing at any distance.** `observe()` returns lamp bearing ±10° anywhere in the arena (`:361`). Intensity falls as 1/(1+(d/5r)^4), yet the bearing never gets worse. At N=50 the arena is about 8.5 × 5.3 m (area = 90 r² per robot, `:345`). Four phototransistors on a cap will not get a 10° bearing on a lamp 6 m away under room lights. I cut the light off beyond 3 × `siteR` (1.5 m). Success went from 6/10 to 4/10 (N=20) and from 7/10 to 6/10 (N=35). That looks tolerable until you see why. When there's no reading, the slug falls back to heading `[1,0]` (`:245`). Every robot's compass starts at zero (`yb:0`, `:348`) and the lamp is always placed on +x (`:349`), so the fallback points at the lamp. When I flipped the fallback to `[-1,0]`, the same range-limited runs went to **1/10 (N=20) and 0/10 (N=35)**. It's harmless at full range, because the fallback is never used. But any study of realistic light range is flattered by a hidden pointer to the lamp. Model range or SNR, and make the fallback carry no information.

3. **[major] Every compass shares a perfect zero at power-up.** `yb` starts at 0 for every robot (`:348`) and only random-walks after that. Maps put neighbors in a common frame using compass bearings, so they need that shared "north". A BNO085 game rotation vector has an arbitrary zero at boot. Its magnetometer is unreliable on a steel-reinforced floor next to four motors. With a ±10° hand-aligned start (5 seeds, 50-robot slug, `v4maps`), COM error went from 0.95 to 1.23 r: tolerable. With an arbitrary start, the spurious share went from 7% to 25%, map error from 0.75 to 3.8 r and COM error to 2.0 r. Neither `DESIGN.md` nor Table 1 mentions an alignment step. This is a one-line fix in the build plan (an alignment jig at boot, or a shared heading reference), but it has to be written down. The v1 question on this was never answered in `RESPONSE.md`.

4. **[major] The ESP-NOW throughput claim ignores the shared air.** `DESIGN.md:148` calls the gossip load "well within ESP-NOW's throughput". The sim counts 10.75 kB/s per robot at 5 Hz (`maps_vs_comms.json`, `mhz`=5). That is per robot, and every robot within radio range shares one 2.4 GHz channel. Fifty robots come to about 540 kB/s ≈ 4.3 Mbit/s of payload. The sim's count is per touching neighbor (`:206`, `bytes+=n*…`), so broadcasting once instead divides it by the contact count. With my estimate of 4–6 contacts in a packed slug, that is still about 0.7–1.1 Mbit/s, roughly the whole ESP-NOW default 1 Mbit/s PHY before headers, collisions and Wi-Fi neighbors. Broadcast ESP-NOW has no ACK, so the sim's flat 10% loss is optimistic under that congestion. Fixes: run at 1–2 Hz (the N=50, T=4 s knee is 0.90 Hz, so 1 Hz is marginal), send deltas, and raise the ESP-NOW PHY rate. Say all of this in the doc.

5. **[major] The pairing-error budget is set on the wrong metric, and the error model doesn't match how hardware fails.** The paper says "about 1% is the number the hardware has to hit" (Sec. 6.3, `slugbot.tex:261`), based on COM error. But `jobs.mjs:122` defines a `pairerr` life-cycle condition that `run_sweeps.mjs:37` never runs. I ran it. At 5% pairing error, success was **8/10 at both N=20 and N=35**, against 6/10 and 7/10 with none. The life cycle tolerates 5×, which is good news for the cheap radio route, and the paper should say so. The model itself also matters. The sim redraws a uniformly random swarm-wide ID on every 120 Hz tick (`:358`). Real pairing confuses *nearby* robots and stays wrong for the life of the contact. I made errors persistent and drawn from robots within 4.5 r. That was actually *gentler* on maps (COM error at 5% fell from 2.63 to 1.46 r, 5 seeds), but N=35 life-cycle success was 4/10 against 7/10 baseline. That is within 10-seed noise, so I can't call it either way. Also, gossip still reaches the *true* neighbors when the ID is wrong (`:385` routes on `u.nb`), whereas a real addressed radio message would go to the wrong robot. And "a wrong ID usually names another member of the same body" is true only because the maps test has one body that contains the whole swarm.

6. **[minor] Arena sizes are gym-scale, and the headline pools them.** The 55%/70%/5% headline averages N = 20, 35, 50 and 80. N=80 needs a 10.7 × 6.7 m floor, plus 80 × $164 ≈ $13k in robots and about 20–27 chargers (by `DESIGN.md:76`'s one per 3–4). The build plan targets 10–20 robots. I ran N=10 myself (not in the committed results): 7/10 success, but in 3 seeds the slug formed only after 170–580 s, and 2 seeds formed none. Report N=10 and N=20 separately as "what your first build will see". For the camera build, a 1080p webcam over an 8.5 m arena gives about 4.4 mm/px, so a 70 mm tag is about 16 px, which is marginal. The tag fix only holds up to about N=20.

7. **[minor] Still no robot mass or push force**, which was v1 question 1. The 0.1 force threshold and the pushability guess (`brake` 0.25) can't be grounded without them. My runs suggest they don't matter much (Strengths), so just state the target and move on.

8. **[minor] BOM gaps.** The lamp (the dispersal site) is missing. Only one charger is listed (`bom.csv:26`), while the text asks for one per 3–4 robots. The optional 74AHCT125, the 470 µF bulk cap and the 100 nF snubbers aren't listed. The IR option row has no price. Eight PWM motor inputs plus a PWM buzzer exceed the S3's 8 LEDC channels unless the motors go on MCPWM; v1 raised this and the doc still doesn't say. Every mux step is an I²C write that shares the bus with the BNO085. At 200 Hz × 8–14 channels that is fine on paper but jittery. My recollection is that the BNO08x can be fussy on ESP32 I²C (I haven't verified this here), so keep a UART-RVC or SPI fallback in mind.

9. **[minor] Food "smell" has no sensor**, but the headline cycle never uses food (`v4cycle` sets `food0: 0`, `regrow: 1e9`). Say that, so nobody thinks smell is on the critical path.

## Requests for the next version
1. Model listening honestly: either deaf above a speed, or a stop-and-listen duty cycle in the brain. Rerun Fig. 6 and Table 4. (W1)
2. Give the light sensor a range or SNR limit, and remove the `[1,0]` fallback that points at the lamp. (W2)
3. Randomize the initial compass offset, or state and model the alignment procedure. (W3)
4. Report total airtime per channel, not bytes per robot. Count broadcast, not per-neighbor unicast. Fix the "well within" line. (W4)
5. Add `pairerr` to the cycle sweep, set the hardware budget on outcome rather than COM error, and add a persistent, local confusion model. (W5)
6. Report N=10 and N=20 success separately, and give the arena size beside each N. (W6)
7. Robot mass, a complete shared BOM (lamp, chargers) and a PWM peripheral plan. (W7, W8)

## Questions for the authors
- Can a robot detect a piezo click 1.5 m away, through its own motors and 10–50 others, while driving? If not, what listen duty cycle keeps the relay working?
- How does a fleet agree on "north" at boot? A jig, a magnetometer, or a beacon?
- What does a pairing error of 5% vs 20% do to *success*, rather than COM error?
- Would you accept dropping the touch gating of gossip on hardware (plain radio flood) if it's cheaper and works better? If not, why is touch gating essential to the claim?

## Will it fly?
| Item | Verdict | Notes |
| --- | --- | --- |
| BOM / cost | **Flies** | $121 / $164 verified. Real cash is +20% for shipping and spares. Add the lamp and 2–3 extra chargers. |
| ESP32-S3 + pin plan | **Flies** | No conflicts found. Put the motors on MCPWM. Expect some mux-over-I²C jitter. |
| N20 + mecanum + DRV8833 | **Flies** | Speed headroom is fine. The sim is insensitive to pushability (brake 0.25 → 1: 6/10 → 8/10), so mecanum slip is not the risk I thought. |
| Power | **Flies on paper** | 1.4 h / 50 min, unmeasured. Check that the pack's continuous discharge covers about 1.3 A when pushing, plus stall spikes. |
| Velostat skin | **Flies for this rule set** | The rules tolerate 4× threshold and 3× noise. Bench drift is still unknown. Keep the microswitch fallback. |
| Contact pairing (radio) | **Probably flies** | The cycle tolerated 5% random error. This is no longer the main risk. Still measure it on persistent contacts. |
| Click relay (2 × INMP441 + piezo) | **Doesn't fly as simulated** | W1. Hearing while driving is assumed; stop-and-listen is untested and the relay collapses without it. |
| Light sensor (4 phototransistors) | **Shaky** | W2. Fine within a meter or two of a bright lamp. Beyond that, use a modulated IR beacon (lock-in detection) instead of a plain lamp. |
| Compass (BNO085) | **Flies with a jig** | W3. Needs a common zero at boot. Gyro drift at the sim's 0.5°/√s is plausible for a short run. |
| ESP-NOW gossip | **Flies at 10–20 robots, chokes at 50+** | W4. Use deltas, 1–2 Hz and a higher PHY rate. |
| Camera oracle | **Flies to about N=20** | The tag gets marginal above an 8 m arena. |
| Floor/food sensor | **Flies** | Reflectance on tape patches is easy, and it isn't on the headline path anyway. |

**Bottom line:** the camera-assisted build of 10–20 robots can be built now. The decentralized build is blocked by sound and light assumptions, not by touch, so it should be retired on the bench first.

## Where this could make money or make noise
1. **Science-museum or gallery installation.** This is the closest, with the strongest viral potential. A 90-second starve-pulse-stream-crawl-scatter loop with clicking, glowing pucks is made for video, and visitors can shove robots safely. *Missing:* auto-docking charge (make "spores go home" the charging step), sealed shells, a dead-robot-as-obstacle mode, and reliable sound in a noisy hall (W1). Swap the clicks for IR or light pulses there.
2. **Classroom kit for emergent behavior and biology.** The browser sims are the curriculum, and the $121 unit fits a classroom budget. *Missing:* a carrier PCB, a snap-fit chassis and a block-coding layer over the behavior core.
3. **Research platform for dense-contact swarms.** Few lab swarms are built around touching. *Missing:* the bench data (open question 2) and the C++ port with replay.
4. **Industrial cooperative pushing / search in clutter.** A pitch slide, not a roadmap, until there is a task where the collective wins (open question 8).

## Small additions with big payoff
1. **Stop-and-listen in the brain** (or relay by modulated IR/LED flashes instead of sound). One parameter, and it removes the biggest sim-to-hardware gap.
2. **A modulated IR beacon as the "lamp"** plus a lock-in on the phototransistors. That costs pennies and gives a bearing at room scale under room lighting.
3. **A boot jig**: a printed strip that lines all robots up to a common heading.
4. **One bench video**: one robot driving at full speed while another clicks 1.5 m away, with the detector output overlaid. If that works, W1 goes away.
5. **A `pairerr` and N=10 row in the cycle table.** These runs are free, and the results are good news for builders.
6. **A carrier PCB and dock** (still open from v1). That is what makes 20 units believable.

## Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness | 3 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | n/a |
| Practicality / buildability | 3 |

*Reproduction notes: all runs used a copy at `scratch-builder/repo`. Modified sims (world-side `observe()` or init changes, plus one brain fallback flip for W2) are in `scratch-builder/var_*`. Seeds are 11–110 for cycles and 11–55 for maps. The baselines reproduced the committed numbers (N=20: 6/10; N=35: 7/10).*
