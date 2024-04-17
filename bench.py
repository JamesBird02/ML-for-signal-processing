import cv2 as cv

'''
Program that takes video of moving arm, and detects and tracks the hand
using background subtraction and meanshift tracking

'''

cap = cv.VideoCapture('fyp_exp.mp4')

# Create a background subtractor object with mixtue of gaussian method
bg_subtractor = cv.createBackgroundSubtractorMOG2(history=400, varThreshold=500.0, detectShadows=True)

# Initialize variables for MeanShift tracking
track_window = None
roi_hist = None
term_crit = None

while cap.isOpened():
    ret, frame = cap.read()

    if not ret:
        break

    # Apply background subtraction to get foreground mask
    fgmask = bg_subtractor.apply(frame)

    #remove noise
    fgmask = cv.morphologyEx(fgmask, cv.MORPH_OPEN, cv.getStructuringElement(cv.MORPH_ELLIPSE, (4, 4)))

    fgmask = cv.dilate(fgmask, None, iterations=2)

    _, fgmask_thresh = cv.threshold(fgmask, 100, 255, cv.THRESH_BINARY)  # Adjust threshold value

    # Find contours in the foreground mask
    contours, _ = cv.findContours(fgmask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    contours = [cnt for cnt in contours if cv.contourArea(cnt) > 300 and cv.contourArea(cnt) < 4000]


    # If contours are found, proceed with hand detection
    if contours:
        # Get the largest contour (assuming it represents the hand)
        hand_contour = max(contours, key=cv.contourArea)
        
        # Calculate the bounding rectangle around the hand
        x, y, w, h = cv.boundingRect(hand_contour)
        
        # Draw the bounding rectangle around the hand on the original frame
        cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # Update the tracking window and region of interest (ROI) histogram
        track_window = (x, y, w, h)
        roi = frame[y:y + h, x:x + w]
        roi_hsv = cv.cvtColor(roi, cv.COLOR_BGR2HSV)
        roi_hist = cv.calcHist([roi_hsv], [0], None, [180], [0, 180])
        cv.normalize(roi_hist, roi_hist, 0, 255, cv.NORM_MINMAX)
        term_crit = (cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 10, 1)

        # Apply meanshift to track the hand
        if track_window and roi_hist is not None:
            hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
            dst = cv.calcBackProject([hsv], [0], roi_hist, [0, 180], 1)
            ret, track_window = cv.meanShift(dst, track_window, term_crit)

            # Draw a rectangle around the tracked hand
            x, y, w, h = track_window
            cv.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

    # Display the frames
    cv.imshow('Hand Detection and Tracking', frame)

    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv.destroyAllWindows()
