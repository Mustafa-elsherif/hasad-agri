"use strict";
// Draws one country and crop at a time from data.json, written by scripts/export.py.
{
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  let data, results, country = "India", crop = "rice";

  const el = (tag, text, cls) => { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (cls) n.className = cls; return n; };
  const svg = (tag, attrs) => { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); return n; };
  const t = (v) => v >= 100 ? Math.round(v).toString() : v >= 10 ? v.toFixed(1) : v.toFixed(2);

  function chips() {
    const crops = Object.keys(data.countries[country].crops).sort();
    if (!crops.includes(crop)) crop = ["wheat", "rice", "maize"].find((c) => crops.includes(c)) || crops[0];
    $("crops").replaceChildren(...crops.map((c) => {
      const b = el("button", c);
      b.type = "button";
      b.setAttribute("aria-pressed", String(c === crop));
      b.setAttribute("aria-label", c + " yields in " + country);
      b.addEventListener("click", () => { crop = c; show(); });
      return b;
    }));
  }

  function draw() {
    const entry = data.countries[country].crops[crop], box = $("chart");
    const w = box.clientWidth || 600, h = box.clientHeight || 300, pad = { l: 44, r: 12, t: 12, b: 24 };
    box.setAttribute("viewBox", `0 0 ${w} ${h}`);
    box.replaceChildren();
    const last = data.last_year, end = entry.forecast ? last + data.horizon : last;
    const values = entry.tonnes;
    const top = Math.max(entry.attainable, ...values.filter((v) => v !== null), ...(entry.forecast || [0])) * 1.08;
    const x = (year) => pad.l + (w - pad.l - pad.r) * (year - entry.first) / (end - entry.first);
    const y = (v) => pad.t + (h - pad.t - pad.b) * (1 - v / top);
    for (let i = 0; i <= 4; i++) {
      const v = top * i / 4;
      box.append(svg("line", { class: "grid", x1: pad.l, x2: w - pad.r, y1: y(v), y2: y(v) }));
      const label = svg("text", { x: pad.l - 6, y: y(v) + 4, "text-anchor": "end" });
      label.textContent = t(v);
      box.append(label);
    }
    for (let year = Math.ceil(entry.first / 10) * 10; year <= end; year += 10) {
      const label = svg("text", { x: x(year), y: h - 6, "text-anchor": "middle" });
      label.textContent = year;
      box.append(label);
    }
    box.append(svg("line", { class: "att", x1: pad.l, x2: w - pad.r, y1: y(entry.attainable), y2: y(entry.attainable) }));
    if (entry.forecast) {
      const [mid, low, high] = entry.forecast, v = values[values.length - 1];
      box.append(svg("path", { class: "fan", d: `M${x(last)},${y(v)} L${x(end)},${y(high)} L${x(end)},${y(low)} Z` }));
      box.append(svg("path", { class: "fc", d: `M${x(last)},${y(v)} L${x(end)},${y(mid)}` }));
    }
    let d = "", pen = false;
    values.forEach((v, i) => {
      if (v === null) { pen = false; return; }
      d += (pen ? "L" : "M") + x(entry.first + i).toFixed(1) + "," + y(v).toFixed(1);
      pen = true;
    });
    box.append(svg("path", { class: "line", d }));
    for (const i of entry.capped) box.append(svg("circle", { class: "capped", cx: x(entry.first + i), cy: y(values[i]), r: 3 }));
    $("c-title").textContent = `${crop[0].toUpperCase() + crop.slice(1)} in ${country}, tonnes per hectare`;
    $("c-note").textContent = entry.capped.length ? "Yellow dots: at or above the attainable yield, so the true value is higher." : "";
    box.setAttribute("aria-label", `${crop} yield in ${country} from ${entry.first} to ${last}`);
  }

  function figures() {
    const entry = data.countries[country].crops[crop], now = entry.tonnes[entry.tonnes.length - 1];
    const capped = entry.capped.includes(entry.tonnes.length - 1);
    $("t-year").textContent = "Yield in " + data.last_year;
    $("t-now").textContent = now === null ? "–" : (capped ? "≥ " : "") + t(now);
    $("t-att").textContent = t(entry.attainable);
    const share = now === null ? null : Math.min(now / entry.attainable, 1);
    $("t-share").textContent = share === null ? "–" : (capped ? "100%+" : Math.round(share * 100) + "%");
    $("t-meter").style.width = (share || 0) * 100 + "%";
    $("t-fyear").textContent = "Forecast for " + (data.last_year + data.horizon);
    if (entry.forecast) {
      $("t-fc").textContent = t(entry.forecast[0]);
      $("t-range").textContent = `80% range ${t(entry.forecast[1])} to ${t(entry.forecast[2])}`;
    } else {
      $("t-fc").textContent = "–";
      $("t-range").textContent = capped ? "Already at the attainable yield, so the history cannot show where it goes." : "Needs ten unbroken years of data.";
    }
  }

  function pace() {
    const e = data.countries[country].crops[crop];
    $("t-pace").textContent = e.trend_pct === undefined ? "–" : (e.trend_pct > 0 ? "+" : "") + e.trend_pct.toFixed(1) + "%";
    const eta = e.years_to_80;
    const words = e.trend_pct !== undefined && (eta === 0 || eta === null);
    $("t-eta").textContent = e.trend_pct === undefined ? "–" : eta === 0 ? "Reached" : eta === null ? "Not at this pace" : eta + (eta === 1 ? " year" : " years");
    $("t-eta").classList.toggle("word", words);
    $("t-eta-note").textContent = eta > 0 ? "around " + (data.last_year + eta) + ", if the trend holds" : "";
  }

  function fertilizer() {
    const values = data.countries[country].fertilizer, known = values.filter((v) => v !== null);
    const box = $("fert");
    box.replaceChildren();
    if (!known.length) { $("f-now").textContent = "–"; $("f-note").textContent = "No fertilizer data for " + country + "."; return; }
    const lastKnown = values.reduce((a, v, i) => (v !== null ? i : a), 0);
    $("f-now").textContent = Math.round(values[lastKnown]);
    $("f-note").textContent = "kg per hectare of arable land, " + (2002 + lastKnown);
    const w = box.clientWidth || 300, h = 110, top = Math.max(...known) * 1.1;
    const pts = values.map((v, i) => v === null ? null : [6 + (w - 12) * i / (values.length - 1), h - 6 - (h - 12) * v / top]).filter(Boolean);
    box.setAttribute("viewBox", `0 0 ${w} ${h}`);
    const line = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1)).join("");
    box.append(svg("path", { class: "area", d: line + `L${pts[pts.length - 1][0]},${h} L${pts[0][0]},${h} Z` }), svg("path", { d: line }));
  }

  function rank() {
    $("rank").replaceChildren(...data.furthest.slice(0, 7).map((r) => {
      const li = el("li"), b = el("button"), bar = el("i"), fill = el("b");
      b.type = "button";
      fill.style.width = r.reached * 100 + "%";
      bar.append(fill);
      b.append(el("span", `${r.country}, ${r.crop}`), el("em", Math.round(r.reached * 100) + "%"), bar);
      b.addEventListener("click", () => { country = r.country; crop = r.crop; $("country-pick").value = country; show(); $("history").scrollIntoView({ behavior: "smooth" }); });
      li.append(b);
      return li;
    }));
  }

  function fastest() {
    $("fast").replaceChildren(...data.fastest.map((r) => {
      const li = el("li"), b = el("button");
      b.type = "button";
      b.append(el("span", `${r.country}, ${r.crop}`), el("em", "+" + r.pace.toFixed(1) + "%"));
      b.title = `80% of attainable in about ${r.years_to_80} years at this pace`;
      b.addEventListener("click", () => { country = r.country; crop = r.crop; $("country-pick").value = country; show(); });
      li.append(b);
      return li;
    }));
  }

  function facts() {
    const m = results.test.models, ours = m["Boosted trees"], flat = m["No change"];
    const items = [
      [`${results.wheat_check.correlation.toFixed(3)}`, `Agreement between rebuilt and published wheat yields, ${results.wheat_check.pairs.toLocaleString("en")} country-years`],
      [`${ours.mean_abs_error_t_per_ha.toFixed(2)} t`, `Average five-year error, against ${flat.mean_abs_error_t_per_ha.toFixed(2)} t for assuming no change`],
      [`${Math.round(results.test.interval.covered * 100)}%`, `Of real yields fell inside the 80% range, ${results.test.forecasts.toLocaleString("en")} forecasts`],
    ];
    $("facts").replaceChildren(...items.map(([big, text]) => { const li = el("li"); li.append(el("b", big), el("span", text)); return li; }));
  }

  // The address holds the choice, so a view can be shared as a link.
  function remember() {
    const hash = "#" + encodeURIComponent(country) + "/" + crop;
    if (location.hash !== hash) history.replaceState(null, "", hash);
  }

  function fromAddress() {
    const [c, k] = decodeURIComponent(location.hash.slice(1)).split("/");
    if (c && data.countries[c]) { country = c; if (k) crop = k; }
  }

  function show() {
    chips();
    remember();
    figures();
    pace();
    draw();
    fertilizer();
  }

  Promise.all(["data.json", "results.json"].map((f) => fetch(f).then((r) => { if (!r.ok) throw new Error(f); return r.json(); })))
    .then(([d, r]) => {
      data = d;
      results = r;
      fromAddress();
      const names = Object.keys(data.countries).sort();
      if (!names.includes(country)) country = names[0];
      const pick = $("country-pick");
      pick.replaceChildren(...names.map((n) => { const o = el("option", n); o.value = n; return o; }));
      pick.value = country;
      pick.addEventListener("change", () => { country = pick.value; show(); });
      rank();
      fastest();
      facts();
      show();
      window.addEventListener("hashchange", () => { fromAddress(); pick.value = country; show(); });
      const watcher = new ResizeObserver(() => { draw(); fertilizer(); });
      watcher.observe($("chart"));
    })
    .catch(() => { $("c-note").textContent = "The data could not be loaded."; });
}
