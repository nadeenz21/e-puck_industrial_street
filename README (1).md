<!-- START OF UPLOAD INSTRUCTIONS: delete everything from here to END OF UPLOAD INSTRUCTIONS when all videos are uploaded -->
> ## HOW TO UPLOAD THE VIDEOS (temporary, delete this block when you finish)
>
> Each video goes in the section that explains it. In the README source, find the line `>>> UPLOAD HERE: drag the file ... <<<` and upload that video there.
>
> **On a computer**
> 1. Open this README on GitHub and click the pencil icon (Edit).
> 2. Find the line `>>> UPLOAD HERE: drag the file NAME.mp4 ... <<<` and click on the empty line under it.
> 3. Drag the video `NAME.mp4` from your computer into the text box.
> 4. Wait until a link like `https://github.com/user-attachments/assets/...` appears.
> 5. Delete the `>>> UPLOAD HERE` comment line. Keep a blank line above and below the new link.
> 6. Repeat for every video, check the **Preview** tab, then click **Commit changes**.
>
> **On a phone**
> 1. In the repo, open **Issues > New issue** and tap the attach icon to choose the video. Do not submit the issue.
> 2. Copy the `https://github.com/user-attachments/assets/...` link that appears.
> 3. Edit this README, paste the link on its own line (blank line above and below) under the right `>>> UPLOAD HERE` line, delete that line, and commit.
>
> **Rules**
> - Each video must be under 10 MB. Bigger videos: upload the original to Google Drive (Anyone with the link) and replace `PASTE_LINK_HERE` in the **Videos** table at the end of this file.
> - The files to upload: `curved_robot_world.mp4`, `camera_view_small.mp4`, `raw_vs_bilateral_small.mp4`, `mask_raw_vs_bilateral_small.mp4`, `blue_mask_small.mp4`, `red_mask_small.mp4`, `light_0_5.mp4`.
> - Also upload `curved_camera_view.gif` to the `media/` folder (it is shown at the top of this README).
<!-- END OF UPLOAD INSTRUCTIONS -->

# e-puck Industrial Street

An e-puck robot in [Webots](https://cyberbotics.com/) follows a white line in an industrial street using only its camera and OpenCV. It **slows down after detecting a blue panel** and **stops after a red panel**. The line is curved, and the robot steers with a P-controller. When the height of a panel in the camera image reaches a threshold, a timer starts; when the timer ends, the robot slows down (blue) or stops (red).

![Camera view with offset, speed and state](media/curved_camera_view.gif)

## Demo: whole run

The whole Webots world while the robot follows the line, slows down at the blue panel and stops at the red panel.

<!-- >>> UPLOAD HERE: drag the file curved_robot_world.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

## How it works

![Controller flow](docs/images/controller_flow.png)

*Left:* a 128x128 camera frame. The green box is the line ROI, the cyan box is the panels ROI, the yellow boxes are the detected panels, the blue line is the robot heading (ROI center) and the pink dot is the line centroid (`cx`). The robot turns until the dot reaches the blue line (offset = 0): offset > 0 means the line is to the right (turn right), offset < 0 means it is to the left (turn left).
*Right:* the flow chart of the controller (one iteration per Webots time step, `KP = 0.8`).

One iteration per Webots time step:

1. **Get image:** convert BGRA to BGR and smooth it with a bilateral filter.
2. **Get line offset:** crop a ROI, convert it to gray, threshold it, and compute the centroid of the white pixels. The offset is the normalized distance between the centroid and the ROI center, in [-1, 1].
3. **Panel logic (HSV):** find the largest blue and red blobs and measure their height. The blue panel starts a timer that ends in slow-down, and (after slowing down) the red panel starts a timer that ends in a stop.
4. **Calculate steer:** `steer = KP * offset`.
5. **Set motor speeds:** `left = v * (1 + steer)`, `right = v * (1 - steer)`, clamped to `MAX_SPEED`.

### Camera view

What the robot camera sees while it drives, with the line offset, the speed and the state drawn on the image. Watch the pink dot move toward the blue line as the robot steers.

<!-- >>> UPLOAD HERE: drag the file camera_view_small.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

### Image filter: with and without bilateral

The decisions depend on the panel height in pixels, so the panel edges must stay accurate. A bilateral filter (d=5, sigmaColor=50, sigmaSpace=50) smooths noise and keeps the edges. In each video the left side is **without** the filter and the right side is **with** it.

Camera view without and with the filter:

<!-- >>> UPLOAD HERE: drag the file raw_vs_bilateral_small.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

Line mask without and with the filter:

<!-- >>> UPLOAD HERE: drag the file mask_raw_vs_bilateral_small.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

### Panel masks

The white blob is the panel. It grows as the robot gets closer. When its height reaches the threshold, the timer starts.

**Blue mask** (32 px starts the slow-down timer):

<!-- >>> UPLOAD HERE: drag the file blue_mask_small.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

**Red mask** (41 px starts the stop timer):

<!-- >>> UPLOAD HERE: drag the file red_mask_small.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

## Repository layout

```text
e-puck_industrial_street/
├── README.md
├── main_log.md                      # main log of the whole project (dated)
├── controller/
│   ├── curved_controller.py         # curved line controller (this project)
│   ├── camera.py                    # straight line controller
│   ├── log_curvedline.md            # calibration log + tolerance tests (curved)
│   └── log.md                       # calibration log (straight)
├── environment/                     # Webots worlds (.wbt)
│   ├── industrial_street.wbt
│   ├── industrial_street-curved_line.wbt
│   └── shadow_tests/                # same world, transparency 0.4, 0.2 and 0
├── epuck_frames_curved_line/        # saved camera frames, curved world
├── epuck_frames_straight_line/      # saved camera frames, straight world
├── docs/
│   ├── light_shadow_speed_test_report.pdf
│   └── images/                      # flow chart, figures
└── media/
    └── curved_camera_view.gif       # animated camera view at the top of this README
```

## Run it

**Requirements:** Webots R2025a, Python with `opencv-python` (not the headless build) and `numpy`.

1. Clone the repository.
2. In Webots: **File > Open World** and choose `environment/industrial_street-curved_line.wbt`.
3. Create a Webots controller folder `controllers/curved_controller/`, copy `controller/curved_controller.py` into it, and make sure the `controller` field of the e-puck node is `curved_controller`.
4. Press play. The debug windows (camera view, line mask, blue mask, red mask) open automatically.

## Calibrated parameters

Every value is explained in the [calibration log](controller/log_curvedline.md).

| Parameter | Value |
|---|---|
| Image filter | Bilateral (d=5, sigmaColor=50, sigmaSpace=50) |
| Line ROI | rows 50-70 %, columns 20-80 % |
| Line threshold | gray > 165 |
| Panels ROI | rows 8-50 % |
| Panels HSV | Blue H 110-130, Red H 0-10 and 170-179, S 170-255, V 150-255 |
| `KP` | 0.8 |
| Panel height thresholds | Blue 32 px, Red 41 px |
| Approach distances | Blue 0.83 m, Red 0.61 m |
| `BASE_SPEED` / `SLOW_SPEED` | 5.0 / 3.0 rad/s |

## Tests

Three tests were run on the final code: a **light** test (different light levels), a **shadow** test (dark patches on the line) and a **speed** test (different `BASE_SPEED` values). In each test the position of the robot was read when it slowed down and when it stopped, and compared with the panel position using a tolerance of ±5 % of the approach distance (the distance the robot travels between the timer start and the action).

**Light factor 0.5 (the failed case).** The Blue Mask and Red Mask windows stay black and the console only prints `turn_left` / `turn_right`: the line mask is empty (the line pixels fall under gray 165), so the robot only rotates in place near the start, and the panel masks are empty too (the panel pixels fall under V 150), so there is no slow-down and no stop.

<!-- >>> UPLOAD HERE: drag the file light_0_5.mp4 into this line (edit mode), wait for the link, then delete this comment <<< -->
<!-- Optional original quality: [Original quality video (Google Drive)](PASTE_LINK_HERE) -->

Results in short: the light test passes from 0.55 to 3.0 and fails at 0.5 (the line and panel masks are empty, so the robot only rotates in place); the shadow test passes at 0.4, 0.2 and 0.0; the speed test passes at 2.0, 4.5 and 6.28 rad/s. The baseline is light 1.0 with `BASE_SPEED` / `SLOW_SPEED` = 5.0 / 3.0 in both tables.

The results, tables, charts and the explanation of the tolerance are not in this file. See the [test report](docs/light_shadow_speed_test_report.pdf) and the [calibration log, section 8](controller/log_curvedline.md#8-tolerance-tests-light-shadow-and-speed).

## Limitations and improvements

- **Open-loop timer.** The delay is `distance / (wheel_speed * wheel_radius)`, so it assumes the real speed equals the commanded speed. *Improvement:* closed loop, measuring the traveled distance with the wheel position sensors.
- **Fixed thresholds.** The gray and HSV thresholds do not adapt to the light. *Improvement:* adaptive thresholds.
- **Manual position reading.** The slow-down position was read by pausing the simulation by hand. *Improvement:* log the simulation time or position automatically when `slow_mode` becomes true.
- **Lost line.** If the line is lost (`offset = None`), the robot rotates in place toward the side where the line was last seen. This fallback was not tested.
- Everything was tested in simulation only, on one track.

## Documentation

- [Main log (whole project, dated)](main_log.md)
- [Test report (light, shadow, speed)](docs/light_shadow_speed_test_report.pdf)
- [Calibration log (curved line)](controller/log_curvedline.md)
- [Calibration log (straight line)](controller/log.md)

## Videos

All videos play in the README in the section shown below. The original-quality versions are on Google Drive.

| Video | What it shows | Plays in | Original quality |
|---|---|---|---|
| `curved_robot_world.mp4` | Whole run in the Webots world | [Demo: whole run](#demo-whole-run) | [Google Drive](PASTE_LINK_HERE) |
| `camera_view_small.mp4` | Camera view with offset, speed and state | [Camera view](#camera-view) | [Google Drive](PASTE_LINK_HERE) |
| `raw_vs_bilateral_small.mp4` | Camera view without and with the bilateral filter | [Image filter](#image-filter-with-and-without-bilateral) | [Google Drive](PASTE_LINK_HERE) |
| `mask_raw_vs_bilateral_small.mp4` | Line mask without and with the bilateral filter | [Image filter](#image-filter-with-and-without-bilateral) | [Google Drive](PASTE_LINK_HERE) |
| `blue_mask_small.mp4` | Blue panel mask during the approach | [Panel masks](#panel-masks) | [Google Drive](PASTE_LINK_HERE) |
| `red_mask_small.mp4` | Red panel mask during the approach | [Panel masks](#panel-masks) | [Google Drive](PASTE_LINK_HERE) |
| `light_0_5.mp4` | Light factor 0.5, the failed case | [Tests](#tests) | [Google Drive](PASTE_LINK_HERE) |

## References

- [Webots documentation](https://cyberbotics.com/doc/guide/index)
- [Robotics Simulation Labs, Lab 3: Vision-based Line-following Behavior](https://github.com/felipenmartins/Robotics-Simulation-Labs/tree/main/Lab3) (Felipe N. Martins)
- [michaelbarrett/object-detector](https://github.com/michaelbarrett/object-detector) (GitHub)
- [OpenCV-Python tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html)

## License

Add a license (for example MIT) or state that all rights are reserved.

<!-- In the Videos table: replace every PASTE_LINK_HERE with the Google Drive link of that video, or delete the 'Original quality' column if you do not use Drive.
-->

<!-- CHECK before publishing:
1. red_panel is at x = 1.985 in both uploaded worlds, but the tests used x = 1.99 (read from the scene tree). Save the worlds with 1.99.
2. The test report baseline now uses 5.0 / 3.0 like this README (light 1.0 = baseline). The controller file (curved_controller.py) uses 5 / 3, which matches.
3. Add the media files, the flow chart image and the three shadow worlds to the repository.
4. The flow chart image says docs/calibration_log_curved.md, but the README links controller/log_curvedline.md. Use one name. -->
