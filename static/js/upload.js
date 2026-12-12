// Upload page: drag and drop, client checks, progress bar, then redirect to the video.
(function () {
  var form = document.getElementById("upload-form");
  if (!form) return;

  var fileInput = document.getElementById("file");
  var dropZone = document.getElementById("drop-zone");
  var dropText = document.getElementById("drop-text");
  var progress = document.getElementById("progress");
  var progressBar = document.getElementById("progress-bar");
  var status = document.getElementById("status");
  var submit = document.getElementById("submit");

  var MAX_MB = Number(document.body.dataset.maxUploadMb || 0);
  var ALLOWED = [".mp4", ".m4v", ".webm", ".mov", ".ogv", ".mkv"];

  function say(message, kind) {
    status.textContent = message;
    status.className = "status" + (kind ? " is-" + kind : "");
  }

  function human(bytes) {
    var units = ["B", "KB", "MB", "GB"];
    var i = 0;
    var value = bytes;
    while (value >= 1024 && i < units.length - 1) {
      value /= 1024;
      i += 1;
    }
    return (i === 0 ? value : value.toFixed(1)) + " " + units[i];
  }

  function checkFile(file) {
    if (!file) return "Choose a video file first.";
    var name = file.name.toLowerCase();
    var ext = name.slice(name.lastIndexOf("."));
    if (ALLOWED.indexOf(ext) === -1) {
      return "That file type is not supported. Use MP4, M4V, WebM, MOV, OGV or MKV.";
    }
    if (MAX_MB && file.size > MAX_MB * 1024 * 1024) {
      return "That file is " + human(file.size) + ", over the " + MAX_MB + " MB limit.";
    }
    return null;
  }

  fileInput.addEventListener("change", function () {
    var file = fileInput.files[0];
    if (!file) return;
    dropText.textContent = file.name + " · " + human(file.size);
    say("");
  });

  ["dragenter", "dragover"].forEach(function (event) {
    dropZone.addEventListener(event, function (e) {
      e.preventDefault();
      dropZone.classList.add("is-over");
    });
  });

  ["dragleave", "drop"].forEach(function (event) {
    dropZone.addEventListener(event, function (e) {
      e.preventDefault();
      dropZone.classList.remove("is-over");
    });
  });

  dropZone.addEventListener("drop", function (e) {
    var files = e.dataTransfer && e.dataTransfer.files;
    if (files && files.length) {
      fileInput.files = files;
      var file = files[0];
      dropText.textContent = file.name + " · " + human(file.size);
      say("");
    }
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();

    var file = fileInput.files[0];
    var problem = checkFile(file);
    if (problem) {
      say(problem, "error");
      return;
    }

    var title = document.getElementById("title").value.trim();
    if (!title) {
      say("A title is required.", "error");
      return;
    }

    var data = new FormData();
    data.append("file", file);
    data.append("title", title);
    data.append("description", document.getElementById("description").value.trim());
    data.append("uploader", document.getElementById("uploader").value.trim());

    var request = new XMLHttpRequest();
    request.open("POST", "/api/videos");

    submit.disabled = true;
    progress.hidden = false;
    progressBar.style.width = "0%";
    say("Uploading " + file.name + "…");

    request.upload.addEventListener("progress", function (event) {
      if (!event.lengthComputable) return;
      var percent = Math.round((event.loaded / event.total) * 100);
      progressBar.style.width = percent + "%";
      say("Uploading " + percent + "%");
    });

    request.addEventListener("load", function () {
      submit.disabled = false;
      if (request.status === 201) {
        var video = JSON.parse(request.responseText);
        progressBar.style.width = "100%";
        say("Uploaded. Opening the video…", "ok");
        window.location.href = "/v/" + video.id;
        return;
      }
      progress.hidden = true;
      var message = "Upload failed (HTTP " + request.status + ").";
      try {
        var body = JSON.parse(request.responseText);
        if (body && body.detail) {
          message = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
        }
      } catch (err) {}
      say(message, "error");
    });

    request.addEventListener("error", function () {
      submit.disabled = false;
      progress.hidden = true;
      say("Upload failed: the server could not be reached.", "error");
    });

    request.send(data);
  });
})();
