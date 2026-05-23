// document.addEventListener("DOMContentLoaded", function () {
//     const fileInput = document.querySelector('input[type="file"]');
//     const detectionBox = document.getElementById("detection-box");

//     fileInput.addEventListener("change", async function (event) {
//         const file = event.target.files[0];

//         if (file && file.type.startsWith("video/")) {
//             const video = document.createElement("video");
//             video.controls = true;
//             video.width = 500;
//             video.style.borderRadius = "10px";

//             const objectURL = URL.createObjectURL(file);
//             video.src = objectURL;

//             detectionBox.innerHTML = ""; // Clear previous content
//             detectionBox.appendChild(video);

//             // Load the COCO-SSD model
//             const model = await cocoSsd.load();

//             video.addEventListener('loadeddata', () => {
//                 // Ensure the video is loaded before processing
//                 detectFrame(video, model);
//             });
//         } else {
//             detectionBox.innerHTML = "<p>Please select a valid video file.</p>";
//         }
//     });

//     async function detectFrame(video, model) {
//         const canvas = document.createElement('canvas');
//         const ctx = canvas.getContext('2d');
//         canvas.width = video.videoWidth;
//         canvas.height = video.videoHeight;
//         detectionBox.appendChild(canvas);

//         video.play();

//         function renderFrame() {
//             if (video.paused || video.ended) {
//                 return;
//             }
//             ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
//             model.detect(canvas).then(predictions => {
//                 // Clear previous predictions
//                 ctx.clearRect(0, 0, canvas.width, canvas.height);
//                 ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
//                 predictions.forEach(prediction => {
//                     // Draw bounding boxes
//                     ctx.beginPath();
//                     ctx.rect(...prediction.bbox);
//                     ctx.lineWidth = 2;
//                     ctx.strokeStyle = 'red';
//                     ctx.fillStyle = 'red';
//                     ctx.stroke();
//                     // Draw labels
//                     ctx.fillText(
//                         `${prediction.class} (${(prediction.score * 100).toFixed(2)}%)`,
//                         prediction.bbox[0],
//                         prediction.bbox[1] > 10 ? prediction.bbox[1] - 5 : 10
//                     );
//                 });
//             });
//             requestAnimationFrame(renderFrame);
//         }
//         renderFrame();
//     }
// });

// video.addEventListener('loadedmetadata', () => {
//     console.log('Video metadata loaded.');
//     // Additional code to handle video playback
// });

document.addEventListener("DOMContentLoaded", function () {
    const fileInput = document.querySelector('input[type="file"]');
    const detectionBox = document.getElementById("detection-box");

    fileInput.addEventListener("change", function (event) {
        const file = event.target.files[0];

        if (file && file.type.startsWith("video/")) {
            const video = document.createElement("video");
            video.controls = true;
            video.width = 500;
            video.style.borderRadius = "10px";

            const objectURL = URL.createObjectURL(file);
            video.src = objectURL;

            detectionBox.innerHTML = ""; // Clear previous content
            detectionBox.appendChild(video);
        } else {
            detectionBox.innerHTML = "<p>Please select a valid video file.</p>";
        }
    });
});

function uploadAndProcessVideo(file) {
    const formData = new FormData();
    formData.append("file", file);

    fetch("/upload_and_scan", {
        method: "POST",
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Display processed video
            detectionBox.innerHTML = `
                <video controls width="500" style="border-radius: 10px;">
                    <source src="${data.processed_video_url}" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
            `;
        } else {
            detectionBox.innerHTML = "<p>Video processing failed.</p>";
        }
    })
    .catch(error => {
        console.error("Error:", error);
        detectionBox.innerHTML = "<p>Error processing video.</p>";
    });
}