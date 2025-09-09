import cv2
import numpy as np

points = []
show = False

# Mouse callback function
def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))

cap = cv2.VideoCapture(0)

cv2.namedWindow('Polygon Creator')
cv2.setMouseCallback('Polygon Creator', mouse_callback)

while True:
    ret, frame = cap.read()

    for point in points:
        cv2.circle(frame, point, 5, (0, 255, 0), -1)

    if show and len(points) >= 3:
        pts = np.array(points, np.int32).reshape((-1, 1, 2))
        cv2.polylines(frame, [pts], isClosed=True, color=(0, 0, 255), thickness=2)
        #points = []  # Clear points after drawing the polygon
        #show = False

    cv2.imshow('Polygon Creator', frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('a'):
        show = not show
        

    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()



