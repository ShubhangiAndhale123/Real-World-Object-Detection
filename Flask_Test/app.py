from flask import Flask, render_template, request, redirect, url_for, send_from_directory, Response, jsonify
from werkzeug.utils import secure_filename
from ultralytics import YOLO
import cv2
import os
import numpy as np
from PIL import Image
import subprocess  # Import subprocess to run another script
import json
from flask_cors import CORS
from datetime import datetime
from flask import url_for
import math
import cvzone
from flask import Response


app = Flask(__name__, template_folder='templates')

CORS(app)
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['PROCESSED_FOLDER'] = 'static/processed/'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'mp4', 'avi'}

# Load the YOLO model
model = YOLO('Yolo-Weight/yolov8l.pt')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


# @app.route('/')
# def index():
#     return render_template('index.html')

@app.route('/')
def index():
    # latest_image = get_latest_uploaded_image()
    # if latest_image:
    #     file_url = url_for('uploaded_file', filename=latest_image)
    # else:
    #     file_url = None
    # return render_template('index.html', file_url=file_url)
    
    latest_file = get_latest_uploaded_file()
    if latest_file:
        file_url = url_for('uploaded_file', filename=latest_file)
    else:
        file_url = None
    return render_template('index.html', file_url=file_url)

def get_latest_uploaded_file():
    upload_folder = app.config['UPLOAD_FOLDER']
    files = [f for f in os.listdir(upload_folder) if allowed_file(f)]
    if not files:
        return None
    files.sort(key=lambda x: os.path.getctime(os.path.join(upload_folder, x)), reverse=True)
    return files[0]


@app.route('/upload', methods=['POST', 'GET'])
def upload_file():
    if 'file' not in request.files:
        return redirect(request.url)

    file = request.files['file']

    if file.filename == '':
        return redirect(request.url)

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Append timestamp to the filename
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return redirect(url_for('uploaded_file', filename=filename))

    return redirect(request.url)


@app.route('/display')
def display():
    return render_template('display.html')

@app.route('/process/<filename>')
def process_file(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if filename.rsplit('.', 1)[1].lower() in ['mp4', 'avi']:
        return process_video(filepath)
    else:
        return process_image(filepath)

def process_image(filepath):
    img = Image.open(filepath)
    results = model(img)
    results.render()
    result_img = Image.fromarray(results.ims[0])
    result_img.save(filepath)
    return send_from_directory(app.config['uploaded_file'], os.path.basename(filepath))

def process_video(filepath):
    cap = cv2.VideoCapture(filepath)
    output_path = os.path.join(app.config['uploaded_file'], 'processed_' + os.path.basename(filepath))
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(output_path, fourcc, 20.0, (int(cap.get(3)), int(cap.get(4))))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        results = model(frame)
        results.render()
        out.write(results.ims[0])

    cap.release()
    out.release()
    return send_from_directory(app.config['uploaded_file'], 'processed_' + os.path.basename(filepath))

@app.route('/start_scanning', methods=['POST'])
def start_scanning():
    try:
        # Run the yolo-basics.py script
        subprocess.Popen(["python", "yolo-basics.py"])
        return jsonify({"status": "success", "message": "Image scanning started."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})
    
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return render_template('uploaded.html', filename=filename)

@app.route('/get_detection_results')
def get_detection_results():
    upload_folder = app.config['UPLOAD_FOLDER']
    # Find the latest processed image
    processed_images = sorted(
        [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if f.startswith("processed_")],
        key=lambda x: os.path.getctime(os.path.join(app.config['UPLOAD_FOLDER'], x)),
        reverse=True
    )

    if processed_images:
        latest_processed_image = processed_images[0]  # Get the most recent processed image
        return send_from_directory(app.config['UPLOAD_FOLDER'], latest_processed_image)

    return jsonify({"error": "No processed image available"})


def get_latest_uploaded_image():
    upload_folder = app.config['UPLOAD_FOLDER']
    # List all files in the upload directory
    files = [f for f in os.listdir(upload_folder) if allowed_file(f)]
    if not files:
        return None
    # Sort files by creation time in descending order
    files.sort(key=lambda x: os.path.getctime(os.path.join(upload_folder, x)), reverse=True)
    # Return the filename of the most recent file
    return files[0]


def generate_frames():
    cap = cv2.VideoCapture(0)  # Open the webcam
    cap.set(3, 1280)  # Set width
    cap.set(4, 720)   # Set height

    classNames = ["person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train", "truck", "boat",
                  "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
                  "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
                  "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", "kite", "baseball bat",
                  "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
                  "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
                  "carrot", "hot dog", "pizza", "donut", "cake", "chair", "sofa", "pottedplant", "bed",
                  "diningtable", "toilet", "tvmonitor", "laptop", "mouse", "remote", "keyboard", "cell phone",
                  "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors",
                  "teddy bear", "hair drier", "toothbrush", "fan", "squarebox"]
    

    while True:
        success, frame = cap.read()
        if not success:
            break

        results = model(frame, stream=True)
        for r in results:
            boxes = r.boxes
            for box in boxes:
                # Bounding box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Calculate width and height
                w, h = x2 - x1, y2 - y1

                # Draw bounding box
                cvzone.cornerRect(frame, (x1, y1, w, h))

                # Confidence score
                conf = math.ceil((box.conf[0] * 100)) / 100

                # Class name
                cls = int(box.cls[0])
                cvzone.putTextRect(frame, f'{classNames[cls]} {conf}', (max(0, x1), max(35, y1)), scale=0.9, thickness=2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

        def generate_frames():
            cap = cv2.VideoCapture(0)  # Open the webcam (0 is the default camera)
            while True:
                success, frame = cap.read()
                if not success:
                    break
                else:
                    # Perform object detection
                    results = model(frame)
                    results.render()
                    # Encode the frame in JPEG format
                    ret, buffer = cv2.imencode('.jpg', results.ims[0])
                    frame = buffer.tobytes()
                    # Yield the frame in byte format
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
            cap.release()

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/webcam')
def webcam():
    return render_template('video_feed.html')



if __name__ == '__main__':
    app.run(debug=True)
