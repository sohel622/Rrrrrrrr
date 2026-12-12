// Gallery page: show a frame from each video and a preview on hover.
(function () {
  var thumbs = document.querySelectorAll(".thumb video");

  thumbs.forEach(function (video) {
    // Pull a frame a little way in, so the card is not a black box.
    video.addEventListener("loadedmetadata", function () {
      if (!isFinite(video.duration) || video.duration <= 0) return;
      video.currentTime = Math.min(1, video.duration * 0.1);
    });

    video.addEventListener("mouseenter", function () {
      video.play().catch(function () {});
    });

    video.addEventListener("mouseleave", function () {
      video.pause();
    });
  });
})();
