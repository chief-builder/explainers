// Count, for each video, how often it is started and how often it is watched to the end.
// Each is sent once per page view, as a GoatCounter event. Without GoatCounter on the page, nothing is sent.
document.querySelectorAll("video[data-name]").forEach(function (video) {
  function once(what, name) {
    video.addEventListener(what, function () {
      if (window.goatcounter && window.goatcounter.count) {
        window.goatcounter.count({ path: name + ": " + video.dataset.name, title: name + ": " + document.title, event: true });
      }
    }, { once: true });
  }
  once("play", "started");
  once("ended", "finished");
});
