(function () {
  // Compact ZDR assay plate: letters appear as 1s, flip to 0s, vanish, loop.
  var FORMS = {
    Z: [
      "11111111",
      "00000001",
      "00000010",
      "00000100",
      "00001000",
      "00010000",
      "00100000",
      "01000000",
      "11111111",
    ],
    D: [
      "11111000",
      "10000100",
      "10000010",
      "10000010",
      "10000010",
      "10000010",
      "10000010",
      "10000100",
      "11111000",
    ],
    R: [
      "11111100",
      "10000010",
      "10000010",
      "10000010",
      "11111100",
      "10010000",
      "10001000",
      "10000100",
      "10000010",
    ],
  };

  var CYCLE = 11000;


  function boot() {
    var art = document.getElementById("hero-plate-art");
    if (!art) return;
    // Plate size is CSS-driven (fluid clamp / full content width). No JS shrink.

    var REDUCED =
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    var seed = 0x5a4452;
    function rnd() {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    }

    var letters = [
      { id: "hp-z", ch: "Z", stagger: 0 },
      { id: "hp-d", ch: "D", stagger: 450 },
      { id: "hp-r", ch: "R", stagger: 320 },
    ];

    letters.forEach(function (L) {
      var pre = document.querySelector("#" + L.id + " pre");
      if (!pre) return;
      pre.textContent = "";
      var form = FORMS[L.ch];
      var rows = form.length;
      var cols = form[0].length;
      var padL = 1;
      var padR = 2;
      var padT = 0;
      var padB = 1;
      var W = cols + padL + padR;
      var H = rows + padT + padB;
      L.grid = [];
      L.cells = [];
      for (var r = 0; r < H; r++) {
        var rowSpans = [];
        for (var c = 0; c < W; c++) {
          var s = document.createElement("span");
          s.textContent = "\u00a0";
          s.className = "t0";
          pre.appendChild(s);
          rowSpans.push(s);
          var fr = r - padT;
          var fc = c - padL;
          var on =
            fr >= 0 &&
            fr < rows &&
            fc >= 0 &&
            fc < cols &&
            form[fr].charAt(fc) === "1";
          if (on) {
            var wave = (fc / cols + fr / rows) / 2;
            L.cells.push({
              r: r,
              c: c,
              appearAt: 90 + rnd() * 480 + L.stagger * 0.25,
              flipAt: 2400 + L.stagger + wave * 3200 + rnd() * 700,
              vanishAt: 9800 + rnd() * 700,
              state: -1,
            });
          } else if (!REDUCED && rnd() < 0.028) {
            // sparse field grain; not part of the letter flip
            s.textContent = rnd() < 0.55 ? "0" : "1";
            s.className = "t4";
          }
        }
        pre.appendChild(document.createTextNode("\n"));
        L.grid.push(rowSpans);
      }
    });

    var countEl = document.getElementById("hero-plate-count");

    function paintStaticZeros() {
      var ones = 0;
      letters.forEach(function (L) {
        if (!L.grid) return;
        L.cells.forEach(function (cell) {
          var el = L.grid[cell.r][cell.c];
          el.textContent = "0";
          el.className = "t1";
        });
      });
      if (countEl) countEl.textContent = "0000";
    }

    if (REDUCED) {
      paintStaticZeros();
      return;
    }

    var start = performance.now();

    function tick(now) {
      var t = (now - start) % CYCLE;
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
            var el = L.grid[cell.r][cell.c];
            if (st === -1) {
              el.textContent = "\u00a0";
              el.className = "t0";
            } else {
              el.textContent = String(st);
              el.className = st === 1 ? "t2" : "t1";
            }
          }
        });
      });
      if (countEl) countEl.textContent = String(Math.min(ones, 9999)).padStart(4, "0");
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
