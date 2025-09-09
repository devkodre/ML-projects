def calibrate(img, detected_point):
    #rx0 = (img.shape[0]//2 - detected_point[0])/img.shape[0]
    #rx0 = 1600/4032
    rx0 = (632-151)/1125
    return rx0

def coords(img, p1, p2, rx0):
    #dx = abs(p2[0] - img.shape[1]//2)
    dx = abs(p2[0] - p1[0])
    rx = dx/img.shape[1]
    z = rx0/rx
    x = 0
    dx0 = img.shape[1] * rx0
    dy = abs(p2[1] - img.shape[0]//2)
    y = dy/dx
    return x, y, z

