#Dev Kodre
import sys; args = sys.argv[1:]

import numpy as np
import cv2
import math
from math import atan, tan, cos, sin
from numpy import array, cross
from numpy.linalg import norm, solve
from PIL import Image
import time
from sklearn.cluster import KMeans

# Global variables
polygon_points = []
drawing = False  # True if mouse is pressed
GROUP_SIZE = 8
labels = []

def coords(img, p1, p2, rx0=(632-151)/1125):
    """
    Calculate 3D coordinates from 2D image points based on the known displacement between two images.
    
    Parameters:
        - img: Image used for calculating the coordinates
        - p1: First 2D point (x, y) in the image
        - p2: Second 2D point (x, y) in the image
        - rx0: Default value of rx0, calculated from image dimensions
    
    Returns:
        - x, y, z: 3D coordinates of the point
    """
    dx = abs(p2[0] - p1[0])  # Horizontal pixel distance between points
    rx = dx / img.shape[1]   # Horizontal ratio of pixel distance to image width
    z = rx0 / rx             # Calculating the scaling factor for z

    # Calculating the x and y coordinates based on pixel distances
    x = 0
    dx0 = img.shape[1] * rx0
    dy = abs(p2[1] - img.shape[0] // 2)
    y = dy / dx

    return x, y, z


def is_circle(contour, circularity_threshold=0.25):
    """
    Check if a contour resembles a circle.
    """
    perimeter = cv2.arcLength(contour, True)
    area = cv2.contourArea(contour)
    if perimeter == 0:
        return False
    circularity = 4 * np.pi * area / (perimeter * perimeter)
    return circularity > circularity_threshold

def draw_polygon(event, x, y, flags, param):
    """
    Interactive function to draw a polygon using mouse clicks and movement.
    
    Parameters:
        - event: Mouse event (e.g., click, movement)
        - x, y: Coordinates of the mouse cursor
        - flags, param: Additional parameters for OpenCV events
    """
    global polygon_points, drawing, image

    if event == cv2.EVENT_LBUTTONDOWN:
        polygon_points.append([x, y]) 

def init_video(video_file):
    capture = cv2.VideoCapture('vid.mp4')
    if capture.isOpened():
        nFrames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = capture.get(cv2.CAP_PROP_FPS)
        if fps != 0:
            print('Num. Frames = ', nFrames)
            print('Frame Rate = ', fps, ' frames per sec')

            print('----')

            return capture
        else:
            return None
    else:
        return None

def display_img(img, delay=1000):
    cv2.imshow("Vid", img)
    cv2.waitKey(delay)

def display_video(my_video, frame_inc=100, delay=100):
    cpt = 0
    ret, img = my_video.read()

    if img is not None:
        cv2.namedWindow("Vid", cv2.WINDOW_AUTOSIZE)
    else:
        return None

    nFrames = int(my_video.get(cv2.CAP_PROP_FRAME_COUNT))
    while cpt < nFrames:
        for _ in range(frame_inc):
            ret, img = my_video.read()
            cpt += 1

        cv2.imshow("Vid", img)
        cv2.waitKey(delay)

def to_gray(img):
    
    grey_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    return grey_img

def grey_histogram(img, nBins=64):
    
    hist_size = [nBins]
    h_ranges = [0, 255]
    hist = cv2.calcHist([img], [0], None, hist_size, h_ranges)

    return hist

def extract_bright(grey_img, histogram=False):
    
    maxVal = cv2.minMaxLoc(grey_img)[1]
    print("Brightest pixel val is %d" % (maxVal))

    # margin = 0.04
    margin = 0.275

    thresh = int(maxVal * margin)  # in pix value to be extracted
    print("Threshold is defined as %d" % (thresh))

    _, thresh_img = cv2.threshold(grey_img, thresh, 255, cv2.THRESH_BINARY)
    #cv2.waitKey(0)

    return thresh_img

def find_leds(thresh_img, polygon, processed):
    contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    regions = []
    full_regions = []
    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)
        if cv2.pointPolygonTest(polygon, (x, y), False) > 0 or cv2.pointPolygonTest(polygon, (x + width, y + height), False) > 0:
        # if 1:
            regions.append((x, y, width, height))
        full_regions.append((x, y, width, height))

    out_img = frame.copy()
    for x, y, width, height in regions:
        cv2.circle(out_img, (x + width // 2, y + height // 2), 2, (0, 255, 0), 2)
    
    out_img2 = frame.copy()
    for x, y, width, height in full_regions:
        cv2.circle(out_img2, (x + width // 2, y + height // 2), 2, (0, 255, 0), 2)

    return out_img, out_img2, regions, full_regions

def leds_positions(regions):
    centers = []
    for x, y, width, height in regions:
        centers.append([x + (width / 2), y + (height / 2)])

    return centers

def intersection(size, FOV, displacement, v1, v2):
    def cartesian(p, phi, theta):
        return (p * cos(phi) * cos(theta), p * cos(phi) * sin(theta), p * sin(phi))
    
    X, Y = size
    T, P = FOV
    A = X / tan(T / 2) / 2
    B = Y / tan(P / 2) / 2

    x1, y1 = v1
    x2, y2 = v2

    x1 = x1 - X/2
    y1 = -y1 + Y/2
    x2 = x2 - X/2
    y2 = -y2 + Y/2

    t1 = -atan(x1 / A)
    p1 = atan(y1 / B)
    t2 = -atan(x2 / A)
    p2 = atan(y2 / B)

    XA0 = array([0, 0, 0])

    XB0 = XA0 + array(displacement)
    
    UA = array(cartesian(1, p1, t1))
    UB = array(cartesian(1, p2, t2))
    UC = cross(UB, UA) 
    UC /= norm(UC)
    # print(UA, UB)

    RHS = XB0 - XA0
    LHS = array([UA, -UB, UC]).T
    t1, t2, t3 = solve(LHS, RHS)

    return tuple((XA0 + t1 * UA + XB0 + t2 * UB) / 2)

if __name__ == '__main__':
    # Read the input images
    image1 = cv2.imread(args[0])
    image1 = cv2.resize(image1, (1080, 720))  # Resize image if needed
    og_image1 = image1.copy()
    
    image2 = cv2.imread(args[1])
    image2 = cv2.resize(image2, (image1.shape[1], image1.shape[0]))  # Resize image2 to match image1
    og_image2 = image2.copy()
    
    temp_image1 = image1.copy()
    temp_image2 = image2.copy()

    # Set up mouse event for drawing polygon on image1
    cv2.namedWindow("Image")
    cv2.setMouseCallback("Image", draw_polygon)

    while True:
        # Draw the polygon interactively on image1
        for point in polygon_points:
            cv2.circle(temp_image1, point, 5, (0, 255, 255), -1)
        cv2.imshow("Image", temp_image1)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("d"):
            # Close the polygon drawing and create a mask based on the polygon
            cv2.destroyAllWindows()
            temp_image1 = temp_image1.copy()
            stencil = np.zeros(temp_image1.shape).astype(temp_image1.dtype)
            polygon = np.array(polygon_points)
            
            # Create a mask for the polygon
            for i in range(temp_image1.shape[0]):
                for j in range(temp_image1.shape[1]):
                    if cv2.pointPolygonTest(polygon, (j, i), False) < 0:
                        temp_image1[i, j] = [0, 0, 0]  # Set pixel outside polygon to black
            
            cv2.polylines(temp_image1, [polygon], True, (0, 255, 0), 2)  # Draw the polygon
            
            break
    
    # Apply the polygon mask to image1
    if polygon_points:
        for i in range(image1.shape[0]):
            for j in range(image1.shape[1]):
                if cv2.pointPolygonTest(polygon, (j, i), False) < 0:
                    image1[i, j] = [0, 0, 0]  # Set pixel outside polygon to black
    
    frame = og_image1
    
    # Extract bright regions from image1
    grey_img = to_gray(frame)
    thresh_img = extract_bright(grey_img)
    led_img, full_img, regions, full_regions = find_leds(thresh_img, polygon, extract_bright(to_gray(image1)))
    regions.sort(key=lambda x: x[0])  # Sort regions based on x-coordinate
    print('LED Count:', len(regions))

    # Add labels to the LEDs for identification
    i = 0
    for led in regions:
        cv2.putText(led_img, str(i), (led[0] + 5, led[1]), cv2.FONT_HERSHEY_COMPLEX, 0.45, (255, 0, 255), 2)
        labels.append(led)
        i += 1

    cv2.imshow('LED 1', led_img)
    cv2.waitKey(0)
    
    # Clear the drawn polygon points
    cv2.destroyAllWindows()
    polygon_points = []
    
    # Set up mouse event for drawing polygon on image2
    cv2.namedWindow("Image")
    cv2.setMouseCallback("Image", draw_polygon)

    while True:
        # Draw the polygon interactively on image2
        for point in polygon_points:
            cv2.circle(temp_image2, point, 5, (0, 255, 255), -1)
        cv2.imshow("Image", temp_image2)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("d"):
            # Close the polygon drawing and create a mask based on the polygon
            cv2.destroyAllWindows()
            temp_image2 = temp_image2.copy()
            stencil = np.zeros(temp_image2.shape).astype(temp_image2.dtype)
            polygon = np.array(polygon_points)
            
            # Create a mask for the polygon
            for i in range(temp_image2.shape[0]):
                for j in range(temp_image2.shape[1]):
                    if cv2.pointPolygonTest(polygon, (j, i), False) < 0:
                        temp_image2[i, j] = [0, 0, 0]  # Set pixel outside polygon to black
            
            cv2.polylines(temp_image2, [polygon], True, (0, 255, 0), 2)  # Draw the polygon
            
            break

    # Apply the polygon mask to image2
    if polygon_points:
        for i in range(image2.shape[0]):
            for j in range(image2.shape[1]):
                if cv2.pointPolygonTest(polygon, (j, i), False) < 0:
                    image2[i, j] = [0, 0, 0]  # Set pixel outside polygon to black
    
    frame = og_image2
    
    # Extract bright regions from image2
    grey_img = to_gray(frame)
    thresh_img = extract_bright(grey_img)
    led_img2, full_img2, regions2, full_regions2 = find_leds(thresh_img, polygon, extract_bright(to_gray(image2)))
    regions2.sort(key=lambda x: x[0])  # Sort regions based on x-coordinate
    print('LED Count:', len(regions2))
    
    # Pair LEDs from two images for triangulation
    pairs = []
    for rightGroup, leftGroup in zip([regions[i:i + GROUP_SIZE] for i in range(0, len(regions), GROUP_SIZE)],
                                     [regions2[i:i + GROUP_SIZE] for i in range(0, len(regions2), GROUP_SIZE)]):
        rightGroup.sort(key=lambda v: v[1])  # Sort right group by y-coordinate
        leftGroup.sort(key=lambda v: v[1])   # Sort left group by y-coordinate
        pairs += [(right, left) for right, left in zip(rightGroup, leftGroup)]  # Pair LEDs

    # Add labels to paired LEDs for identification
    for pair in pairs:
        right = pair[0]
        left = pair[1]

        l = labels.index(right)  # Get label index of the right LED
        cv2.putText(led_img2, str(l), (left[0] + 5, left[1]), cv2.FONT_HERSHEY_COMPLEX, 0.45, (255, 0, 255), 2)

    cv2.imshow('LED 2', led_img2)
    cv2.waitKey(0)
    
    # Calculate 3D coordinates for paired LEDs and display
    FOV = (1.2 * 1.211, 1)  # Field of View (FOV) in radians
    dist_between_images = float(args[2])  # Distance between the two images
    print()
    for pair in pairs:
        print('2D points:', pair[0][:2], pair[1][:2])  # Display 2D points of pair
        print('3D point:', coords(image1, pair[0][:2], pair[1][:2]))  # Calculate and display 3D coordinates
        print()

    
    # w = image1.shape[1]
    # h = image1.shape[0]
    
    # print(w,h)
    
    # dist_between_images = 1
    # dist_between_images = float(input("Distance between images (in feet): "))
        
    # x_3d = 0
    # y_3d = abs(ratio_horizontal * dist_between_images / (x2 - x1))
    # z_3d = (y2 - y1) * y_3d / ratio_vertical

    # print(x_3d, y_3d, z_3d)