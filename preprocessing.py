import cv2
import os

# Load images from the 'car_images' folder and append them into a list
file_name = 'car_images'
frame_files = sorted([os.path.join(file_name, f) for f in os.listdir(file_name)])

# Initialize the VideoWriter with the correct codec and frame size
output = 'car_tracking.mp4'
fourcc = cv2.VideoWriter_fourcc(*'XVID')  # Change to XVID for AVI format
frame_size = (1920, 1080)  # Update with the actual frame size

# Create VideoWriter object
out = cv2.VideoWriter(output, fourcc, 30, frame_size)

# Preprocessing function
def preprocess(frame):
    # Initialize the background subtractor
    bg_sub = cv2.createBackgroundSubtractorMOG2()

    # Apply background subtraction
    fg_mask = bg_sub.apply(frame)

    # Apply thresholding to remove shadows
    _, th = cv2.threshold(fg_mask, 244, 255, cv2.THRESH_BINARY)

    # Initialize x, y, w, h to zero
    x, y, w, h = 599, 270, 94, 114

    # Find contours
    contours, _ = cv2.findContours(th, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    for contour in contours:
        if cv2.contourArea(contour) < 100:
            continue

        # Get bounding box from contour
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    print(x,y,w,h)
    return frame, x, y, w, h  # Return x, y, w, h for object tracking



# Object tracking function
def track_objects(frame, x, y, w, h):
    # Initialize the tracker MOSSE
    tracker = cv2.legacy.TrackerMOSSE_create()

    # Initialize the object tracking
    ok = tracker.init(frame, (x, y, w, h))

    while ok:
        ok, bbox = tracker.update(frame)

        if ok:
            p1 = (int(bbox[0]), int(bbox[1]))
            p2 = (int(bbox[0] + bbox[2]), int(bbox[1] + bbox[3]))
            cv2.rectangle(frame, p1, p2, (0, 255, 0), 2)

    return frame  # Move the return statement here

# Process the frames
for frame_file in frame_files:
    frame = cv2.imread(frame_file)
    if frame is None:
        continue

    # Apply preprocessing
    preprocessed_frame = preprocess(frame)

    # Find x, y, w, h through preprocessing
    x, y, w, h = 599, 270, 94, 114

    # Apply object tracking
    tracked_frame = track_objects(preprocessed_frame, x, y, w, h)

    # Write the tracked frame to the output video
    out.write(tracked_frame)

out.release()