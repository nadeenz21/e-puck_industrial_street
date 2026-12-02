from controller import Robot
import cv2
import numpy as np


#CONSTANTS & CALIBRATED VALUES

#e_puck, from the Webots documentation
WHEEL_RADIUS = 0.0205 #in m
MAX_SPEED = 6.28  #maximum wheel speed in rad/s

#panels height thresholds in pixels 
BLUE_HEIGHT_THRESHOLD = 32
RED_HEIGHT_THRESHOLD = 41

#control
KP =.8
BASE_SPEED = 5
SLOW_SPEED = 3

#slow down & stop timing
#distance (in m) from the point where the panel height threshold is seen to the panel
BLUE_APPROACH_DISTANCE = 0.83
RED_APPROACH_DISTANCE = 0.61
#delay(in s)= distance(in m) / (wheel speed * wheel radius)
SLOW_DELAY_AFTER_BLUE = BLUE_APPROACH_DISTANCE / (BASE_SPEED * WHEEL_RADIUS)
STOP_DELAY_AFTER_RED = RED_APPROACH_DISTANCE / (SLOW_SPEED * WHEEL_RADIUS)


#WEBOTS SETUP
e_puck = Robot()

basic_time_step = int(e_puck.getBasicTimeStep())

#camera
epuck_camera = e_puck.getDevice("camera")

epuck_camera.enable(basic_time_step)

width = epuck_camera.getWidth()

height = epuck_camera.getHeight()

#motor
left_motor = e_puck.getDevice("left wheel motor")

right_motor = e_puck.getDevice("right wheel motor")

left_motor.setPosition(float("inf"))

right_motor.setPosition(float("inf"))

left_motor.setVelocity(0)

right_motor.setVelocity(0)

#OPENCV PART

#this function is for preprocessing the frames
def webots_image_2_BGR(epuck_camera):

    # the image is stored as raw data (bytes)
    bytes = epuck_camera.getImage()

    pixels = np.frombuffer(bytes, dtype=np.uint8)

    # reshape the data into array, each element is a pixel with 4 numbers (BGRA)
    img_array = np.reshape(pixels, (height, width, 4))

    # remove the 4th channel (alpha = transparency)
    bgr = img_array[:, :, :3]

    smoothed_bgr=cv2.bilateralFilter(bgr, 5, 50, 50)

    return smoothed_bgr


#line_following part

def detect_line_offset(frame, debug):

    roi_column_left = int(width * .20)

    roi_column_right = int(width * .80)

    roi_row_top = int(height * .50)

    roi_row_bottom = int(height * .70)

    # cropping the ROI using slicing
    ROI = frame[roi_row_top:roi_row_bottom, roi_column_left:roi_column_right]

    gray_roi = cv2.cvtColor(ROI, cv2.COLOR_BGR2GRAY)

    _, mask = cv2.threshold(gray_roi, 165, 255, cv2.THRESH_BINARY)

    moments = cv2.moments(mask)

    if moments["m00"] == 0:

        return None

    cx = int(moments["m10"] / moments["m00"])

    ROI_center = (roi_column_right - roi_column_left) / 2

    offset = cx - ROI_center

    normalized_offset = offset / ROI_center

    # draw ROI rectangle
    cv2.rectangle(debug, (roi_column_left, roi_row_top), (roi_column_right, roi_row_bottom), (0, 255, 0), 2)

    # draw centroid (cx)
    cv2.circle(debug, (cx + roi_column_left, roi_row_top + int((roi_row_bottom - roi_row_top) / 2)), 5, (100, 0, 255), -1)

    # draw ROI center
    ROI_center_x = int(ROI_center) + roi_column_left

    cv2.line(debug, (ROI_center_x, 0), (ROI_center_x, height), (255, 0, 0), 1)

    cv2.imshow("Mask", mask)

    return normalized_offset


# panels_detection_part

def largest_contour(mask):

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:

        return None

    largest = max(contours, key=cv2.contourArea)

    if cv2.contourArea(largest) < 4:  # reject noise

        return None

    return largest

def blob_height(mask, debug,color, panels_row_top):

    blob = largest_contour(mask)

    if blob is None:

        return 0

    x, y, w, h = cv2.boundingRect(blob)

    # panels_row_top because the mask was computed on the cropped ROI
    cv2.rectangle(debug, (x, y + panels_row_top), (x + w - 1, y + panels_row_top + h - 1), color, 1)

    return h

def get_panel_masks_and_heights(frame, debug):

    panels_row_top = int(height * .08)

    panels_row_bottom = int(height * .50)

    panels_roi = frame[panels_row_top:panels_row_bottom, :]

    hsv_roi = cv2.cvtColor(panels_roi, cv2.COLOR_BGR2HSV)

    blue = cv2.inRange(hsv_roi, (110, 170, 150), (130, 255, 255))

    red1 = cv2.inRange(hsv_roi, (0, 170, 150), (10, 255, 255))

    red2 = cv2.inRange(hsv_roi, (170, 170, 150), (179, 255, 255))

    red = cv2.bitwise_or(red1, red2)

    cv2.imshow("Blue Mask", blue)

    cv2.imshow("Red Mask", red)

    blue_height = blob_height(blue, debug, (0, 255, 255), panels_row_top)

    red_height = blob_height(red, debug, (0, 255, 255), panels_row_top)

    return blue, red, blue_height, red_height



#STATE VARIABLES
left_speed = 0
right_speed = 0
last_offset = 0
slow_mode = False
stopped= False
red_threshold_time=None #simulation time when the red panel first reaches its threshold
blue_threshold_time=None #simulation time when the blue panel first reaches its threshold


#THE MAIN LOOP

while e_puck.step(basic_time_step) != -1:

    now = e_puck.getTime()

    smoothed_frame = webots_image_2_BGR(epuck_camera)

    debug = smoothed_frame.copy()

    offset = detect_line_offset(smoothed_frame, debug)

    blue_mask, red_mask, blue_height, red_height = get_panel_masks_and_heights(smoothed_frame, debug)

    cv2.imshow("Camera View", debug)

    cv2.waitKey(1)


    #timers
    if blue_threshold_time is None and blue_height >= BLUE_HEIGHT_THRESHOLD:

       blue_threshold_time = now

    if blue_threshold_time is not None and not slow_mode:

       if now - blue_threshold_time >= SLOW_DELAY_AFTER_BLUE:

         slow_mode = True

    if slow_mode and not stopped and red_threshold_time is None:

        if red_height >= RED_HEIGHT_THRESHOLD:

          red_threshold_time = now

    if red_threshold_time is not None and not stopped:

        if now - red_threshold_time >= STOP_DELAY_AFTER_RED:

          stopped = True

    #speed
    if stopped :

        speed = 0

        print("current_action = stop")

    elif slow_mode:

        speed = SLOW_SPEED

        print("current_action = slow_down")

    else:

        speed = BASE_SPEED


    #steering
    if offset is None:
    
        print("current_action = search for the proper direction")

        if last_offset >= 0:
                direction = 1
        else:
                direction = -1

        left_speed = speed * 0.5 * direction
        right_speed = -speed * 0.5 * direction

    #Theoretically, zero offset means the line is centered—so just drive forward      
    elif offset ==0:

        print("current_action = forward")
        left_speed = speed
        right_speed = speed

    elif offset > 0:

        print("current_action = turn_right")
        steer = KP * offset
        left_speed = speed * (1 + steer)
        right_speed = speed * (1 - steer)

    else:

        print("current_action = turn_left")
        steer = KP * offset
        left_speed = speed * (1 + steer)
        right_speed = speed * (1 - steer)

    if offset is not None:

        last_offset= offset

    limited_left_speed = max(-MAX_SPEED, min(MAX_SPEED, left_speed))
    limited_right_speed = max(-MAX_SPEED, min(MAX_SPEED, right_speed))

    left_motor.setVelocity(limited_left_speed)
    right_motor.setVelocity(limited_right_speed)


cv2.destroyAllWindows()
