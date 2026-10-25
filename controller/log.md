# log.md

Log for controller/camera.py (frame collection: white line, blue and red panels).

## Constants
- Camera: 128×128
- Wheel radius: r = 0.0205 m
- Max wheel speed (e-puck): ω_max = 6.28 rad/s
- Wheel speed: SPEED = 2.5 rad/s (must be ≤ ω_max)
- Linear speed: v = 0.05125 m/s

## Tunable
- Webots time step: Δt (print basic_time_step to know it)
- First_Frame, Frame_Interval, Stop_Time

## Data collection
- From the code: 13 frames (may change with First_Frame, Frame_Interval, Stop_Time)
- Manual: 3-5 pictures in different poses (rotation and translation changed from the scene tree)
- Content: white line, blue panel, red panel

## General formulas

### Linear speed
$$v = \omega \cdot r$$
- ω: wheel speed (rad/s), must be less than or equal to ω_max = 6.28
- r: wheel radius (m)

### Distance and time
$$d = v \cdot t \qquad t = \frac{d}{v}$$
- Units: v in m/s, t in seconds, d in meters
- Convert ms to s first: 35 ms = 0.035 s

### Wheel angle and setPosition
$$d = \theta \cdot r \qquad \theta = \frac{d}{r}$$
- setPosition(θ) takes an angle in radians (not a distance)
- With setPosition(float("inf")), the wheel spins forever at setVelocity(ω)
- Time to finish a target angle: $t = \theta / \omega$

## Next
- Run in Webots and record the real time step
- Decide First_Frame, Frame_Interval, Stop_Time
- Run the code to save the frames (13, may change)
- Take 3-5 manual pictures in different poses
- Check that the frames show the white line, blue panel and red panel
