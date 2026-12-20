(function () {
  const box = document.getElementById("scan-result");
  const flash = document.getElementById("flash");
  const cameraMsg = document.getElementById("camera-msg");
  const hint = document.getElementById("camera-hint");
  const retryBtn = document.getElementById("retry-camera");

  let busy = false;          // a scan request is in flight / cooling down
  let lastText = "";
  let lastTextAt = 0;
  let scanner = null;
  let audioCtx = null;

  // ---------- feedback helpers
  function beep(ok) {
    try {
      audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.frequency.value = ok ? 880 : 220;
      gain.gain.value = 0.08;
      osc.connect(gain); gain.connect(audioCtx.destination);
      osc.start(); osc.stop(audioCtx.currentTime + (ok ? 0.12 : 0.3));
    } catch (e) { /* sound is optional */ }
  }

  function pulse(kind) {
    flash.className = "flash-overlay " + kind;
    setTimeout(() => (flash.className = "flash-overlay"), 900);
  }

  function showResult(kind, title, lines, photoUrl, initial) {
    box.className = "result " + kind;
    box.innerHTML = "";
    const photo = document.createElement("div");
    photo.className = "result-photo";
    if (photoUrl) {
      const img = document.createElement("img");
      img.src = photoUrl; img.alt = "";
      photo.appendChild(img);
    } else {
      const s = document.createElement("span");
      s.textContent = (initial || "?").charAt(0).toUpperCase();
      photo.appendChild(s);
    }
    const body = document.createElement("div");
    body.className = "result-body";
    const h = document.createElement("h3");
    h.textContent = title;
    body.appendChild(h);
    lines.forEach((t) => { const p = document.createElement("p"); p.textContent = t; body.appendChild(p); });
    box.appendChild(photo); box.appendChild(body);
  }

  function showRecord(kind, title, d) {
    const r = d.record;
    showResult(kind, title,
      [r.name, r.student_id + " \u2022 " + r.section, r.status + " \u2022 " + r.timestamp],
      d.photo_url, r.name);
  }

  // ---------- sending a scan to the server
  async function submit(raw) {
    const text = String(raw || "").trim();
    if (!text || busy) return;
    const now = Date.now();
    if (text === lastText && now - lastTextAt < 4000) return;  // same frame decoded repeatedly
    lastText = text; lastTextAt = now;
    busy = true;
    try {
      const res = await fetch("/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_id: text }),
      });
      const d = await res.json();
      if (d.success) {
        showRecord("success", "Attendance recorded", d); pulse("ok"); beep(true);
      } else if (d.code === "duplicate") {
        showRecord("warning", "Already recorded today", d); pulse("warn"); beep(false);
      } else {
        showResult("error", d.code === "not_registered" ? "Student not registered" : "Scan failed",
                   [d.message || "Something went wrong."]);
        pulse("bad"); beep(false);
      }
    } catch (e) {
      showResult("error", "Server error", ["Could not reach the server."]);
      pulse("bad"); beep(false);
    } finally {
      setTimeout(() => { busy = false; }, 1800);  // short pause between scans
    }
  }

  // ---------- last scanned (persisted, so it is there after a reload)
  async function loadLast() {
    try {
      const d = await (await fetch("/last")).json();
      if (d.success && d.record) showRecord("idle-filled", "Last scanned", d);
    } catch (e) { /* ignore */ }
  }

  // ---------- camera with automatic capture
  function setCamera(state, message) {
    cameraMsg.textContent = message || "";
    cameraMsg.classList.toggle("hidden", state === "running");
    retryBtn.classList.toggle("hidden", state !== "error");
    hint.classList.toggle("hidden", state === "error");
  }

  async function startCamera() {
    if (typeof Html5Qrcode === "undefined") {
      setCamera("error", "Scanner library failed to load. Use the manual input below."); return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setCamera("error", "Camera needs https:// or http://localhost. Use the manual input below."); return;
    }
    setCamera("starting", "Starting camera\u2026");
    scanner = scanner || new Html5Qrcode("reader", { verbose: false });
    const config = {
      fps: 12,
      aspectRatio: 1.3333,
      qrbox: (w, h) => { const s = Math.floor(Math.min(w, h) * 0.72); return { width: s, height: s }; },
    };
    const onDecode = (text) => submit(text);
    try {
      await scanner.start({ facingMode: "environment" }, config, onDecode, () => {});
      setCamera("running");
    } catch (first) {
      try {                                   // laptops have no "environment" camera
        const cams = await Html5Qrcode.getCameras();
        if (!cams.length) throw first;
        await scanner.start(cams[0].id, config, onDecode, () => {});
        setCamera("running");
      } catch (err) {
        const denied = /denied|NotAllowed|Permission/i.test(String(err));
        setCamera("error", denied
          ? "Camera permission was blocked. Allow it in your browser's address bar, then try again."
          : "No usable camera found. Use the manual input below.");
      }
    }
  }

  retryBtn.addEventListener("click", startCamera);
  document.getElementById("manual-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = document.getElementById("manual-id");
    lastText = ""; submit(input.value); input.value = "";
  });

  loadLast();
  startCamera();
})();
