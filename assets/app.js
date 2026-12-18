// C&H Klíma — lenyíló menük, accordion, méretező, kereső/összehasonlítás. Keretrendszer nélkül.
(function () {
  "use strict";
  var PREFIX = location.pathname.indexOf("/kategoria/") > -1 || location.pathname.indexOf("/csalad/") > -1 ||
               location.pathname.indexOf("/modell/") > -1 || location.pathname.indexOf("/megoldasok/") > -1 ? "../" : "";

  // --- Termékfotók: base64 szövegből data URI (szöveges repó) ---
  var imgCache = {};
  document.querySelectorAll("img[data-b64]").forEach(function (img) {
    var url = img.getAttribute("data-b64");
    if (!imgCache[url]) {
      imgCache[url] = fetch(url).then(function (r) { return r.text(); })
        .then(function (t) { return "data:image/webp;base64," + t.trim(); })
        .catch(function () { return null; });
    }
    imgCache[url].then(function (src) { if (src) img.src = src; });
  });

  // --- Fejléc lenyíló menük (kattintás + hover asztalon, Escape zár) ---
  var drops = document.querySelectorAll(".has-drop");
  function closeDrops(except) {
    drops.forEach(function (d) {
      if (d === except) return;
      d.querySelector(".nav-btn").setAttribute("aria-expanded", "false");
      var panel = d.querySelector(".mega, .drop");
      if (panel) panel.hidden = true;
    });
  }
  drops.forEach(function (d) {
    var btn = d.querySelector(".nav-btn"), panel = d.querySelector(".mega, .drop");
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      closeDrops(d);
      btn.setAttribute("aria-expanded", String(!open));
      panel.hidden = open;
    });
    d.addEventListener("mouseenter", function () {
      if (window.matchMedia("(min-width:861px)").matches) {
        closeDrops(d); btn.setAttribute("aria-expanded", "true"); panel.hidden = false;
      }
    });
    d.addEventListener("mouseleave", function () {
      if (window.matchMedia("(min-width:861px)").matches) {
        btn.setAttribute("aria-expanded", "false"); panel.hidden = true;
      }
    });
  });
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest(".has-drop")) closeDrops(null);
  });

  // --- Mobil menü ---
  var burger = document.querySelector(".burger"), mobile = document.querySelector(".mobile-menu");
  function closeMobile() {
    if (mobile && !mobile.hidden) { mobile.hidden = true; burger.setAttribute("aria-expanded", "false"); }
  }
  if (burger && mobile) burger.addEventListener("click", function () {
    var open = burger.getAttribute("aria-expanded") === "true";
    burger.setAttribute("aria-expanded", String(!open));
    mobile.hidden = open;
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { closeDrops(null); closeMobile(); }
  });

  // --- Accordionok ---
  document.querySelectorAll(".acc-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var panel = btn.nextElementSibling;
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!open));
      if (panel) panel.hidden = open;
    });
  });

  // --- Méretező a főoldalon ---
  var finder = document.getElementById("finder");
  if (finder) finder.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var room = parseFloat(document.getElementById("room").value);
    var factor = parseFloat(document.getElementById("use").value);
    var out = document.getElementById("finder-out");
    if (!room || room < 5) { out.textContent = "Adja meg a helyiség méretét m²-ben."; return; }
    var kw = room * 0.1 * factor; // tájékoztató: ~100 W/m²
    var lo = Math.max(2, kw * 0.85), hi = kw * 1.25;
    out.innerHTML = "Tájékoztató teljesítmény: kb. " + kw.toFixed(1).replace(".", ",") + " kW. " +
      '<a href="kereso.html?cat=klimatyzatory-pokojowe&kwmin=' + lo.toFixed(1) + "&kwmax=" + hi.toFixed(1) +
      '">Megfelelő modellek mutatása →</a>';
  });

  // --- Összehasonlítás (localStorage, max 3, minden oldalon) ---
  var KEY = "ch-compare";
  function getCmp() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function setCmp(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {} paintCmp(); }
  function paintCmp() {
    var list = getCmp();
    document.querySelectorAll("[data-cmp]").forEach(function (b) {
      var on = list.indexOf(b.getAttribute("data-cmp")) > -1;
      b.setAttribute("aria-pressed", String(on));
      b.textContent = on ? "✓ Összehasonlításban" : "+ Összehasonlítás";
    });
    var tray = document.getElementById("compare-tray");
    if (tray) {
      tray.hidden = list.length === 0;
      tray.style.display = list.length === 0 ? "none" : "";
      document.getElementById("tray-text").textContent =
        list.length + " modell kiválasztva" + (list.length < 2 ? " — válasszon még egyet" : "");
    }
    if (window.__renderCompare) window.__renderCompare(list);
  }
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-cmp]");
    if (b) {
      var model = b.getAttribute("data-cmp"), list = getCmp(), i = list.indexOf(model);
      if (i > -1) list.splice(i, 1);
      else if (list.length >= 3) { alert("Legfeljebb 3 modell hasonlítható össze. Ürítse a kiválasztást, vagy vegyen ki egyet."); return; }
      else list.push(model);
      setCmp(list);
    }
    if (ev.target.closest(".tray-clear")) setCmp([]);
  });
  paintCmp();

  // --- Kereső oldal ---
  var results = document.getElementById("results");
  if (!results) return;
  var CAT = {
    "klimatyzatory-pokojowe": "Lakossági klímák", "free-match": "Multi split",
    "komercyjne": "Kereskedelmi", "pompy-ciepla": "Hőszivattyúk", "hrv": "HRV",
    "rekuperatory-scienne": "Fali hővisszanyerők", "oczyszczacze": "Légtisztítók",
    "klimakonwektory": "Fan-coilok", "sterowanie": "Vezérlés"
  };
  function slug(s) {
    return s.normalize("NFKD").replace(/[̀-ͯ]/g, "")
      .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }
  function fmt(v, u) { return v == null ? "—" : String(v).replace(".", ",") + (u || ""); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var products = [], shown = 48;
  var params = new URLSearchParams(location.search);
  ["q", "cat", "kwmin", "kwmax", "seermin"].forEach(function (id) {
    if (params.get(id)) document.getElementById(id).value = params.get(id);
  });
  fetch("data/products.json").then(function (r) { return r.json(); }).then(function (d) {
    products = d.products; render();
  }).catch(function () {
    document.getElementById("count").textContent = "A katalógus betöltése nem sikerült. Frissítse az oldalt.";
  });

  function val(id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; }
  function filtered() {
    var q = val("q").toLowerCase(), cat = val("cat");
    var kwmin = parseFloat(val("kwmin")), kwmax = parseFloat(val("kwmax"));
    var seermin = parseFloat(val("seermin")), wifi = document.getElementById("wifi").checked;
    var list = products.filter(function (p) {
      if (cat && p.category !== cat) return false;
      if (q && (p.model + " " + (p.family_hu || p.family)).toLowerCase().indexOf(q) < 0) return false;
      if (!isNaN(kwmin) && !(p.cooling_kw >= kwmin)) return false;
      if (!isNaN(kwmax) && !(p.cooling_kw <= kwmax)) return false;
      if (!isNaN(seermin) && !(p.seer >= seermin)) return false;
      if (wifi && p.wifi !== true) return false;
      return true;
    });
    var sort = val("sort");
    if (sort === "kw-asc") list.sort(function (a, b) { return (a.cooling_kw || 999) - (b.cooling_kw || 999); });
    if (sort === "kw-desc") list.sort(function (a, b) { return (b.cooling_kw || 0) - (a.cooling_kw || 0); });
    if (sort === "seer-desc") list.sort(function (a, b) { return (b.seer || 0) - (a.seer || 0); });
    if (sort === "name") list.sort(function (a, b) { return a.model.localeCompare(b.model); });
    return list;
  }
  function render() {
    var list = filtered(), cmp = getCmp();
    document.getElementById("count").textContent =
      list.length + " modell a " + products.length + "-ból" +
      (list.length > shown ? " — az első " + shown + " látható" : "");
    results.innerHTML = list.slice(0, shown).map(function (p) {
      var bits = [p.cooling_kw ? fmt(p.cooling_kw, " kW hűtés") : null,
                  p.heating_kw ? fmt(p.heating_kw, " kW fűtés") : null,
                  p.seer ? "SEER " + fmt(p.seer) : null].filter(Boolean).join(" · ");
      var on = cmp.indexOf(p.model) > -1;
      return '<article class="card"><div class="card-body">' +
        '<p class="eyebrow">' + esc(CAT[p.category] || p.category) + " · " + esc(p.family_hu || p.family) + "</p>" +
        '<h3><a href="modell/' + slug(p.model) + '.html">' + esc(p.model) + "</a></h3>" +
        '<p class="meta">' + (bits || "Részletek az adatlapban") + "</p>" +
        '<div class="card-actions"><a class="more" href="modell/' + slug(p.model) + '.html">Részletek →</a>' +
        '<button class="cmp-btn" type="button" data-cmp="' + esc(p.model) + '" aria-pressed="' + on + '">' +
        (on ? "✓ Összehasonlításban" : "+ Összehasonlítás") + "</button></div></div></article>";
    }).join("") || "<p>Nincs modell a megadott szűrőkkel. Próbáljon tágabb teljesítménytartományt, vagy törölje a szűrőket.</p>";
    document.getElementById("more").hidden = list.length <= shown;
    paintCmp();
  }
  window.__renderCompare = function (list) {
    var box = document.getElementById("compare");
    if (!box || !products.length) return;
    var ps = list.map(function (m) { return products.find(function (p) { return p.model === m; }); })
                 .filter(Boolean);
    if (!ps.length) { box.hidden = true; box.innerHTML = ""; return; }
    var rows = [["Család", "family_hu"], ["Hűtés (kW)", "cooling_kw"], ["Fűtés (kW)", "heating_kw"],
      ["SEER", "seer"], ["SCOP", "scop"], ["Energiaosztály (hűtés)", "energy_class_cooling"],
      ["Hűtőközeg", "refrigerant"], ["Wi-Fi", "wifi"], ["Zaj dB(A)", "indoor_noise_db"],
      ["Beltéri méret (mm)", "indoor_dimensions_mm"]];
    var html = "<h2>Összehasonlítás</h2><div class='table-scroll'><table class='spec'><tr><th></th>" +
      ps.map(function (p) { return "<th>" + esc(p.model) + "</th>"; }).join("") + "</tr>";
    rows.forEach(function (r) {
      html += "<tr><th scope='row'>" + r[0] + "</th>" + ps.map(function (p) {
        var v = p[r[1]];
        if (r[1] === "wifi") v = v === true ? "igen" : (v === false ? "nem" : null);
        return "<td>" + (v == null ? "—" : esc(typeof v === "number" ? fmt(v) : v)) + "</td>";
      }).join("") + "</tr>";
    });
    box.innerHTML = html + "</table></div>";
    box.hidden = false;
  };
  ["q", "cat", "kwmin", "kwmax", "seermin", "wifi", "sort"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", function () { shown = 48; render(); });
  });
  document.getElementById("more").addEventListener("click", function () { shown += 48; render(); });
  document.getElementById("reset").addEventListener("click", function () {
    ["q", "cat", "kwmin", "kwmax", "seermin"].forEach(function (id) { document.getElementById(id).value = ""; });
    document.getElementById("wifi").checked = false;
    document.getElementById("sort").value = "rel";
    shown = 48; render();
  });
})();
