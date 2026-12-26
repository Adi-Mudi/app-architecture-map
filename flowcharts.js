// Flowcharts live in their own files (02_workshop-fullstack/00_flowcharts/). A page shows each one in a frame at the top.
// Inside a flowchart file this script reports its height; on the page it sets the frame to that height.
(function () {
  if (window.parent !== window) {
    document.documentElement.classList.add("workshop-embedded");
    var send = function () {
      if (document.body && document.body.classList.contains("flow-page"))
        window.parent.postMessage({ source: "workshop-flow", height: Math.ceil(document.body.getBoundingClientRect().height) }, "*");
    };
    window.addEventListener("load", function () {
      send();
      if (window.ResizeObserver) new ResizeObserver(send).observe(document.body);
    });
  }
  window.addEventListener("message", function (e) {
    if (!e.data || e.data.source !== "workshop-flow") return;
    document.querySelectorAll("iframe.flow-frame").forEach(function (f) {
      if (f.contentWindow === e.source) f.style.height = e.data.height + "px";
    });
  });
})();
