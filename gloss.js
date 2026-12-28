(function () {
  var MAP = {
    ZDR: "zero data retention",
    MSA: "master service agreement",
    DPA: "data processing agreement",
    API: "application programming interface",
    TEE: "trusted execution environment",
    CSAM: "child sexual abuse material",
    AI: "artificial intelligence",
    US: "United States",
    CN: "China",
    CA: "Canada",
    FR: "France",
    PRC: "People's Republic of China"
  };
  var keys = Object.keys(MAP).sort(function (a, b) { return b.length - a.length; });
  var RE = new RegExp("\\b(" + keys.join("|") + ")\\b", "g");
  var SKIP = [
    "script", "style", "code", "pre", "textarea", "svg", "button", "input", "select", "option",
    ".gloss", ".chip", ".chip-link", ".wm-lockup", ".zero-card", ".zero-art", ".regtable-pin",
    ".gloss-tip", ".cta", ".btn-primary", ".nav-expert", ".hero-actions", ".text-link",
    ".btn-clear", "a.btn-primary", "a.nav-expert", ".mobile-expert-bar", ".nav-cta",
    ".contact-form", "#contact-form", "form.contact-form", ".foot-links"
  ].join(",");
  var CTA_TEXT_RE = /Speak to a ZDR|Ask a ZDR|Request a conversation/i;

  function skipped(node) {
    var el = node.parentElement;
    if (!el) return true;
    if (el.closest(SKIP)) return true;
    var a = el.closest("a");
    if (a) {
      if (
        a.classList.contains("btn-primary") ||
        a.classList.contains("nav-expert") ||
        a.classList.contains("text-link") ||
        (a.closest && a.closest(".mobile-expert-bar")) ||
        (a.closest && a.closest(".hero-actions")) ||
        (a.closest && a.closest(".nav-cta"))
      ) return true;
      var label = (a.textContent || "").replace(/\s+/g, " ").trim();
      if (CTA_TEXT_RE.test(label)) return true;
    }
    var btn = el.closest("button");
    if (btn) {
      var bl = (btn.textContent || "").replace(/\s+/g, " ").trim();
      if (CTA_TEXT_RE.test(bl) || btn.classList.contains("btn-primary")) return true;
    }
    return false;
  }

  function decorate(root) {
    var it = document.createNodeIterator(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue) return NodeFilter.FILTER_REJECT;
        RE.lastIndex = 0;
        if (!RE.test(n.nodeValue)) return NodeFilter.FILTER_REJECT;
        RE.lastIndex = 0;
        if (skipped(n)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes = [];
    var n;
    while ((n = it.nextNode())) nodes.push(n);
    nodes.forEach(function (text) {
      var str = text.nodeValue;
      var frag = document.createDocumentFragment();
      var last = 0;
      var m;
      RE.lastIndex = 0;
      while ((m = RE.exec(str))) {
        if (m.index > last) frag.appendChild(document.createTextNode(str.slice(last, m.index)));
        var ab = document.createElement("abbr");
        ab.className = "gloss";
        ab.textContent = m[1];
        ab.setAttribute("data-expand", MAP[m[1]]);
        ab.setAttribute("title", "");
        ab.setAttribute("tabindex", "0");
        frag.appendChild(ab);
        last = m.index + m[0].length;
      }
      if (last < str.length) frag.appendChild(document.createTextNode(str.slice(last)));
      text.parentNode.replaceChild(frag, text);
    });
  }

  decorate(document.body);

  var tip = document.createElement("div");
  tip.className = "gloss-tip";
  tip.setAttribute("hidden", "");
  tip.innerHTML = '<span class="gloss-exp"></span><button type="button" class="gloss-copy">copy</button>';
  document.body.appendChild(tip);
  var expEl = tip.querySelector(".gloss-exp");
  var copyBtn = tip.querySelector(".gloss-copy");

  function place(el) {
    var r = el.getBoundingClientRect();
    var tw = tip.offsetWidth || 180;
    var left = Math.max(8, Math.min(r.left, window.innerWidth - tw - 8));
    tip.style.left = left + "px";
    tip.style.top = (r.bottom + 6) + "px";
    var tr = tip.getBoundingClientRect();
    if (tr.bottom > window.innerHeight - 8) {
      tip.style.top = Math.max(8, r.top - tr.height - 6) + "px";
    }
  }

  function show(el) {
    expEl.textContent = el.getAttribute("data-expand") || "";
    copyBtn.textContent = "copy";
    tip.removeAttribute("hidden");
    tip.classList.add("on");
    place(el);
  }

  function hide(ev) {
    if (ev && ev.relatedTarget && tip.contains(ev.relatedTarget)) return;
    tip.setAttribute("hidden", "");
    tip.classList.remove("on");
  }

  document.addEventListener("mouseover", function (e) {
    var el = e.target.closest && e.target.closest(".gloss");
    if (el) show(el);
  });
  document.addEventListener("focusin", function (e) {
    var el = e.target.closest && e.target.closest(".gloss");
    if (el) show(el);
  });
  document.addEventListener("mouseout", function (e) {
    var el = e.target.closest && e.target.closest(".gloss");
    if (!el) return;
    var to = e.relatedTarget;
    if (to && (el.contains(to) || tip.contains(to))) return;
    hide();
  });
  tip.addEventListener("mouseleave", hide);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") hide();
  });
  window.addEventListener("scroll", function () { hide(); }, true);

  function copyExp() {
    var t = expEl.textContent || "";
    function done() {
      copyBtn.textContent = "copied";
      setTimeout(function () { copyBtn.textContent = "copy"; }, 1200);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(t).then(done).catch(function () { window.prompt("Copy", t); });
    } else {
      window.prompt("Copy", t);
    }
  }
  copyBtn.addEventListener("click", function (e) {
    e.preventDefault();
    e.stopPropagation();
    copyExp();
  });
  expEl.addEventListener("click", function (e) {
    e.preventDefault();
    copyExp();
  });
})();
