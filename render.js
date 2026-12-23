(function (root) {
  var START = "<!-- checkpoints:start -->";
  var END = "<!-- checkpoints:end -->";
  var FONTS = "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap";
  var EMBED = '<script>if(window.parent!==window)document.documentElement.classList.add("workshop-embedded");</scr' + 'ipt>';
  var UL = '<ul class="check-list" style="margin-top:.75rem;">';

  function enc(s) {
    return s.replace(/&(?!(#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);)/g, "&amp;");
  }

  function checkpoint(c) {
    if ("html" in c) return enc(c.html);
    var sub = "text" in c ? c.text : c.condition + " (" + c.citation + ").";
    var where = "where" in c ? '<div class="check-where">' + enc(c.where) + "</div>" : "";
    return '<li><div class="check-icon"></div><div class="check-label"><strong>' + c.id + " " + (c.separator || "&middot;") + " " + enc(c.title) +
      '</strong><div class="sub">' + enc(sub) + "</div></div>" + where + "</li>";
  }

  function flat(items) {
    var out = [];
    items.forEach(function (it) {
      if ("html" in it) it.html.forEach(function (x) { out.push(enc(x)); });
      else it.checkpoints.forEach(function (c) { out.push(checkpoint(c)); });
    });
    return out;
  }

  function levels(list) {
    var out = [];
    list.forEach(function (lv) {
      var style = lv.levelStyle || "border:2px solid " + lv.color + ";border-radius:14px;padding:.85rem 1rem 1.15rem;margin:0 0 1.5rem;background:" + lv.background + ";";
      out.push('<div class="level-box" data-level="' + lv.level + '" style="' + style + '">');
      out.push('<div id="' + lv.anchor + '" class="section-divider" style="margin-top:.25rem;"><span style="color:' + lv.color + ';">' + enc(lv.title) + "</span></div>");
      if ("note" in lv) out.push('<p class="muted" style="margin:-.5rem 0 .85rem;">' + enc(lv.note) + "</p>");
      lv.items.forEach(function (it) {
        if ("html" in it) { it.html.forEach(function (x) { out.push(enc(x)); }); return; }
        var g = it.group;
        out.push('<div class="card" style="' + (g.cardStyle || "margin-bottom:.6rem;border:2px solid " + g.color + ";background:#fff;") + '">');
        out.push('<div class="pill" style="background:' + g.color + ';color:#fff;">' + enc(g.title) + "</div>");
        (g.before || []).forEach(function (x) { out.push(enc(x)); });
        out.push(UL);
        g.checkpoints.forEach(function (c) { out.push(checkpoint(c)); });
        out.push("</ul>");
        (g.after || []).forEach(function (x) { out.push(enc(x)); });
        out.push("</div>");
      });
      out.push("</div>");
    });
    return out;
  }

  function checkpoints(d) {
    if (d.items) return flat(d.items);
    if (d.levels) return levels(d.levels);
    return [];
  }

  function bodyLines(d) {
    if (d.body) return d.body.slice();
    return d.before.concat([START], checkpoints(d), [END], d.after);
  }

  function renderHtml(d) {
    var up = new Array(d.page.split("/").length + 1).join("../");
    var head = ['<!doctype html><html data-theme="light"><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>' + d.title + "</title>",
      '<link rel="stylesheet" href="' + FONTS + '">',
      '<link rel="stylesheet" href="' + up + 'workshop.css">'];
    if (d.flowchartScript) head.push('<script src="' + up + 'flowcharts.js"></scr' + 'ipt>');
    return head.concat(["</head>", "<body>", EMBED], bodyLines(d), ["</body>", "</html>", ""]).join("\n");
  }

  var api = { renderHtml: renderHtml };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.WorkshopRender = api;
})(this);
