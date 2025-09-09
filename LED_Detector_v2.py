import sys
import cv2
import numpy as np
from rembg import remove 
from PIL import Image

# ---- Useful functions ----

polygons = []  # List to store multiple polygons
current_polygon = []  # List to store the points of the current polygon
show = False
imgToggle = False

onCenters = []
offCenters = []

# Mouse callback function
def mouse_callback(event, x, y, flags, param):
    global current_polygon

    if event == cv2.EVENT_LBUTTONDOWN:
        current_polygon.append((x, y))

def reset_current_polygon():
    global current_polygon
    current_polygon = []




def init_video(video_file):
    """
    Given the name of the video, prepares the stream and checks that everything works as attended
    """
    capture = cv2.VideoCapture(video_file)

    nFrames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = capture.get(cv2.CAP_PROP_FPS)
    if fps != 0:
        waitPerFrameInMillisec = int(1 / fps * 1000 / 1)

        print('Num. Frames = ', nFrames)
        print('Frame Rate = ', fps, ' frames per sec')

        print('----')

        return capture
    else:
        return None

def display_img(img):
    """
    One liner that displays the given image on screen
    """
    cv2.imshow("Vid", img)
    #cv2.waitKey(delay)

def display_video(my_video, frame_inc=100, delay=1):
    """
    Displays frames of the video in a dumb way.
    Used to see if everything is working fine
    my_video = cvCapture object
    frame_inc = Nmber of increments between each frame displayed
    delay = time delay between each image 
    """
    cpt = 0
    _, img = my_video.read()

    if img is not None:
        cv2.namedWindow("Vid", cv2.WINDOW_AUTOSIZE)
    else:
        return None

    nFrames = int(my_video.get(cv2.CAP_PROP_FRAME_COUNT))
    while cpt < nFrames:
        for _ in range(frame_inc):
            _, img = my_video.read()
            cpt + 1

        cv2.imshow("Vid", img)
        cv2.waitKey(delay)

def grab_images(video_file, frame_inc=100, delay=1):
    """
    Walks through the entire video and save image for each increment
    """
    my_video = init_video(video_file)
    if my_video is not None:
        # Display the video and save evry increment frames
        cpt = 0
        _, img = my_video.read()

        if img is not None:
            cv2.namedWindow("Vid", cv2.WINDOW_AUTOSIZE)
        else:
            return None

        nFrames = int(my_video.get(cv2.CAP_PROP_FRAME_COUNT))
        while cpt < nFrames:
            for _ in range(frame_inc):
                _, img = my_video.read()
                cpt += 1

            cv2.imshow("Vid", img)
            out_name = "data/output/" + str(cpt) + ".jpg"
            cv2.imwrite(out_name, img)
            print(out_name, str(nFrames))
            cv2.waitKey(delay)
    else:
        return None

def to_gray(img):
    """
    Converts the input in grey levels
    Returns a one channel image
    """
    grey_img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    return grey_img

def grey_histogram(img, nBins=64):
    """
    Returns a one dimension histogram for the given image
    The image is expected to have one channel, 8 bits depth
    nBins can be defined between 1 and 255 
    """
    hist_size = [nBins]
    h_ranges = [0, 255]
    hist = cv2.calcHist([img], [0], None, hist_size, h_ranges)

    return hist

def extract_bright(grey_img, histogram=False):
    """
    Extracts brightest part of the image.
    Expected to be the LEDs (provided that there is a dark background)
    Returns a Thresholded image
    histgram defines if we use the hist calculation to find the best margin
    """
    # Searches for image maximum (brightest pixel)
    # We expect the LEDs to be brighter than the rest of the image
    minVal, maxVal, _, _ = cv2.minMaxLoc(grey_img)
    #print("Brightest pixel val is %d" % (maxVal))

    # We retrieve only the brightest part of the image
    # Here is use a fixed margin (80%), but you can use hist to enhance this one    
    if 0:
        ## Histogram may be used to wisely define the margin
        # We expect a huge spike corresponding to the mean of the background
        # and another smaller spike of bright values (the LEDs)
        hist = grey_histogram(img, nBins=64)
        hminValue, hmaxValue, hminIdx, hmaxIdx = cv2.minMaxLoc(hist)
        margin = 0  # statistics to be calculated using hist data    
    else:
        margin = 0.3

    thresh = int(maxVal * margin)  # in pix value to be extracted
    #thresh = 210
    #print("Threshold is defined as %d" % (thresh))

    _, thresh_img = cv2.threshold(grey_img, thresh, 255, cv2.THRESH_BINARY)

    return thresh_img

def find_leds(thresh_img):
    """
    Given a binary image showing the brightest pixels in an image, 
    returns a result image, displaying found leds in a rectangle
    """
    contours, _ = cv2.findContours(thresh_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    regions = []
    for contour in contours:
        pts = [pt[0] for pt in contour]
        x, y = zip(*pts)
        min_x, min_y = min(x), min(y)
        width, height = max(x) - min_x + 1, max(y) - min_y + 1
        regions.append((min_x, min_y, width, height))

    out_img = cv2.cvtColor(thresh_img, cv2.COLOR_GRAY2BGR)
    for x, y, width, height in regions:
        pt1 = (x, y)
        pt2 = (x + width, y + height)
        color = (0, 0, 255)
        cv2.rectangle(out_img, pt1, pt2, color, 2)

    return out_img, regions

def leds_positions(regions):
    """
    Function using the regions in input to calculate the position of found leds
    """
    centers = []
    for x, y, width, height in regions:
        centers.append([x + (width / 2), y + (height / 2)])

    return centers
    # ... (unchanged)

if __name__ == '__main__':
    video_file = 0

    cap = cv2.VideoCapture(video_file)
    cv2.namedWindow('Vid')
    cv2.setMouseCallback('Vid', mouse_callback)

    while cap.isOpened():
        success, frame = cap.read()

        if cv2.waitKey(1) & 0xFF == ord("t"):
            imgToggle = not imgToggle

        if not imgToggle:    
            success, frame = True, cv2.imread("treeOn.png")
        if imgToggle:
            success, frame = True, cv2.imread("treeOff.png")

        if success:
            for polygon in polygons:
                cv2.fillPoly(frame, [polygon], color=(0, 0, 0))

            for point in current_polygon:
                cv2.circle(frame, point, 5, (50, 50, 50), -1)

            key = cv2.waitKey(1) & 0xFF

            if key == ord('a'):
                show = not show
                if show:
                    # Start a new polygon
                    reset_current_polygon()

            grey_img = to_gray(frame)
            thresh_img = extract_bright(grey_img)

            led_img, regions = find_leds(thresh_img)

            for r in regions:
                cv2.rectangle(frame, (r[0], r[1]), (r[0]+r[2], r[1]+r[3]), color=(0, 255, 0), thickness=2)

            display_img(frame)

            centers = leds_positions(regions)

            if not imgToggle:
                onCenters = centers
            if imgToggle:
                offCenters = centers

            if onCenters and offCenters:
                print("Total number of Leds found : %d !" % (len(onCenters) - len(offCenters)))

            if cv2.waitKey(1) & 0xFF == 27:
                break
        else:
            break

    cap.release()
    cv2.destroyAllWindows()
