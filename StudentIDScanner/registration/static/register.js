(function () {
  const form = document.getElementById("reg-form");
  const idInput = document.getElementById("student-id");
  const idStatus = document.getElementById("id-status");
  const submitBtn = document.getElementById("submit-btn");
  const fileInput = document.getElementById("photo-input");
  const preview = document.getElementById("photo-preview");
  const clearBtn = document.getElementById("clear-photo");
  const cameraBtn = document.getElementById("camera-btn");
  const cameraBox = document.getElementById("camera-box");
  const video = document.getElementById("camera-video");
  const canvas = document.getElementById("snap-canvas");
  let stream = null, timer = null, idTaken = false;

  // ---- live duplicate-ID check
  function checkId() {
    const value = idInput.value.trim().toUpperCase();
    idTaken = false; submitBtn.disabled = false;
    idStatus.textContent = ""; idStatus.className = "field-status";
    if (!/^\d{4}-\d{5}-[A-Z]{2}-\d$/.test(value)) return;
    fetch(form.dataset.checkUrl + "?student_id=" + encodeURIComponent(value))
      .then((r) => r.json())
      .then((d) => {
        if (idInput.value.trim().toUpperCase() !== value) return;
        if (d.exists) {
          idTaken = true; submitBtn.disabled = true;
          idStatus.textContent = "This ID is already registered."; idStatus.className = "field-status bad";
        } else {
          idStatus.textContent = "ID is available."; idStatus.className = "field-status ok";
        }
      }).catch(() => {});
  }
  idInput.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(checkId, 300); });
  if (idInput.value) checkId();

  // ---- photo preview
  function showPreview(file) {
    preview.innerHTML = "";
    if (!file) { preview.innerHTML = "<span>No photo</span>"; clearBtn.classList.add("hidden"); return; }
    const img = document.createElement("img");
    img.src = URL.createObjectURL(file);
    preview.appendChild(img);
    clearBtn.classList.remove("hidden");
  }
  fileInput.addEventListener("change", () => showPreview(fileInput.files[0]));
  clearBtn.addEventListener("click", () => { fileInput.value = ""; showPreview(null); });

  // ---- take a photo with the webcam
  function stopCamera() {
    if (stream) stream.getTracks().forEach((t) => t.stop());
    stream = null; cameraBox.classList.add("hidden");
  }
  cameraBtn.addEventListener("click", async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      alert("Camera needs https:// or http://localhost. Please upload a file instead."); return;
    }
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
      video.srcObject = stream; cameraBox.classList.remove("hidden");
    } catch (e) { alert("Could not open the camera. Please upload a file instead."); }
  });
  document.getElementById("close-camera").addEventListener("click", stopCamera);
  document.getElementById("snap-btn").addEventListener("click", () => {
    if (!video.videoWidth) return;
    canvas.width = video.videoWidth; canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      const file = new File([blob], "camera.jpg", { type: "image/jpeg" });
      const dt = new DataTransfer(); dt.items.add(file);
      fileInput.files = dt.files;
      showPreview(file); stopCamera();
    }, "image/jpeg", 0.9);
  });
  window.addEventListener("beforeunload", stopCamera);
  form.addEventListener("submit", (e) => { if (idTaken) e.preventDefault(); });
})();
