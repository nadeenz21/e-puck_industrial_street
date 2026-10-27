"""camera controller."""

#camera: save 13 frames (may change) showing
#the white line, blue and red panels.
#3-4 pictures in different poses (rotation/translation) so
#detection works from different angles and distances
#units: time in seconds, wheel velocity in rad/s

from controller import Robot

import os

#constants
First_Frame=.036

Frame_Interval=10

Stop_Time=125

e_puck=Robot()

basic_time_step=int(e_puck.getBasicTimeStep())

epuck_camera=e_puck.getDevice("camera")

epuck_camera.enable(basic_time_step) #Used it before the main loop

#wheels' motors settings

left_motor=e_puck.getDevice("left wheel motor")

right_motor=e_puck.getDevice("right wheel motor")

left_motor.setPosition(float("inf"))

right_motor.setPosition(float("inf"))

#when the left and right motors have the same velocity the robot drives straight

left_motor.setVelocity(2.5)

right_motor.setVelocity(2.5)


folder = r"C:\Users\neen\OneDrive\Desktop\epuck_frames"

n=0 #frame index(frame_n)

next_frame=First_Frame

#The main loop

while ( e_puck.step(basic_time_step) != -1):

   t=e_puck.getTime()

   if t>=next_frame :

      epuck_camera.saveImage(os.path.join(folder, f"frame_{n:02d}.png"),100)

      print("saved frame", n)

      n+=1

      next_frame+= Frame_Interval

   if  t> Stop_Time :

      left_motor.setVelocity(0)

      right_motor.setVelocity(0)
      
      break