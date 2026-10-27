"""camera_curved_line controller."""

# this code takes one picture per run from a manually selected
# robot pose.
# For each pose: I manually set translation, rotation,
# changed n, saved the Python file, pressed Play, then Reset.
# Alert: Do not save the world after changing the pose.

from controller import Robot

import os

n=20
e_puck=Robot()

basic_time_step=int(e_puck.getBasicTimeStep())

epuck_camera=e_puck.getDevice("camera")

epuck_camera.enable(basic_time_step) 

e_puck.step(basic_time_step)

folder = r"C:\Users\neen\OneDrive\Desktop\epuck_frames_curved"

epuck_camera.saveImage(os.path.join(folder, f"frame_{n:02d}.png"),100)

print("saved frame", n)
