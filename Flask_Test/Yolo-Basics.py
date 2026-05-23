import cv2
import os
from ultralytics import YOLO
from glob import glob

# Path to uploads directory
UPLOAD_FOLDER = "static/uploads/"

# Get the most recent uploaded image
image_files = sorted(glob(os.path.join(UPLOAD_FOLDER, "*")), key=os.path.getctime, reverse=True)

if not image_files:
    print("No images found!")
    exit()

latest_image = image_files[0]  # Get the latest uploaded image

# Load YOLO model
model = YOLO('Yolo-Weight/yolov8l.pt')

# Run YOLO detection
results = model(latest_image)

# Save the processed image
output_image_path = os.path.join(UPLOAD_FOLDER, "processed_" + os.path.basename(latest_image))
results[0].save(filename=output_image_path)

print(output_image_path)  # Print the file path for Flask to read
