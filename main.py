import cv2
from tracker import *

video = cv2.VideoCapture('ducks.mp4')

tracker = EuclideanDistTracker()

#history means how many frames to consider for background subtraction
#varThreshold is the threshold for the intensity of the pixels 
object_detector = cv2.createBackgroundSubtractorMOG2(history=100, varThreshold=50, detectShadows=True)

while True:

    ret, frame = video.read() 
    height, width, _ = frame.shape

    #extract region of interest (find better values of y and x)
    roi = frame[200:800, 150:750]

    #object detecion
    mask = object_detector.apply(roi)
    _, mask = cv2.threshold(mask, 254, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)


    filtered_detections = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 1300:  # Adjust threshold as needed
            # Find the bounding box for the contour
            x, y, w, h = cv2.boundingRect(contour)
            # Check if the current contour is nested inside another contour
            is_nested = False
            for other_contour in contours:
                if other_contour is not contour:
                    if cv2.pointPolygonTest(other_contour, (x + w // 2, y + h // 2), False) == 1:
                        is_nested = True
                        break
            # If not nested inside another contour, consider it as a potential detection
            if not is_nested:
                filtered_detections.append([x, y, w, h])



    #object tracking
    boxes_ids = tracker.update(filtered_detections)
    for box_id in boxes_ids:
        x,y,w,h,id = box_id
        cv2.putText(roi, str(id), (x,y - 15), cv2.FONT_HERSHEY_PLAIN, 1, (255,0,0), 2)
        cv2.rectangle(roi, (x,y), (x+w, y+h), (0,255,0), 2)




    cv2.imshow('ROI', roi)
    cv2.imshow('Frame', frame)
    cv2.imshow('mask', mask)

    key = cv2.waitKey(1)  

    if key == 27:   #Esc to exit
        break

video.release()
cv2.destroyAllWindows()
