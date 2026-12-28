(function () {
  function boot() {
  var art = document.getElementById("zero-art");
  if (!art) return;
  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var COLS = 12, ROWS = 14;
  var CYCLE = 11000;

  function sampleLetter(ch) {
    var cw = 10, chh = 13;
    var W = COLS * cw, H = ROWS * chh;
    var cv = document.createElement("canvas");
    cv.width = W;
    cv.height = H;
    var ctx = cv.getContext("2d");
    ctx.fillStyle = "#000";
    ctx.font = "bold " + Math.floor(H * 0.96) + 'px "Archivo", "Helvetica Neue", Helvetica, Arial, sans-serif';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(ch, W / 2, H * 0.54);
    var data = ctx.getImageData(0, 0, W, H).data;
    var cells = [];
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        var x = Math.floor(c * cw + cw / 2);
        var y = Math.floor(r * chh + chh / 2);
        var a = data[(y * W + x) * 4 + 3];
        if (a > 90) cells.push({ r: r, c: c });
      }
    }
    return cells;
  }

  var letters = [
    { id: "lz", ch: "Z", stagger: 0 },
    { id: "ld", ch: "D", stagger: 550 },
    { id: "lr", ch: "R", stagger: 400 }
  ];

  letters.forEach(function (L) {
    L.cells = sampleLetter(L.ch);
    var pre = document.querySelector("#" + L.id + " pre");
    if (!pre) return;
    L.grid = [];
    for (var r = 0; r < ROWS; r++) {
      var rowSpans = [];
      for (var c = 0; c < COLS; c++) {
        var s = document.createElement("span");
        s.textContent = "\u00a0";
        var t = Math.random();
        s.className = t < 0.55 ? "t1" : t < 0.82 ? "t2" : t < 0.94 ? "t3" : "t4";
        pre.appendChild(s);
        rowSpans.push(s);
      }
      pre.appendChild(document.createTextNode("\n"));
      L.grid.push(rowSpans);
    }
    L.cells.forEach(function (cell) {
      var wave = (cell.c / COLS + cell.r / ROWS) / 2;
      cell.appearAt = 80 + Math.random() * 420 + L.stagger * 0.25;
      cell.flipAt = 2300 + L.stagger + wave * 3400 + Math.random() * 600;
      cell.vanishAt = 10200 + Math.random() * 500;
      cell.state = -1;
    });
  });

  for (var i = 0; i < 3; i++) {
    var stray = document.createElement("span");
    stray.className = "stray";
    stray.textContent = Math.random() < 0.5 ? "0" : "1";
    stray.style.left = Math.random() * 94 + "%";
    stray.style.top = Math.random() * 92 + "%";
    stray.style.animationDelay = Math.random() * 6 + "s";
    stray.style.animationDuration = 4 + Math.random() * 6 + "s";
    art.appendChild(stray);
  }

  var countEl = document.getElementById("zero-count");
  var start = performance.now();

  function tick(now) {
    var t = REDUCED ? 9000 : (now - start) % CYCLE;
    var ones = 0;
    letters.forEach(function (L) {
      if (!L.grid) return;
      L.cells.forEach(function (cell) {
        var st;
        if (t < cell.appearAt || t > cell.vanishAt) st = -1;
        else if (t < cell.flipAt) st = 1;
        else st = 0;
        if (st === 1) ones++;
        if (st !== cell.state) {
          cell.state = st;
          L.grid[cell.r][cell.c].textContent = st === -1 ? "\u00a0" : String(st);
        }
      });
    });
    if (countEl) countEl.textContent = REDUCED ? "0000" : String(ones).padStart(4, "0");
    if (!REDUCED) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot);
  else boot();
})();
