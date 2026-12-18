// C&H Klíma admin — statikus oldalhoz: böngészőben szerkeszt, JSON-t exportál.
// Export után a fájlokat a GitHub repó data/ mappájába kell feltölteni (ADMIN.md).
(function () {
  "use strict";
  var LS = "ch-admin-draft";
  var state = { products: [], settings: {}, images: {}, meta: {} };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function save() { try { localStorage.setItem(LS, JSON.stringify(state)); } catch (e) {} }
  function download(name, obj) {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(obj, null, 1)], { type: "application/json" }));
    a.download = name; a.click(); URL.revokeObjectURL(a.href);
  }
  // tabok
  document.querySelectorAll(".admin-tabs button").forEach(function (b) {
    b.addEventListener("click", function () {
      document.querySelectorAll(".admin-tabs button").forEach(function (x) { x.setAttribute("aria-selected", "false"); });
      b.setAttribute("aria-selected", "true");
      document.querySelectorAll("[data-pane]").forEach(function (p) { p.hidden = p.getAttribute("data-pane") !== b.getAttribute("data-tab"); });
    });
  });
  var FIELDS = [
    ["model", "Modellkód"], ["family", "Család"], ["category", "Kategória (slug)"],
    ["price_huf", "Ár (Ft, üres = ajánlatkérés)"], ["cooling_kw", "Hűtés (kW)"], ["heating_kw", "Fűtés (kW)"],
    ["seer", "SEER"], ["scop", "SCOP"], ["energy_class_cooling", "Energiaosztály hűtés"],
    ["energy_class_heating", "Energiaosztály fűtés"], ["refrigerant", "Hűtőközeg"],
    ["wifi", "Wi-Fi (igen/nem)"], ["indoor_dimensions_mm", "Beltéri méret (mm)"],
    ["indoor_noise_db", "Zaj dB(A)"], ["datasheet_url", "Adatlap URL"]
  ];
  var editing = -1;
  function renderTable() {
    var q = (document.getElementById("a-q").value || "").toLowerCase();
    var rows = state.products.map(function (p, i) { return [p, i]; }).filter(function (x) {
      return !q || (x[0].model + " " + (x[0].family_hu || x[0].family)).toLowerCase().indexOf(q) > -1;
    });
    document.getElementById("a-count").textContent = rows.length + " / " + state.products.length + " termék";
    document.getElementById("a-table").innerHTML =
      "<tr><th>Modell</th><th>Család</th><th>Kategória</th><th>Ár (Ft)</th><th></th></tr>" +
      rows.slice(0, 200).map(function (x) {
        var p = x[0];
        return "<tr><td><strong>" + esc(p.model) + "</strong></td><td>" + esc(p.family_hu || p.family) +
          "</td><td>" + esc(p.category) + "</td><td>" +
          "<input type='number' min='0' step='100' value='" + (p.price_huf || "") + "' data-price='" + x[1] + "' placeholder='ajánlatkérés' style='width:130px'></td>" +
          "<td><button class='cmp-btn' type='button' data-edit='" + x[1] + "'>Szerkesztés</button> " +
          "<button class='cmp-btn' type='button' data-del='" + x[1] + "'>Törlés</button></td></tr>";
      }).join("");
  }
  function renderEditor() {
    var box = document.getElementById("a-editor");
    if (editing < 0) { box.innerHTML = ""; return; }
    var p = state.products[editing];
    box.innerHTML = "<h3>" + esc(p.model || "Új termék") + "</h3><div class='grid2'>" +
      FIELDS.map(function (f) {
        var v = f[0] === "wifi" ? (p.wifi === true ? "igen" : p.wifi === false ? "nem" : "") : (p[f[0]] == null ? "" : p[f[0]]);
        return "<label>" + f[1] + "<input data-f='" + f[0] + "' value='" + esc(v) + "'></label>";
      }).join("") + "</div><p><button class='btn red' type='button' id='a-save'>Mentés</button> " +
      "<button class='btn ghost-dark' type='button' id='a-cancel'>Mégse</button></p>";
    document.getElementById("a-save").addEventListener("click", function () {
      box.querySelectorAll("[data-f]").forEach(function (inp) {
        var k = inp.getAttribute("data-f"), v = inp.value.trim();
        if (k === "wifi") p.wifi = v === "igen" ? true : v === "nem" ? false : null;
        else if (["price_huf", "cooling_kw", "heating_kw", "seer", "scop"].indexOf(k) > -1)
          p[k] = v === "" ? null : parseFloat(v.replace(",", "."));
        else p[k] = v === "" ? null : v;
      });
      editing = -1; save(); renderTable(); renderEditor(); renderFamilies();
    });
    document.getElementById("a-cancel").addEventListener("click", function () { editing = -1; renderEditor(); });
  }
  function renderFamilies() {
    var fams = {};
    state.products.forEach(function (p) { fams[p.family] = (fams[p.family] || 0) + 1; });
    document.getElementById("a-families").innerHTML =
      "<p class='muted'>Családonként saját kép tölthető fel; üresen a gyártói fotó vagy illusztráció marad.</p>" +
      Object.keys(fams).sort().map(function (f) {
        var img = state.images[f];
        return "<div class='fam-row'>" + (img ? "<img src='" + img + "' alt=''>" : "<img alt='' src='data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27/%3E'>") +
          "<div><strong>" + esc(f) + "</strong><br><span class='muted'>" + fams[f] + " modell</span></div>" +
          "<label>Kép feltöltése <input type='file' accept='image/*' data-fam-img='" + esc(f) + "'></label>" +
          (img ? "<button class='cmp-btn' type='button' data-fam-clear='" + esc(f) + "'>Kép törlése</button>" : "") + "</div>";
      }).join("");
  }
  function renderSettings() {
    var st = state.settings;
    document.getElementById("a-settings").innerHTML =
      [["name", "Cégnév"], ["address", "Cím"], ["phone", "Telefon"], ["email", "E-mail"]].map(function (f) {
        return "<label>" + f[1] + "<input data-s='" + f[0] + "' value='" + esc(st[f[0]] || "") + "'></label>";
      }).join("") + "<p class='muted'>Mentés automatikus; élesítés az Export fülön, settings.json feltöltésével.</p>";
    document.querySelectorAll("[data-s]").forEach(function (inp) {
      inp.addEventListener("input", function () {
        state.settings[inp.getAttribute("data-s")] = inp.value;
        state.settings.phone_href = (state.settings.phone || "").replace(/[^+0-9]/g, "");
        save();
      });
    });
  }
  document.addEventListener("click", function (ev) {
    var e = ev.target.closest("[data-edit]"), d = ev.target.closest("[data-del]"), c = ev.target.closest("[data-fam-clear]");
    if (e) { editing = parseInt(e.getAttribute("data-edit"), 10); renderEditor(); document.getElementById("a-editor").scrollIntoView({ behavior: "smooth" }); }
    if (d && confirm("Biztosan törli ezt a terméket a katalógusból?")) {
      state.products.splice(parseInt(d.getAttribute("data-del"), 10), 1); editing = -1; save(); renderTable(); renderEditor();
    }
    if (c) { delete state.images[c.getAttribute("data-fam-clear")]; save(); renderFamilies(); }
  });
  document.addEventListener("change", function (ev) {
    var pr = ev.target.closest("[data-price]");
    if (pr) { state.products[parseInt(pr.getAttribute("data-price"), 10)].price_huf = pr.value === "" ? null : parseFloat(pr.value); save(); }
    var fi = ev.target.closest("[data-fam-img]");
    if (fi && fi.files[0]) {
      var img = new Image(), url = URL.createObjectURL(fi.files[0]);
      img.onload = function () {
        var cv = document.createElement("canvas"), scale = Math.min(1, 900 / img.width);
        cv.width = img.width * scale; cv.height = img.height * scale;
        cv.getContext("2d").drawImage(img, 0, 0, cv.width, cv.height);
        state.images[fi.getAttribute("data-fam-img")] = cv.toDataURL("image/webp", 0.8);
        save(); renderFamilies();
      };
      img.src = url;
    }
  });
  document.getElementById("a-q").addEventListener("input", renderTable);
  document.getElementById("a-add").addEventListener("click", function () {
    state.products.unshift({ model: "UJ-MODELL", family: "", category: "klimatyzatory-pokojowe" });
    editing = 0; save(); renderTable(); renderEditor();
  });
  document.getElementById("x-products").addEventListener("click", function () {
    var out = Object.assign({}, state.meta, { products: state.products });
    download("products.json", out);
  });
  document.getElementById("x-settings").addEventListener("click", function () { download("settings.json", state.settings); });
  document.getElementById("x-images").addEventListener("click", function () { download("image-overrides.json", state.images); });
  document.getElementById("a-import").addEventListener("change", function (ev) {
    var f = ev.target.files[0]; if (!f) return;
    f.text().then(function (t) {
      var d = JSON.parse(t);
      if (d.products) { state.products = d.products; state.meta = d; }
      else if (d.email || d.phone) state.settings = d;
      else state.images = d;
      save(); renderTable(); renderFamilies(); renderSettings();
      alert("Import kész.");
    }).catch(function () { alert("A fájl nem olvasható JSON."); });
  });
  function init() { renderTable(); renderFamilies(); renderSettings(); }
  var draft = null;
  try { draft = JSON.parse(localStorage.getItem(LS)); } catch (e) {}
  if (draft && draft.products && draft.products.length) { state = draft; init(); }
  else Promise.all([
    fetch("data/products.json").then(function (r) { return r.json(); }),
    fetch("data/settings.json").then(function (r) { return r.json(); }).catch(function () { return {}; }),
    fetch("data/image-overrides.json").then(function (r) { return r.json(); }).catch(function () { return {}; })
  ]).then(function (r) {
    state.meta = r[0]; state.products = r[0].products; state.settings = r[1]; state.images = r[2]; init();
  });
})();
