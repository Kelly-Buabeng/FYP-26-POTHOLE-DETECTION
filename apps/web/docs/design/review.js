// Review-only layouts. No service calls, real records or persistent actions.
const logo = '<strong class="logo">Roadwatch<span>Ghana</span></strong>';
const names = {
  public: "Public landing",
  citizen: "Citizen overview",
  report: "Report an issue",
  dashboard: "Executive dashboard",
  queue: "Incident management",
  geo: "Geospatial intelligence",
  system: "Design system",
};
const query = new URLSearchParams(location.search);
const view = query.get("view");
const arrow = icon("right", 17);
const next = icon("next", 16);
const down = icon("down", 15);
const btn = (label, key = "") => `<span class="btn">${key ? icon(key, 17) : ""}${label}</span>`;
const heading = (label, action = "") =>
  `<div class="between"><h2>${label}</h2>${action ? '<b class="more">' + action + next + "</b>" : ""}</div>`;
const foot = "<footer>A Neuvora Product <span>Design study · Simulated data</span></footer>";
const identity = `<div class="account">${icon("bell")}<b class="avatar">AM</b></div>`;
const landing = `
<header class="mast">${logo}<nav><a href="#process">How it works</a><a href="#safety">Safety guidance</a></nav><span class="primary">Sign in ${arrow}</span><details class="mobile"><summary aria-label="Menu">${icon("menu")}</summary><nav><a href="#process">How it works</a><a href="#safety">Safety guidance</a></nav></details></header>
<main class="landing">
 <section class="lead"><h1>Report a road issue.<br><span>Follow the response.</span></h1>
 <div><p>Flag hazards, track repairs and help authorities understand where Ghana’s roads need attention.</p>
 <b class="inline">Sign in to report ${icon("arrow", 18)}</b></div></section>
 <figure><img alt="Aerial view of the sweeping ramps of Kwame Nkrumah Interchange in Accra" src="accra.jpg">
 <figcaption><b>Kwame Nkrumah Interchange, Accra</b><span><a href="https://commons.wikimedia.org/wiki/File:Circle_the_Wonderland.jpg">Goldenwabbit · Circle the Wonderland</a> / <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></span></figcaption></figure>
 <section class="process" id="process">${[
   [
     "Report safely",
     "Stop in a safe place. Describe the issue and confirm its location without entering traffic.",
   ],
   [
     "Track the work",
     "Check your reports for updates from verification through repair and independent review.",
   ],
   [
     "Inform maintenance",
     "Linked reports help teams assess a single incident, identify recurring problems and plan work.",
   ],
 ]
   .map(([s, t], i) => `<div><small>0${i + 1}</small><h2>${s}</h2><p>${t}</p></div>`)
   .join("")}</section>
 <p id="safety">Roadwatch Ghana is not an emergency service. For immediate danger, contact local emergency services.</p>
</main>${foot}`;
const citizenNav = `<nav class="dock">${["Overview", "Explore", "Report", "My reports", "Account"]
  .map((s, i) => {
    const content = icon(["home", "map", "plus", "report", "person"][i], 20) + s;
    return i === 0 || i === 2
      ? `<a href="?view=${i === 0 ? "citizen" : "report"}">${content}</a>`
      : `<span>${content}</span>`;
  })
  .join("")}</nav>`;
const citizenHeader = `<header class="mast">${logo}${citizenNav}${identity}</header>`;
const citizen = `${citizenHeader}
<main class="personal">
 <div class="intro between"><div><small>Monday, 14 December · Accra</small><h1>Good morning, Ama</h1></div>
 <a class="primary" href="?view=report">${icon("plus")}Report an issue</a></div>
 <div class="columns"><div>
 ${heading("My reports", "View all")}
 ${[
   [4, "Blocked gutter", "Ring Road West", "Under verification", "pending", "Today"],
   [1, "Pothole", "Castle Road", "Repair scheduled", "scheduled", "12 Dec"],
   [10, "Streetlight outage", "Liberation Road", "Resolution verified", "verified", "9 Dec"],
 ]
   .map(
     ([n, name, place, status, tone, date]) =>
       `<div class="row citizenRow"><i>${icon(n, 23)}</i><div><b>${name}</b><small>${place}</small></div><div class="state"><b class="${tone}">${status}</b><small>${date}</small></div>${next}</div>`,
   )
   .join("")}
 <div class="row draft">${icon("report")}<b>1 saved draft</b><span>On this device</span>${next}</div>
 </div>
 <section class="near">${heading("Near you", "Explore")}
 <div class="mapInset">${icon("map", 23)}<div><b>Osu, Accra</b><small>3 issues near this area</small></div>${arrow}</div>
 <h3>Maintenance update</h3><p>Drain clearing is scheduled on Castle Road on 16 December.</p>
 <small>Updated today at 08:40 GMT</small>
 <details><summary>${icon("shield")} Safe reporting ${down}</summary><p>Stop safely before reporting. Stay clear of traffic when taking a photo.</p></details></section></div>
 </main>${foot}`;
const allNames = [
  "Road surface defects",
  "Unpaved and gravel road deterioration",
  "Road shoulders and edges",
  "Drainage infrastructure",
  "Flooding and water-related hazards",
  "Bridges and structural assets",
  "Traffic signals",
  "Road signs and directional information",
  "Road markings and delineation",
  "Street lighting and electrical infrastructure",
  "Speed control infrastructure",
  "Roadside safety barriers",
  "Pedestrian infrastructure",
  "Accessibility infrastructure",
  "Public transport and cycling infrastructure",
  "Physical road obstructions",
  "Geological and environmental hazards",
  "Roadworks and construction defects",
  "Road encroachment and obstruction of public space",
  "Temporary traffic incidents",
  "Road design and recurring safety concerns",
  "Unclassified infrastructure issues",
];
const timeline = (rows) =>
  `<ol class="timeline">${rows.map(([a, b]) => `<li><b>${a}</b><small>${b}</small></li>`).join("")}</ol>`;
const report = `
<header class="mast">${logo}<a href="?view=citizen">${icon("back", 17)} Overview</a>${btn("Save draft")}</header>
<main class="form">
 <aside><small>New report</small>${timeline([
   ["Issue", "Drainage infrastructure"],
   ["Details", "Location and evidence"],
   ["Review", "Confirm before sending"],
 ])}</aside>
 <section><small>Step 2 of 3 · New report</small><h1>Report details</h1>
 <p>Stay out of traffic. Take photos only when safe.</p>
 <label for="category">Category</label>
 <div class="select">${icon(4, 22)}<select id="category">${allNames.map((s, i) => `<option ${i === 3 ? "selected" : ""}>${s}</option>`).join("")}</select>${down}</div>
 <div id="subtype"><b class="label">Type of issue</b><div class="input">Blocked gutter ${down}</div></div>
 <b class="label">Location</b><div class="input">${icon("pin")}Ring Road West, Accra <u>Adjust</u></div>
 <small>Approximate location · You can also enter it manually.</small>
 <b class="label">Evidence</b><div class="upload">${icon("camera", 23)}<b>Add a photo</b><small>Take a photo or choose a file</small></div>
 <label for="notes">Description</label><textarea id="notes" rows="2" placeholder="Describe what you saw"></textarea>
 <div class="between actions"><b>${icon("back", 16)} Back</b><span class="primary">Review report ${arrow}</span></div>
 <details><summary>Submission and validation examples ${down}</summary>
 <p class="negative">Location missing. Enter a road or adjust the map.</p>
 <p>Queued on this device. Waiting for a connection.</p>
 <p class="verified">Received by the service · Report RP-1624</p></details>
 </section></main>${foot}`;
const incidents = [
  [1482, 5, "Flooded road", "Ring Road West", 5, "Acknowledged", "08:42"],
  [1479, 7, "Signal outage", "Castle Road", 4, "Routed", "08:38"],
  [1478, 4, "Blocked gutter", "Liberation Road", 3, "Assigned", "08:21"],
  [1477, 1, "Pothole", "Independence Ave", 3, "In progress", "08:12"],
  [1475, 3, "Edge drop-off", "Ring Road West", 4, "Verified", "07:56"],
  [1472, 10, "Streetlight outage", "High Street", 2, "On hold", "07:43"],
  [1470, 6, "Damaged railing", "Ring Road West", 3, "Routed", "07:31"],
  [1468, 8, "Faded sign", "Liberation Road", 1, "Assigned", "07:25"],
];
const severity = ["", "Minor", "Low", "Moderate", "High", "Critical"];
const level = (n) =>
  `<b class="level" style="color:var(--${severity[n].toLowerCase()})">${n} · ${severity[n]}</b>`;

function workspace(title, active, content) {
  const nav = [
    ["dashboard", "Overview", "grid"],
    ["queue", "Incidents", "inbox"],
    ["geo", "Incident map", "map"],
    ["", "Inspections", "check"],
    ["", "Maintenance", "tools"],
    ["", "Assets", 6],
    ["", "Analytics", "chart"],
    ["", "Review queue", "shield"],
  ]
    .map(([id, name, key], i) => {
      const label = icon(key, 18) + name;
      return (
        (["Workspace", "", "", "Operations", "", "", "Intelligence", ""][i]
          ? `<small>${["Workspace", "", "", "Operations", "", "", "Intelligence"][i]}</small>`
          : "") +
        (id
          ? `<a class="${id === active ? "current" : ""}" href="?view=${id}">${label}</a>`
          : `<span>${label}</span>`)
      );
    })
    .join("");
  return `<div class="work"><aside>${logo}<nav>${nav}</nav><small>A Neuvora Product</small></aside><main>
 <header><details class="mobile"><summary aria-label="Menu">${icon("menu")}</summary><nav>${nav}</nav></details>
 <div class="mobile">${logo}</div>
 <b class="org">Accra · Demo office ${down}</b>
 <div class="account">${icon("bell", 19)}<b class="avatar">EA</b></div></header>
 <div class="body">
 <div class="between title"><div><h1>${title}</h1><small>Simulated data · 14 Dec 2026, 09:00 GMT</small></div>
 <div class="actions">${btn("Accra " + down, "map")}${btn("Filters", "filters")}</div></div>
 ${content}</div></main></div>`;
}
const reports = [38, 48, 41, 62, 53, 45, 56];
const created = [19, 28, 23, 31, 37, 24, 32];
function plot(narrow) {
  const w = narrow ? 330 : 580;
  const x = (i) => 30 + (i * (w - 48)) / 6;
  const path = (values) => values.map((v, i) => x(i) + "," + (202 - v * 2.2)).join(" ");
  return `<svg class="${narrow ? "narrow" : "wide"}" viewBox="0 0 ${w} 238" role="img" aria-label="Daily intake. Reports peak at 62 on 10 December and incidents peak at 37 on 11 December.">
 ${[0, 20, 40, 60, 80].map((v) => `<path d="M30 ${202 - v * 2.2}H${w - 12}" stroke="var(--rule)"/><text x="10" y="${206 - v * 2.2}">${v}</text>`).join("")}
 ${reports.map((_, i) => `<text x="${x(i)}" y="228">${i + 7}${narrow ? "" : " Dec"}</text>`).join("")}
 ${[reports, created].map((a, k) => `<g stroke="var(--series-${k ? "b" : "a"})" fill="white" stroke-width="2.5"><polyline points="${path(a)}" fill="none" stroke-dasharray="${k ? "5 4" : "none"}"/>${a.map((v, i) => `<circle r="3.8" cx="${x(i)}" cy="${202 - v * 2.2}"/>`).join("")}</g>`).join("")}</svg>`;
}
const table = `<details><summary>Daily counts · 7–13 Dec ${down}</summary><table><thead><tr><th>Dec</th><th>Reports</th><th>Incidents</th></tr></thead><tbody>${reports.map((v, i) => `<tr><td>${i + 7}</td><td>${v}</td><td>${created[i]}</td></tr>`).join("")}</tbody></table></details>`;
const dashboard = workspace(
  "Operations overview",
  "dashboard",
  `
 <div class="metrics">${[
   ["Accepted reports", "343", "7–13 Dec · submissions"],
   ["New incidents", "194", "7–13 Dec · unique issues"],
   ["Active incidents", "286", "14 Dec · 09:00 GMT"],
   ["Median backlog age", "72 h", "280 of 286 cycles dated"],
 ]
   .map(([s, v, d]) => `<div><b>${s}</b><strong>${v}</strong><small>${d}</small></div>`)
   .join("")}</div>
 <div class="graphs"><section class="trend"><h2>Daily intake</h2><p><span>Accepted reports</span><span>New incidents</span></p>
 ${plot(false)}${plot(true)}${table}</section>
 <section class="distribution"><h2>Active incidents by severity</h2><small>286 incidents · 14 Dec, 09:00 GMT</small>
 ${[8, 42, 112, 65, 47, 12].map((v, i) => `<div class="bar"><span>${severity[5 - i] || "Unknown"}</span><div><i style="width:${(100 * v) / 112}%;background:var(--${severity[5 - i]?.toLowerCase() || "edge"})"></i></div><b>${v}</b></div>`).join("")}
 </section></div>
 <section class="critical">${heading("Critical incidents", "View all 8")}
 ${[
   [5, "Flooded road", "Ring Road West", "Acknowledged", "08:42"],
   [7, "Conflicting signals", "High Street", "Assigned", "07:19"],
 ]
   .map(
     ([n, s, p, t, h]) =>
       `<a class="row alert" href="?view=queue">${icon(n, 21)}<b>${s}</b><span>${p}</span>${level(5)}<span>${t}</span><small>${h}</small>${next}</a>`,
   )
   .join("")}</section>`,
);
const queue = workspace(
  "Incidents",
  "queue",
  `
 <div class="tools"><div class="input">${icon("search", 18)} Search by ID, road or issue</div>${btn("All severities " + down)}${btn("Active " + down)}</div>
 <div class="split"><section>
 <table class="records"><thead><tr><th>Incident</th><th>Severity</th><th>State</th><th>Updated ↓</th></tr></thead>
 <tbody>${incidents.map(([id, n, name, place, s, state, time], i) => `<tr><td><div class="titleCell">${icon(n, 20)}<div><b>${name}</b><small>${id} · ${place}</small></div></div></td><td>${level(s)}</td><td>${state}</td><td>${time}</td></tr>`).join("")}</tbody></table>
 <div class="between pager">1–8 of 286 active incidents <b>Next ${next}</b></div></section>
 <section class="detail"><small>Selected　/　INC-1482</small><h2>Flooded road</h2><p>Ring Road West · Accra</p>
 <dl><dt>Severity</dt><dd>${level(5)}</dd><dt>Priority</dt><dd>Pending review</dd><dt>Linked reports</dt><dd>6</dd><dt>State</dt><dd>Acknowledged</dd></dl>
 <span class="primary">Review incident ${arrow}</span>
 <h3>Recent activity</h3>${timeline([
   ["Acknowledged", "08:42"],
   ["Routed to demo office", "08:33"],
   ["Verification recorded", "08:26"],
 ])}
 </section></div>`,
);
// Schematic streets and blocks, drawn locally without geographic data.
const points = [
  [318, 218],
  [470, 281],
  [512, 124],
  [231, 382],
  [122, 161],
];

const mapView = workspace(
  "Incident map",
  "geo",
  `
 <div class="geography">
 <section class="map">
 <svg viewBox="0 0 650 540" preserveAspectRatio="none" aria-hidden="true">
 <defs>
          <pattern id="blocks" width="97" height="74" patternUnits="userSpaceOnUse">
            <rect width="97" height="74" fill="var(--road)"/>
            <path fill="var(--land)" d="M3 3h54v68H3zm59 0h32v38H62zm0 43h32v25H62z"/>
            <path fill="var(--block)" d="M9 9h14v11H9zm20 0h23v10H29zM10 30h36v9H10zm0 18h18v18H10zm28 0h14v13H38zm30-37h16v24H68zm-1 40h22v9H67z"/>
          </pattern>
          <path id="roads" d="M-10 116L318 218Q404 231 460 283T670 343M-10 534L231 382 318 218 268-8M350 623L471 281 512 124 660 50M-12 266L340 105 590-19M88-20L122 161 150 324 275 488 262 610M-10 356L231 382 432 406 663 470M604-30L565 230 623 630"/>
        </defs>
        <rect x="-200" y="-200" width="1100" height="1100" fill="url(#blocks)" transform="rotate(17 300 180)"/>
        <path fill="var(--park)" d="M20 12l102 21-19 74-90-25zM343 242l76 37-36 93-110-21zM491 411l60 17-14 43-61-15z"/>
        <path stroke="var(--water)" stroke-width="25" fill="none" d="M-20 423Q65 380 118 453T305 496 680 565"/>
        <path stroke="var(--boundary)" stroke-width="2" stroke-dasharray="7 6" fill="none" d="M-10 218L193 287 356 1"/>
        <use href="#roads" stroke="#c7c8cc" stroke-width="17" fill="none"/>
        <use href="#roads" stroke="white" stroke-width="14" fill="none"/>
 </svg>
 <span class="street ring">Ring Road West</span><span class="street castle">Castle Road</span><span class="street park">Gardens</span>
 ${points.map(([x, y], i) => `<button class="marker" data-id="${i}" style="left:${(100 * x) / 650}%;top:${(100 * y) / 540}%;--ink:var(--${severity[incidents[i][4]].toLowerCase()})" aria-label="${i + 1}. ${incidents[i][2]}, ${severity[incidents[i][4]]}"><b>${i + 1}</b></button>`).join("")}
 <div class="layers">${btn("Layers " + down, "layers")}</div>
 <div class="zoom">+<hr>−</div>
 <div class="legend">${level(5)} ${level(4)} ${level(3)}</div>
 <small>Illustrative streets · fictional locations</small>
 </section>
 <section class="list"><h2>5 incidents in view</h2><small>Active · Last updated first</small>
 ${points
   .map((_, i) => {
     const [, n, s, p, v] = incidents[i];
     return `<button class="row" data-id="${i}">${icon(n, 22)}<span><b>${i + 1}. ${s}</b><small>${p}</small>${level(v)}</span>${next}</button>`;
   })
   .join("")}
 <p class="accuracy" aria-live="polite"></p></section></div>`,
);
const specimen = `<main class="spec">
<div class="marks"><div>${logo}<small>Standard</small></div><div data-tone="dark">${logo}<small>Reverse</small></div><div>${logo}<small>Navigation</small></div></div>
<div class="swatch">${["n950", "n800", "n500", "n200", "n50", "n0"]
  .map(
    (n, i) =>
      `<div style="background:var(--${n});color:${i < 3 ? "white" : "#111"}">${["Carbon", "Graphite", "Slate", "Ash", "Off-white", "White"][i]}<small>${getComputedStyle(
        document.documentElement,
      )
        .getPropertyValue("--" + n)
        .trim()
        .toUpperCase()}</small></div>`,
  )
  .join("")}</div>
<div class="samples">
<section><h2>Controls</h2><div class="actions"><span class="primary">Continue ${arrow}</span>${btn("Save draft")}</div>
<div class="input focused">${icon("search", 17)}Search incidents</div>
<div class="input">Select category ${down}</div><p class="negative">Select a category to continue.</p>
<div class="actions">${btn("Filters", "filters")}${btn("Today", "calendar")}</div></section>
<section><h2>Navigation & data</h2><div class="tabs"><b>Incidents</b>Reports　 Assets</div>
<table><thead><tr><th>Incident</th><th>Severity</th></tr></thead><tbody><tr><td>Flooded road</td><td>${level(5)}</td></tr><tr><td>Signal outage</td><td>${level(4)}</td></tr></tbody></table>
${timeline([
  ["Repair completed", "13 Dec · 15:30"],
  ["Under review", "Independent verification pending"],
])}</section>
<section><h2>Feedback</h2><div class="prompt"><h3>Discard this draft?</h3><p>The saved details will be removed.</p><div class="actions">${btn("Keep draft")}<b class="negative">Discard</b></div></div>
<p class="verified">${icon("check")} Saved on this device</p>
<p class="loading">Loading reports</p><p>${icon("inbox")} No matches. <u>Clear filters</u></p><p><b class="cluster">12</b> Map cluster · 12 incidents</p></section></div>
${heading("Reporting categories")}
<div class="categories">${categories.map(([name], i) => `<div>${icon(i + 1, 24)}<small>RW${String(i + 1).padStart(2, "0")}</small>${name}</div>`).join("")}</div>
</main>${foot}`;
const studies = {
  public: landing,
  citizen,
  report,
  dashboard,
  queue,
  geo: mapView,
  system: specimen,
};

let observer;
function gallery() {
  observer?.disconnect();
  const mobile = location.hash === "#mobile";
  const width = mobile ? 390 : 1440,
    height = mobile ? 910 : 1100;
  document.body.className = "gallery";
  document.body.innerHTML = `<header><b>Roadwatch Ghana <span>/ Visual review</span></b><nav><a href="#desktop" aria-current="${!mobile}">Desktop</a><a href="#mobile" aria-current="${mobile}">Mobile</a></nav></header>
 <p>Option C · Simulated data · Select a preview to open the full responsive study. Controls are illustrative.</p>
 <main class="sheet ${mobile ? "phones" : ""}">${Object.entries(names)
   .map(
     ([id, name], i) =>
       `<a href="?view=${id}"><b>0${i + 1}　${name} ↗</b><div style="aspect-ratio:${width}/${height}"><iframe inert tabindex="-1" title="${name}" src="?view=${id}&preview" width="${width}" height="${height}"></iframe></div></a>`,
   )
   .join("")}
 <section class="end">${logo}<p>A Neuvora Product</p><small>Inter · Carbon, graphite and ash</small><small>Photography by Goldenwabbit · Circle the Wonderland · CC BY-SA 4.0</small></section></main>`;
  observer = new ResizeObserver((entries) =>
    entries.forEach(
      ({ target, contentRect }) =>
        (target.firstElementChild.style.transform = "scale(" + contentRect.width / width + ")"),
    ),
  );
  document.querySelectorAll(".sheet a div").forEach((frame) => observer.observe(frame));
}
if (Object.hasOwn(studies, view)) {
  document.title = names[view] + " · Roadwatch Ghana review";
  document.body.className = view;
  if (query.has("preview")) document.documentElement.className = "preview";
  document.body.innerHTML = studies[view];
  document
    .querySelectorAll(".mobile a")
    .forEach((a) => (a.onclick = () => (a.closest("details").open = false)));
  if (view === "geo") {
    const targets = document.querySelectorAll("[data-id]");
    function select(i) {
      targets.forEach((el) => el.setAttribute("aria-pressed", String(el.dataset.id === i)));
      document.querySelector(".accuracy").innerHTML =
        icon("locate", 18) + " " + incidents[i][2] + " · Approximate location";
    }
    targets.forEach((el) => (el.onclick = () => select(el.dataset.id)));
    select("0");
  }
  if (view === "report") {
    const field = document.querySelector("select");
    field.onchange = () => {
      document.querySelector(".select svg").outerHTML = icon(field.selectedIndex + 1, 22);
      document.querySelector("#subtype .input").innerHTML =
        field.selectedIndex === 3
          ? "Blocked gutter " + down
          : field.selectedIndex === 21
            ? "Describe the issue for review"
            : "Choose a type " + down;
      document.querySelector(".timeline small").textContent = field.value;
    };
  }
} else {
  gallery();
  window.addEventListener("hashchange", gallery);
}
