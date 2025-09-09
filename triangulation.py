import numpy as np
import cv2
from math import atan, tan, cos, sin
from numpy import array, cross
from numpy.linalg import norm, solve
import math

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
    margin = 0.7

    thresh = int(maxVal * margin)  # in pix value to be extracted
    print("Threshold is defined as %d" % (thresh))

    _, thresh_img = cv2.threshold(grey_img, thresh, 255, cv2.THRESH_BINARY)
    #cv2.waitKey(0)

    return thresh_img

def find_leds(thresh_img):
    contours, _ = cv2.findContours(thresh_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    regions = []
    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)
        regions.append((x, y, width, height))

    out_img = frame.copy()
    for x, y, width, height in regions:
        cv2.circle(out_img, (x + width // 2, y + height // 2), 2, (0, 255, 0), 2)

    return out_img, regions

def leds_positions(regions):
    centers = []
    for x, y, width, height in regions:
        centers.append([x + (width / 2), y + (height / 2)])

    return centers

if __name__ == '__main__':
    image1 = cv2.imread('front.jpeg')
    image2 = cv2.imread('side.jpeg')

    frame = image1
    
    grey_img = to_gray(frame)
    thresh_img = extract_bright(grey_img)
    led_img, regions = find_leds(thresh_img)
    # print('LED Count 1:',len(regions))
    cv2.imshow('LED 1', led_img)
    cv2.waitKey(0)
    
    frame = image2
    
    grey_img = to_gray(frame)
    thresh_img = extract_bright(grey_img)
    led_img2, regions2 = find_leds(thresh_img)
    # print('LED Count 2:',len(regions2))
    
    cv2.imshow('LED 2', led_img2)
    cv2.waitKey(0)
    
    ratio_horizontal = 1221
    ratio_vertical = 1239

    FOV = (0.7, 0.3)
    
    x1, y1, _, _ = regions[0]
    x2, y2, _, _ = regions2[0]
    
    print(x1, y1, x2, y2)

    print('2D points:', regions[0], regions2[0])
    print('3D point:', intersection((led_img.shape[1], led_img.shape[0]), FOV, [0, 1, 0], (x2,y2), (x1,y1)))
    print()
    
    # w = image1.shape[1]
    # h = image1.shape[0]
    
    # dist_between_images = 1
        
    # x_3d = 0
    # y_3d = ratio_horizontal * dist_between_images / (x2 - x1)
    # z_3d = (y2 - y1) * y_3d / ratio_vertical

    #print(x_3d, y_3d, z_3d)