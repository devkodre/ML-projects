#Dev Kodre
import sys
import cv2
import numpy as np
from rembg import remove 
from PIL import Image

# ---- Useful functions ----
fRegions = []
points = []
pts = []
ptsArray = []
polys = []
show = False
imgToggle = False
lastkey = 0
global t
t = 0

onCenters = []
offCenters = []
onRegions = []
offRegions = []
# Mouse callback function
def mouse_callback(event, x, y, flags, param):
    #print("clicked")
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))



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
    global t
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
        margin = 0.25

    thresh = int(maxVal * margin)
    t = thresh  

    print("Threshold is defined as %d" % (thresh))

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

def subtractImage(centersOn, centersOff, regionsOn, regionsOff):
    """
    Subtract lights detected when tree lights are off from lights detected when tree lights are on.
    Returns the final regions and centers after subtraction.
    """
    rc = [r for r in regionsOn]
    cc = [c for c in centersOn]
    for center, region in zip(centersOn, regionsOn):
        nextPoint = False
        x, y = region[0], region[1]
        for center2, region2 in zip(centersOff, regionsOff):
            if nextPoint:
                continue
            if x - 10 < region2[0] < x + 10 and y - 10 < region2[1] < y + 10:
                rc.remove(region)
                cc.remove(center)
                nextPoint = True

    return rc, cc

def point_in_polygon(point, polygon):
    """
    Check if a point is inside a polygon.
    Used to determine if a light is encapsulated by the user-drawn polygon.
    """
    num_vertices = len(polygon)
    x, y = point[0], point[1]
    inside = False

    p1 = polygon[0]

    for i in range(1, num_vertices + 1):
        p2 = polygon[i % num_vertices]

        if y > min(p1[1], p2[1]):
            if y <= max(p1[1], p2[1]):
                if x <= max(p1[0], p2[0]):
                    x_intersection = (y - p1[1]) * (p2[0] - p1[0]) / (p2[1] - p1[1]) + p1[0]

                    if p1[0] == p2[0] or x <= x_intersection:
                        inside = not inside

        p1 = p2

    return inside



if __name__ == '__main__':
    video_file = 0
    #video_file = "YOLO demo.mp4"

    #if video_file == 0:
        # do once once, create some images out of the video
       # grab_images(video_file, frame_inc=100, delay=100)

    #img = cv2.imread("600.jpg")
   # if img is not None:
        # Displays the image I ll be working with
    #    display_img(img, delay=100)
    #else:
     #   print("IMG not found !")
      #  sys.exit(0)

    ####
    # Starts image processing here 
    ####
    # Turns to one channel image
    
    cap = cv2.VideoCapture(video_file)
    cv2.namedWindow('Vid')
    cv2.setMouseCallback('Vid', mouse_callback)
    #input = Image.open("treeLights.jpeg") 
    #output = remove(input)
    #output.save("treeLightsRemBg.png") 

    while cap.isOpened():
    #while True:
        success, frame = cap.read()

        if cv2.waitKey(1) & 0xFF == ord("t"):
            imgToggle = not imgToggle

        if not imgToggle:    
            success, frame = True, cv2.imread("treeOn.png")
        if imgToggle:
            success, frame = True, cv2.imread("treeOff.png")
        #frame = cv2.blur(frame,(7, 7))


        if success:
            
            for point in points:
                cv2.circle(frame, point, 5, (t - 1, t - 1, t - 1), -1)

                #points = [] 
            #show = False
            key = cv2.waitKey(1) & 0xFF

            if key == ord('a') or key == ord("x"):
                show = not show
                lastkey = key

            grey_img = to_gray(frame)
            # Detect brightest point in image :
            thresh_img = extract_bright(grey_img)

            # We want to extract the elements left, and count their number
            led_img, regions = find_leds(thresh_img)
            #print(regions)
            
            if not fRegions or imgToggle:
                for r in regions:
                    cv2.rectangle(frame, (r[0], r[1]), (r[0]+r[2], r[1]+r[3]), color=(0, 255, 0), thickness=2)
            if fRegions and not imgToggle:
                print("on")
                for r in fRegions:
                    cv2.rectangle(frame, (r[0], r[1]), (r[0]+r[2], r[1]+r[3]), color=(0, 255, 0), thickness=2)

            #frame = cv2.resize(frame, (640,480))


            centers = leds_positions(regions)

            if not imgToggle:
                onCenters = centers
                print(len(onCenters))
                onRegions = regions

            if imgToggle:
                offCenters = centers
                print(len(offCenters))
                offRegions = regions
                fRegions, fCenters = subtractImage(onCenters, offCenters, onRegions, offRegions)

                #print("Total number of Leds found : %d !" % (len(onCenters) - len(offCenters)))
            #else: print("Total number of Leds found : %d !" % (len(centers)))
            #print("###")
            #print("Led positions :")
            #for c in centers:
                #print("x : %d; y : %d" % (c[0], c[1]))
            #print("###")
            #display_img(frame)
            if show and len(points) >= 3:
                #if a, detect everything outside polygon
                if lastkey == ord('a'):
                    pts = np.array(points, np.int32).reshape((-1, 1, 2))
                    cv2.fillPoly(frame, [pts], color=(0, 0, 0))

                    rc = [r for r in fRegions]
                    cc = [c for c in fCenters]
                    for c,r  in zip(fCenters, fRegions):
                        if point_in_polygon(c, points):
                            rc.remove(r)
                            cc.remove(c)
                    fRegions = rc
                    fCenters = cc
                    #if x, detect lights within polygon
                if lastkey == ord('x'):
                    pts = np.array(points, np.int32).reshape((-1, 1, 2))
                    cv2.fillPoly(frame, [pts], color=(t-1, t-1, t-1))

                    rc = []
                    cc = []
                    for c,r  in zip(fCenters, fRegions):
                        if point_in_polygon(c, points):
                            rc.append(r)
                            cc.append(c)
                    fRegions = rc
                    fCenters = cc
            

            if onCenters and offCenters:
                print("Total number of Leds found : %d !" % (len(fCenters)))


            display_img(frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break
        else:
            break

    cap.release()
    cv2.destroyAllWindows()