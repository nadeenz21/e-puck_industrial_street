# Project Log

## 2026-10-22 - Building the environment

*Steps Completed*
- Developed the industrial_street environment in Webots (R2025a).
- The controller will be written using Python 3 and OpenCV for vision tasks.
- Environment components: 11x8 m arena, 8 m white line on a dark background, blue panel (time to slow down), red panel (time to stop), factory hall, warehouse, containers, pipe rack, barrels, finishing barrier.
- Robot used: e-puck with a 128x128 camera.

*Reason for Gray Environment*
- Gray (and white) are low saturation colors in contrast to the high saturation of the red and blue panels. Therefore, in the HSV color space, gray can be easily removed through saturation-based thresholding and only colored panels will remain.
- Then, hue is used to distinguish between red and blue colors.
- The white line is detected based on brightness: it is significantly brighter than the surrounding gray environment and the dark strip where the white line is located.
- Keeping all other colors neutral simplifies the thresholding and reduces the number of false positives.

*Future Work*
- Write a controller to read camera images and follow the white line.
- Detect red (slow down) and blue (stop) using HSV thresholding.
