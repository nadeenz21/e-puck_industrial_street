# Calibration Log: Curved Line World.

Every design choice of the e-puck controller (`curved_line`), in the order the data flows through the program: image filter, line ROI, line threshold, panel ROI, panel colors, steering gain, slow-down and stop timing.

## Summary

| Parameter | Value | Section |
|---|---|---|
| Image filter | Bilateral, d=5, sigmaColor=50, sigmaSpace=50 | [1](#1-image-filter-bilateral) |
| Line ROI | rows 50-70 %, columns 20-80 % | [2](#2-line-roi) |
| Line threshold | gray > 165 | [3](#3-line-threshold-165) |
| Panels ROI | rows 8-50 %, all columns | [4](#4-panels-roi) |
| Panels HSV | Blue H 110-130; Red H 0-10 and 170-179; S 170-255; V 150-255 | [5](#5-panels-hsv-ranges) |
| Steering gain | `KP = 0.8` | [6](#6-steering-gain-kp) |
| Panel height thresholds | Blue 32 px, Red 41 px | [7](#7-slow-down-and-stop-timing) |
| Approach distances | Blue 0.83 m, Red 0.61 m | [7](#7-slow-down-and-stop-timing) |
| Speeds used in section 7 | `BASE_SPEED = 5.0`, `SLOW_SPEED = 3.0` rad/s | [7](#7-slow-down-and-stop-timing) |
| Tolerance tests | light, shadow, speed: all PASS | [8](#8-tolerance-tests-light-shadow-and-speed) |

## 1. Image filter: Bilateral

**Decision:** Bilateral filter (d=5, sigmaColor=50, sigmaSpace=50) is used to smooth the camera image.

**Reason**
- The robot's speed decisions (slow down at the blue panel, stop at the red panel) depend on the panel size in pixels.
- The size depends on how accurate the panel edges are, so the filter should keep the edges sharp.
- Bilateral reduces noise while preserving edges, so it gives the most accurate size.

**Alternatives tested**
- Gaussian 3x3: tested, and no problem was observed. It is an acceptable alternative.
- Gaussian 5x5: widened the detected panels by 1-2 px (blurred edges), so it was rejected.

## 2. Line ROI

**Chosen:** left/right/top/bottom = 20/80/50/70 %

**Why this region**
- It looks a bit ahead of the robot, so it can see the line bend and the offset reacts to turns.
- 20-80 % horizontally keeps the line and ignores the image sides.
- Tested in Webots: the robot follows the white line in almost all frames, including zigzags.

## 3. Line threshold: 165

**Measured gray values** (RGB from ColorZilla, converted with 0.299R + 0.587G + 0.114B):
- Dark line (asphalt): RGB (59, 54, 56) -> gray ~56
- Gray surroundings: RGB (121, 121, 117) -> gray ~121
- White line: RGB (209, 203, 206) -> gray ~205

**Chosen:** threshold = 165, roughly midway between the gray surroundings (121) and the white line (205).

**Why 165**
- It leaves a margin of about 40 on both sides: the line must drop 40 levels to disappear, and the gray must rise 44 levels to enter the mask.
- The white line is below 255 because the camera sees baseColor after the world lighting, not the raw color.
- Lower light or noise can push line pixels down. With 185 (margin 20) the line could break up. 165 is safer.
- 120 was rejected: it is almost equal to the gray surroundings (121), so the gray would enter the mask.
- The wall was not measured. It is outside the ROI (20/80/50/70 %), so it does not enter the mask. Re-check the threshold if the ROI moves up.

## 4. Panels ROI

**Chosen:** top/bottom = 8/50 %

**Goal:** each red/blue panel must be fully inside the ROI so its pixel size is real, and the ROI should not include extra area.

**Why**
- top = 8 %: with 15 %, the close red panels were cut off, which lowers the pixel size. 8 % keeps them complete.
- bottom = 50 %: panels do not need the area below it. It also stops the ROI from overlapping the line ROI (50-70 %).
- The area above and below is sky, wall and floor (gray), so it adds no red/blue pixels.
- Small stray red/blue pixels (noise) are removed by `min_area = 4`.

## 5. Panels HSV ranges

**Measured** (ColorZilla RGB -> OpenCV HSV, near and far panels, center and edge):
- Red: H 0-2 / 179, S 214-219, V 185-194
- Blue: H 117-119, S 210-219, V 184-194
- Gray in the ROI (4 samples): S 6-18, V 91-177

**Chosen**
- Blue: H 110-130, S 170-255, V 150-255
- Red: H 0-10 and 170-179, S 170-255, V 150-255

**Why**
- All panel samples are inside the ranges with a margin of about 40 on S and V.
- Gray has S 6-18, far below 170, so it never enters the color masks. This is also why V does not need to exclude the gray (V up to 177).
- Red wraps around H = 0, so it needs two ranges. OpenCV H goes 0-179, so the upper limit is 179.

## 6. Steering gain: KP

**Result: `KP = 0.8`** (P-only controller).

### Steering equation

**Idea.** The robot should keep moving at `speed` (the average of the two wheels) while it turns.

- Equal wheel speeds (5 and 5): the average is 5, but the robot goes **straight**.
- To turn right, the left wheel must be faster than the right, so the two speeds must differ.
- To keep the average at `speed`, a value is **added** to one wheel and **subtracted** from the other. Example: 6 and 4, still an average of 5.
- That value is the `steer`. Its sign gives the direction (positive = turn right) and its size gives how sharp the turn is.

```python
left_speed  = speed * (1 + steer)
right_speed = speed * (1 - steer)
```

`1` means 100% of the speed; `steer` is the fraction added to one wheel and removed from the other. Multiplying by `speed` makes the turn scale with the speed.

**Where `steer` comes from.** `steer = KP * offset`. The offset is the error (line centroid vs. image center, normalized to [-1, 1]); it changes every frame, so the turn follows the line. `KP` is a constant gain tuned once.

### Method

`KP` was tested with several values, from small to large, on the same track and the same start position. Only `KP` was changed between runs. Each run was judged by the camera debug view and by the mean absolute offset over a lap (lower is better).

| KP | Observation | Mean \|offset\| |
|---|---|---|
| 0.05 | Leaves the line in curves | not measured |
| 0.1 | Stays on the line, centroid far from center in curves | not measured |
| 0.3 | Better, still lags in curves | about 0.030 |
| 0.5 | Good | about 0.024 |
| **0.8** | **Accurate, smooth** | **about 0.016** |
| 1.0 | Same as 0.8 | about 0.015 |
| 5 | Starts to oscillate (swings left and right around the line) | not measured |
| 12 | Clear oscillation | not measured |

### Why `KP = 0.8`

- From 0.8 the error stops improving: about 0.016 at 0.8 and 0.015 at 1.0. The difference is too small to matter, so 0.8 and 1.0 give the same result.
- `0.8` was kept because it is the smallest gain on this plateau. The camera noise makes the offset jitter a little from frame to frame, and the steering is `KP * offset`, so the jitter in the steering is also multiplied by `KP`: a smaller `KP` gives less jitter.
- Margin: oscillation starts near `KP = 5`, about 6x higher than 0.8.

### Why `KP`, and why a P controller is enough

- **Why use `KP`:** the robot must turn more when the line is far from the center and less when it is close, so the steering is proportional to the error: `steer = KP * offset`. `KP` sets how strong the correction is: too small and the robot reacts slowly in curves; too large and it swings left and right.
- **Why P alone is enough:** with `KP = 0.8` the robot stayed on the white line through the zigzag section and the straight section, including the part driven at `SLOW_SPEED`. The mean |offset| was about 0.016, so there was no need for I or D terms (they would add more constants to tune).

## 7. Slow-down and stop timing

### Main idea

At first the detection relied on the panel **width** in the image:

- When the blue panel is wide enough, the robot slows down.
- When the red panel is wide enough, the robot stops.

During testing the width **decreased** as the robot got closer to the panel (the panels sit beside the line, so the image border cuts them off), which does not give a usable signal. So the signal was changed to the panel **height**.

The height keeps **increasing** as the robot gets closer, because the panel looks taller in the image when it is nearer, and the image border does not cut it. The logic became:

- When the blue panel height is greater than or equal to its threshold, start counting time.
- After a computed delay, the robot slows down at the blue panel.
- After slowing down, when the red panel height is greater than or equal to its threshold, start counting time.
- After a computed delay, the robot stops at the red panel.

### Computing the delay

The time needed to reach the panel from the moment the threshold is seen:

```text
delay = distance / linear_speed
linear_speed = wheel_speed * wheel_radius
delay = distance / (wheel_speed * wheel_radius)
```

- `wheel_speed` is the wheel speed in rad/s.
- `wheel_radius` is the wheel radius in meters.
- `distance` is the distance between the point where the threshold is seen and the panel.

### Initial values

```python
WHEEL_RADIUS = 0.0205
BASE_SPEED = 5.0
SLOW_SPEED = 3.0

BLUE_HEIGHT_THRESHOLD = 32
RED_HEIGHT_THRESHOLD = 41

BLUE_APPROACH_DISTANCE = 0.758
RED_APPROACH_DISTANCE = 0.57
```

- The blue threshold appears at position `-1.33`; the required slow-down point is `-0.572`. Distance: `1.33 - 0.572 = 0.758 m`.
- The red threshold appears at position `1.4`; the required stop point is `1.97`. Distance: `1.97 - 1.4 = 0.57 m`.

These are x positions of the robot in the Webots world. The robot starts at x = -3.9 and drives toward +x, so every position before x = 0 is negative. `-1.33` and `1.4` are the robot x when the blue and the red height thresholds were seen. `-0.572` and `1.97` are the x where the robot should slow down and stop, just before the blue panel (x = -0.515) and the red panel (x = 1.99). They were read from the simulation (see the note in "Why the new values worked").

### Blue delay

The robot is still at the normal speed when it sees the blue threshold:

```python
SLOW_DELAY_AFTER_BLUE = 0.758 / (BASE_SPEED * WHEEL_RADIUS)
```

```text
BASE_SPEED * WHEEL_RADIUS = 5.0 * 0.0205 = 0.1025 m/s
SLOW_DELAY_AFTER_BLUE = 0.758 / 0.1025 = 7.395 s
```

So the robot waits about 7.4 seconds after the blue threshold, then slows down.

### Red delay

After slow-down the robot moves at `SLOW_SPEED`, so the red timer uses the slow speed:

```python
STOP_DELAY_AFTER_RED = 0.57 / (SLOW_SPEED * WHEEL_RADIUS)
```

```text
SLOW_SPEED * WHEEL_RADIUS = 3.0 * 0.0205 = 0.0615 m/s
STOP_DELAY_AFTER_RED = 0.57 / 0.0615 = 9.268 s
```

So the robot waits about 9.27 seconds after the red threshold, then stops.

### Practical calibration

After running the simulation, the slow-down and stop did not happen at the right place, so the distances were adjusted step by step:

- `BLUE_APPROACH_DISTANCE`: `0.758` -> `0.83`
- `RED_APPROACH_DISTANCE`: `0.57` -> `0.61`

After this change the robot slows down at the right place at the blue panel and stops at the right place at the red panel.

### Why the new values worked

The positions used to compute the distances (blue: `-1.33` and `-0.572`; red: `1.4` and `1.97`) were **estimates** read from the simulation, not exact measurements. So the computed distances (`0.758` and `0.57`) were approximate too, and the robot needed a longer wait than the one computed. That is why both distances were increased.

A larger `APPROACH_DISTANCE` gives a longer delay (`delay = distance / linear_speed`), so the robot waits longer before slowing down or stopping. The rule used while tuning:

```text
slowed down / stopped too EARLY  ->  increase APPROACH_DISTANCE (longer wait)
slowed down / stopped too LATE   ->  decrease APPROACH_DISTANCE (shorter wait)
```

### Final values

```python
WHEEL_RADIUS = 0.0205
BASE_SPEED = 5.0
SLOW_SPEED = 3.0

BLUE_HEIGHT_THRESHOLD = 32
RED_HEIGHT_THRESHOLD = 41

BLUE_APPROACH_DISTANCE = 0.83
RED_APPROACH_DISTANCE = 0.61

SLOW_DELAY_AFTER_BLUE = BLUE_APPROACH_DISTANCE / (BASE_SPEED * WHEEL_RADIUS)
STOP_DELAY_AFTER_RED = RED_APPROACH_DISTANCE / (SLOW_SPEED * WHEEL_RADIUS)
```

### Summary

The detection moved from the panel width to its height, because the width decreases as the robot gets closer to the panel while the height keeps increasing. The needed delay is the distance between the threshold point and the panel, divided by the robot's linear speed. After testing, the distances were tuned to `0.83` for blue and `0.61` for red, and the slow-down and stop now happen at the right place.

## 8. Tolerance tests: light, shadow and speed

Full tables and charts: [test report](../docs/light_shadow_speed_test_report.pdf).

### Goal and acceptance criteria

Check that the final code still slows down at the blue panel and stops at the red panel when the lighting, the shadows and the speed change.

- Blue panel x = `-0.515` m (slow-down reference), red panel x = `1.99` m (stop reference), both read from the Webots scene tree.
- Error (cm) = (robot x - panel x) x 100. Negative = the robot acted before the panel.

**Tolerance ±5 % of the approach distance**

The timer starts when the panel looks 32 px (blue) or 41 px (red) high. From that point the robot drives a fixed distance and then acts:

```text
camera sees the panel        robot drives 0.83 m (timer)        blue panel
(height = 32 px)  ------------------------------------------->  x = -0.515 m
```

This distance is the approach distance (tuned in section 7): `0.83 m` for blue and `0.61 m` for red. If the timer is wrong by 5 %, the robot acts 5 % of this distance too early or too late:

- Blue: 5 % of 0.83 m = 0.05 x 83 cm = **4.15 cm**
- Red: 5 % of 0.61 m = 0.05 x 61 cm = **3.05 cm**

So the slow-down is accepted within ±4.15 cm of the blue panel, and the stop within ±3.05 cm of the red panel.

**Manual reading error (slow-down only)**

When the robot slows down, the console prints `slow_down`. The simulation is then paused by hand and the robot x is read from the scene tree. Pausing by hand is not instant, so the exact position of the slow-down is not known: the reading has an uncertainty of ±2 % of 0.83 m = 0.02 x 83 cm = **±1.66 cm**. This is a measuring uncertainty, not a controller error, so it is removed from the measured error before judging:

1. measured error (from the table), for example -3.42 cm
2. corrected error = |measured error| - 1.66 cm = 1.76 cm (never below 0)
3. compare 1.76 cm with 4.15 cm: inside, so PASS

The stop needs no correction: when the robot stops, its x does not change, so the reading is exact and is compared directly with ±3.05 cm.

PASS = inside the tolerance. FAIL = outside.

### How each test was conducted

**Light test.** Three values of the world were multiplied together by the same factor. Originals: `DirectionalLight.intensity = 1`, `DirectionalLight.ambientIntensity = 0.6`, `Background.luminosity = 1`. Example: factor 0.6 gives 0.6, 0.36 and 0.6. No shadow patches. After each run the robot position was read at slow-down and at stop.

**Shadow test.** One world for all runs; only the patch transparency changes (0.4, 0.2, 0). The DirectionalLight has `castShadows TRUE`. The world has two shadow casters (dark boxes, `baseColor 0.12 0.12 0.13`): `shadow_caster_1` at x = -2.7 (0.8 x 0.3 x 0.75 m) and `shadow_caster_2` at x = 0.9 (1.2 x 0.3 x 0.75 m). Five black semi-transparent patches lie on the white line (2 mm thick, z = 0.004 m, `castShadows FALSE`):

| Patch | x (m) | Size (m) | Where |
|---|---|---|---|
| P1 | -3.6 | 0.30 x 0.30 | full width, curve |
| P2 | -2.0 | 0.30 x 0.15 | half width, curve |
| P3 | -1.4 | 0.30 x 0.30 | full width, curve |
| P4 | 2.8 | 0.30 x 0.30 | full width, straight |
| P5 | 3.5 | 0.30 x 0.15 | half width, straight |

The patches are away from both panels, so the test checks line tracking only. With black patches the shadow factor is about the transparency value.

**Speed test.** The baseline is the light factor 1.0 run (`BASE_SPEED` 5.0, `SLOW_SPEED` 3.0), so both tables show the same values for it. `BASE_SPEED` was then changed (2.0, 4.5, 6.28 rad/s); the delays are recomputed from the speeds (`delay = distance / (speed * WHEEL_RADIUS)`). Lighting 1.0, no patches.

### Light results

| Factor | Slow x (m) | Slow error (cm) | Corrected (cm) | Slow verdict | Stop x (m) | Stop error (cm) | Stop verdict |
|---|---|---|---|---|---|---|---|
| 0.5 | not detected | - | - | NOT DETECTED | not detected | - | NOT DETECTED |
| 0.55 | -0.521808 | -0.68 | 0.00 | PASS | 1.98949 | -0.05 | PASS |
| 0.6 | -0.542790 | -2.78 | 1.12 | PASS | 1.98968 | -0.03 | PASS |
| 0.8 | -0.534447 | -1.94 | 0.28 | PASS | 1.98843 | -0.16 | PASS |
| 1.0 | -0.529960 | -1.50 | 0.00 | PASS | 1.98908 | -0.09 | PASS |
| 1.2 | -0.549159 | -3.42 | 1.76 | PASS | 1.98908 | -0.09 | PASS |
| 1.4 | -0.539564 | -2.46 | 0.80 | PASS | 1.98907 | -0.09 | PASS |
| 1.6 | -0.540287 | -2.53 | 0.87 | PASS | 1.98835 | -0.16 | PASS |
| 3.0 | -0.548604 | -3.36 | 1.70 | PASS | 1.98771 | -0.23 | PASS |

Works for light factors from 0.55 to 3.0. At 0.5 the robot did not follow the line: the line mask was empty, so it only turned left and right in place near the start (video, console: `turn_left` / `turn_right`). The blue and red masks were also empty, so it did not slow down and did not stop (the lower limit is between 0.5 and 0.55; the upper limit was not found up to 3.0).

### Shadow results

| Transparency | Slow x (m) | Slow error (cm) | Corrected (cm) | Slow verdict | Stop x (m) | Stop error (cm) | Stop verdict |
|---|---|---|---|---|---|---|---|
| 0.4 | -0.53248 | -1.75 | 0.09 | PASS | 1.98786 | -0.21 | PASS |
| 0.2 | -0.53147 | -1.65 | 0.00 | PASS | 1.99141 | +0.14 | PASS |
| 0.0 | -0.52187 | -0.69 | 0.00 | PASS | 1.99141 | +0.14 | PASS |

The robot slowed down and stopped within tolerance in all three runs. At transparency 0.4 and 0.2 it struggled on the curved patches, but it stayed on the line and the slow-down and stop were not affected.

### Speed results

| Run | Base speed (rad/s) | Slow speed (rad/s) | Slow delay (s) | Stop delay (s) | Slow x (m) | Slow error (cm) | Corrected (cm) | Slow verdict | Stop x (m) | Stop error (cm) | Stop verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline | 5.0 | 3.0 | 8.10 | 9.92 | -0.529960 | -1.50 | 0.00 | PASS | 1.98908 | -0.09 | PASS |
| Run 1 | 2.0 | 1.0 | 20.24 | 29.76 | -0.546511 | -3.15 | 1.49 | PASS | 1.99173 | +0.17 | PASS |
| Run 2 | 6.28 | 5.0 | 6.45 | 5.95 | -0.537953 | -2.30 | 0.64 | PASS | 1.99325 | +0.32 | PASS |
| Run 3 | 4.5 | 3.0 | 9.00 | 9.92 | -0.537701 | -2.27 | 0.61 | PASS | 1.99158 | +0.16 | PASS |

The slow speed was set together with the base speed: base 2.0 -> slow 1.0, base 4.5 -> slow 3.0, base 6.28 -> slow 5.0 (baseline 5.0 -> 3.0). The slow delay is `0.83 / (base speed x 0.0205)` and the stop delay is `0.61 / (slow speed x 0.0205)` (computed values).

**Why the delay has to be recomputed.** If the delay stayed fixed at the baseline value (8.10 s) and `BASE_SPEED` were 4.5, the robot would drive 4.5 x 0.0205 x 8.10 = 0.75 m instead of 0.83 m before slowing down, about 8 cm too early (calculated, not tested). Because the delay is recomputed from the speed, the three runs stayed within a few cm of each other.

### Conclusion

The code **passes** the light, shadow and speed exams. Over the 14 valid runs the mean slow-down error is -2.18 cm (always early) and the mean stop error is -0.01 cm. The largest corrected slow-down error is 1.76 cm (against ±4.15 cm) and the largest stop error is 0.33 cm (against ±3.05 cm).

### Why it passes and where it fails (OpenCV view)

**The controller has two separate pipelines on every frame**

| Pipeline | OpenCV steps | Used for | Breaks when |
|---|---|---|---|
| Line | crop ROI (rows 50-70 %, columns 20-80 %) -> `cvtColor` to gray -> `threshold` (gray > 165) -> `moments` -> centroid cx -> offset -> `steer = KP * offset` | steering | the line pixels fall under gray 165 (the white line is about 205 at light 1.0): the mask is empty (`m00 = 0`), `offset = None` and the robot rotates in place to search |
| Panels | crop rows 8-50 % -> `cvtColor` to HSV -> `inRange` (S 170-255, V 150-255) -> largest contour -> bounding-box height | starting the timers (32 px blue, 41 px red) | the panel pixels fall under V 150 (the panels are V 184-194 at light 1.0): the mask is empty, the height stays 0 and the timer never starts |

**What H, S and V mean (HSV)**
- **H (hue):** the color itself (blue about 117-119, red about 0 or 179). It does not change with the light.
- **S (saturation):** how pure the color is, `255 x (max - min) / max` of the B, G, R values. White and gray have a very low S (the gray surroundings: 6-18).
- **V (value):** the brightness, `max(B, G, R)`.

Less light multiplies B, G and R by about the same factor. Then V is multiplied by that factor, but S is a ratio, so it stays the same, and H stays the same. So in the dark the first limit to break is **V >= 150**, not S >= 170. The panels have V about 190 and the limit is 150, so only about 20 % of margin. (Very bright light can wash the colors toward white and lower S, but this was not reached up to 3.0.)

**Light**
- *Passes from 0.55 to 3.0:* the line pixels stay above gray 165 and the panel pixels stay above V 150, so both masks exist. The panel height reaches 32 / 41 px at the same place, the timer starts at the same place, and the positions do not change.
- *Fails at 0.5:* the robot did not follow the line. The line pixels (205 at light 1.0) fell under gray 165, so the line mask was empty (m00 = 0) and offset = None; the robot only alternated `turn_left` / `turn_right` in place near the start. The panel pixels (about 190) fell under V 150, so the blue and red masks were empty too, the height stayed 0, the timers never started, and there was no slow-down and no stop. The line and the panels have a similar margin of about 20 %, so both limits break at about the same light level. Upper limit not found (above 3.0).

**Shadow**
- A patch is a dark layer on the white line, so the line pixels under it fall below gray 165 and leave the mask. The centroid `cx = m10 / m00` is computed from the white pixels that are left in the ROI, so as long as some pixels are left the offset still exists and the robot keeps following the line.
- *Straight patches:* the line is at the same column in every row of the ROI, so removing some rows does not move the centroid: no effect on the steering.
- *Curved patches:* the line moves sideways from row to row, so removing some rows moves the centroid and the offset is wrong. This is why the robot struggled on the curves at 0.4 and 0.2, but it stayed on the line.
- *Why the timers are not affected:* the panels use a different pipeline (HSV, rows 8-50 %), and the patches are not on the panels.

**Speed**
- The delay is recomputed from the speed, so the robot drives the same distance (0.83 m, 0.61 m) at every speed. The timer starts from the same panel height, so the starting point is the same. The timer is open loop: it assumes the real wheel speed equals the commanded speed, which is true in the simulation (no wheel slip).

### Limitations and improvements

| Limitation | Improvement |
|---|---|
| Open-loop timer: assumes the real speed equals the commanded speed (valid for 2.0 to 6.28 rad/s in simulation) | Closed loop: measure the distance with the wheel position sensors after the threshold is seen |
| Manual pause reading (about ±2 cm) | Log the simulation time or position when `slow_mode` becomes true |
| Fixed gray and HSV thresholds (165 and V 150); factor 0.5 failed | Make the thresholds follow the light, for example normalise the image brightness before thresholding, or use Otsu's threshold for the line |
| Lost-line fallback untested: when the line mask is empty, the robot rotates in place toward the side where the line was last seen | Test it on purpose with a 0.3 m gap in the line (a fully black patch on a straight part). If the robot spins instead of crossing the gap, make it drive slowly forward with the last steering until the line comes back |
| One start pose, one track, simulation only | Repeat runs; test on the real e-puck |

### Files to fix before delivery

- `red_panel` is at x = 1.985 in both uploaded worlds, but the tests used 1.99. With 1.985 as the reference the stop errors would be about 0.5 cm higher (still within ±3.05 cm).
