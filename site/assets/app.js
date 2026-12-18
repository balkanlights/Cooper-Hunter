// Cooper & Hunter — dropdowns, accordions, search/compare. No framework.
(function () {
  "use strict";

  // --- Header dropdowns (click + keyboard, Escape closes) ---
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
    var btn = d.querySelector(".nav-btn");
    var panel = d.querySelector(".mega, .drop");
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
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { closeDrops(null); closeMobile(); }
  });

  // --- Mobile menu ---
  var burger = document.querySelector(".burger");
  var mobile = document.querySelector(".mobile-menu");
  function closeMobile() {
    if (mobile && !mobile.hidden) {
      mobile.hidden = true;
      burger.setAttribute("aria-expanded", "false");
    }
  }
  if (burger && mobile) {
    burger.addEventListener("click", function () {
      var open = burger.getAttribute("aria-expanded") === "true";
      burger.setAttribute("aria-expanded", String(!open));
      mobile.hidden = open;
    });
  }

  // --- Accordions (family/model sections + mobile categories) ---
  document.querySelectorAll(".acc-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var panel = btn.nextElementSibling;
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!open));
      if (panel) panel.hidden = open;
    });
  });

  // --- Search + filter + compare (szukaj.html only) ---
  var results = document.getElementById("results");
  if (!results) return;
  var CAT = {
    "klimatyzatory-pokojowe": "Klimatyzatory pokojowe", "free-match": "Free-Match",
    "komercyjne": "Komercyjne", "pompy-ciepla": "Pompy ciepła", "hrv": "HRV",
    "rekuperatory-scienne": "Rekuperatory ścienne", "oczyszczacze": "Oczyszczacze",
    "klimakonwektory": "Klimakonwektory", "sterowanie": "Sterowanie"
  };
  function slug(s) {
    return s.normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
      .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }
  function fmt(v, u) {
    return v == null ? "—" : String(v).replace(".", ",") + (u || "");
  }
  var products = [], compared = new Map();
  fetch("data/products.json").then(function (r) { return r.json(); }).then(function (d) {
    products = d.products; render();
  }).catch(function () {
    document.getElementById("count").textContent = "Nie udało się wczytać katalogu.";
  });

  function val(id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; }
  function render() {
    var q = val("q").toLowerCase(), cat = val("cat");
    var kwmin = parseFloat(val("kwmin")), kwmax = parseFloat(val("kwmax"));
    var seermin = parseFloat(val("seermin"));
    var list = products.filter(function (p) {
      if (cat && p.category !== cat) return false;
      if (q && (p.model + " " + p.family).toLowerCase().indexOf(q) < 0) return false;
      if (!isNaN(kwmin) && !(p.cooling_kw >= kwmin)) return false;
      if (!isNaN(kwmax) && !(p.cooling_kw <= kwmax)) return false;
      if (!isNaN(seermin) && !(p.seer >= seermin)) return false;
      return true;
    });
    document.getElementById("count").textContent =
      "Znaleziono modeli: " + list.length + " z " + products.length;
    results.innerHTML = list.slice(0, 120).map(function (p) {
      var bits = [p.cooling_kw ? fmt(p.cooling_kw, " kW") : null,
                  p.seer ? "SEER " + fmt(p.seer) : null,
                  p.energy_class_cooling].filter(Boolean).join(" · ");
      var price = p.price_pln_net ? p.price_pln_net.toLocaleString("pl-PL") + " zł netto" : "";
      var checked = compared.has(p.model) ? " checked" : "";
      return '<article class="card"><div class="card-body">' +
        '<p class="eyebrow">' + (CAT[p.category] || p.category) + " · " + p.family + "</p>" +
        '<h3><a href="modele/' + slug(p.model) + '.html">' + p.model + "</a></h3>" +
        '<p class="meta">' + (bits || "Zobacz dane techniczne") + "</p>" +
        (price ? '<p class="price">' + price + "</p>" : "") +
        '<a class="more" href="modele/' + slug(p.model) + '.html">Zobacz więcej →</a>' +
        '<label class="cmp-label"><input type="checkbox" class="cmp" data-model="' +
        p.model.replace(/"/g, "&quot;") + '"' + checked + "> Porównaj</label>" +
        "</div></article>";
    }).join("") || "<p>Brak modeli dla wybranych filtrów.</p>";
    results.querySelectorAll(".cmp").forEach(function (box) {
      box.addEventListener("change", function () {
        var p = products.find(function (x) { return x.model === box.dataset.model; });
        if (box.checked) {
          if (compared.size >= 3) { box.checked = false; alert("Możesz porównać maks. 3 modele."); return; }
          compared.set(p.model, p);
        } else compared.delete(p.model);
        renderCompare();
      });
    });
    renderCompare();
  }
  function renderCompare() {
    var box = document.getElementById("compare");
    if (!compared.size) { box.hidden = true; box.innerHTML = ""; return; }
    var rows = [["Rodzina", "family"], ["Chłodzenie (kW)", "cooling_kw"],
      ["Grzanie (kW)", "heating_kw"], ["SEER", "seer"], ["SCOP", "scop"],
      ["Klasa chłodzenia", "energy_class_cooling"], ["Czynnik", "refrigerant"],
      ["Hałas dB(A)", "indoor_noise_db"], ["Cena netto (zł)", "price_pln_net"]];
    var ps = Array.from(compared.values());
    var html = "<h2>Porównanie</h2><div class='table-scroll'><table class='spec'><tr><th></th>" +
      ps.map(function (p) { return "<th>" + p.model + "</th>"; }).join("") + "</tr>";
    rows.forEach(function (r) {
      html += "<tr><th>" + r[0] + "</th>" + ps.map(function (p) {
        var v = p[r[1]];
        return "<td>" + (v == null ? "—" : (typeof v === "number" ? fmt(v) : v)) + "</td>";
      }).join("") + "</tr>";
    });
    box.innerHTML = html + "</table></div>";
    box.hidden = false;
  }
  ["q", "cat", "kwmin", "kwmax", "seermin"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", render);
  });
})();
