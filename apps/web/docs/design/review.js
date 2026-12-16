// Static artboards. Only the gallery links and sizing are interactive.
const logo = '<strong class="logo"><img src="mark.svg" alt="">Roadwatch Ghana</strong>';
const chevron = icon("down", 16);
const landing = `
  <div class="mast">${logo}<b>How it works</b><b>About</b><b>Help</b><b class="outline">Sign in ${icon("right")}</b></div>
  <div class="hero">
    <h2>See a road issue?<br><em>Report it safely.</em></h2>
    <p>From a blocked drain to a broken traffic light,<br>share what you see and follow the response.</p>
    <div class="row"><b class="btn">Sign in to report ${icon("right")}</b><u>Create an account</u></div>
  </div>
  <div class="strip">
    <div>${icon(1, 32)}<b>Describe the issue</b></div>
    <div>${icon("map", 32)}<b>Confirm the location</b></div>
    <div>${icon("report", 32)}<b>Track your report</b></div>
  </div>
  <footer>A Neuvora Product <span>Roadwatch Ghana is not an emergency service.</span></footer>`;

const phone = `
  <div class="top">${logo}${icon("bell", 24)}</div>
  <div class="greet"><h2>Good morning, Ama</h2><p>Follow the issues you’ve reported.</p></div>
  <div class="pad">
    <div class="row between"><h3>My reports</h3><u>View all</u></div>
    ${[
      [4, "Blocked gutter", "Ring Road West", "Under verification", "pending"],
      [1, "Pothole", "Castle Road", "Repair scheduled", "scheduled"],
      [10, "Streetlight outage", "Liberation Road", "Resolution verified", "verified"],
    ]
      .map(
        ([n, name, place, status, tone]) =>
          `<div class="issue">${icon(n, 26)}<div><b>${name}</b><small>${place}</small><strong class="${tone}">${status}</strong></div>${icon("next")}</div>`,
      )
      .join("")}
    <div class="row between drafts"><b>Saved drafts</b><span>1 on this device ${icon("next", 16)}</span></div>
  </div>
  <div class="dock">${["Overview", "Explore", "Report", "My reports", "Account"].map((s, i) => `<b>${icon(["home", "map", "plus", "report", "person"][i], 22)}${s}</b>`).join("")}</div>`;

const report = `
  <div class="top">${icon("back", 24)}<b>New report</b><u>Save draft</u></div>
  <div class="pad">
    <div class="steps"></div><small>Step 1 of 4 · Issue</small>
    <h2>What did you see?</h2>
    <p>Report only when safely stopped. Stay out of traffic, even for a photo.</p>
    <div class="field">${icon("search")} Search issues, e.g. pothole</div>
    <div class="row between"><h3>Choose a category</h3><u>All 22</u></div>
    ${[
      [1, "Road surface defects"],
      [4, "Drainage infrastructure"],
      [5, "Flooding"],
      [7, "Traffic signals"],
    ]
      .map(
        ([n, name]) =>
          `<div class="choice ${n === 4 ? "chosen" : ""}">${icon(n, 24)}${name}<i></i></div>`,
      )
      .join("")}
    <b>Type of issue</b><div class="field between">Blocked gutter ${chevron}</div>
    <b class="btn">Continue to location ${icon("right")}</b>
  </div>`;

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
  return `<aside>${logo}
    ${[
      "Workspace",
      "Overview",
      "Operations",
      "Incidents",
      "Inspections",
      "Maintenance",
      "Infrastructure",
      "Map",
      "Assets",
      "Intelligence",
      "Analytics",
      "Verification",
      "Review queue",
    ]
      .map((item, i) => {
        const key = [
          "",
          "grid",
          "",
          "report",
          "check",
          18,
          "",
          "map",
          6,
          "",
          "chart",
          "",
          "shield",
        ][i];
        return key
          ? `<div class="${item === active ? "current" : ""}">${icon(key, 19)}${item}</div>`
          : `<small>${item}</small>`;
      })
      .join("")}
    <p>A Neuvora Product</p></aside>
    <article>
      <div class="top"><b>Accra · Demo office ${chevron}</b><span>Simulated data · 14 Dec 2026, 09:00 GMT</span>${icon("bell")}<b class="avatar">EA</b></div>
      <div class="title"><h2>${title}</h2><b class="outline">${icon("map", 18)} Accra ${chevron}</b><b class="outline">${icon("filters", 18)} Filters</b></div>
      ${content}
    </article>`;
}

const reports = [38, 48, 41, 62, 53, 45, 56];
const created = [19, 28, 23, 31, 37, 24, 32];
function plot(values, key) {
  const points = values.map((v, i) => [35 + 78 * i, 206 - v * 2.3]);
  return `<g stroke="var(--series-${key})" stroke-width="3" fill="white">
    <polyline fill="none" stroke-dasharray="${key === "b" ? "7 4" : "none"}" points="${points.join(" ")}"/>
    ${points.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="4"/><text x="${x}" y="${y + (key === "a" ? -12 : 21)}" stroke="none" fill="var(--text)">${values[i]}</text>`).join("")}</g>`;
}
const dashboard = workspace(
  "Operations overview",
  "Overview",
  `
  <div class="metrics">${[
    ["Accepted reports", "343", "7–13 Dec · submissions"],
    ["New incidents", "194", "7–13 Dec · unique issues"],
    ["Active incidents", "286", "At 09:00 · 14 Dec"],
    ["Median backlog age", "72 h", "280 of 286 cycles dated"],
  ]
    .map(([s, v, d]) => `<div><b>${s}</b><strong>${v}</strong><small>${d}</small></div>`)
    .join("")}</div>
  <div class="graphs">
    <section><h3>Daily intake</h3>
      <p><b>— Accepted reports</b> <b>– – New incidents</b></p>
      <svg viewBox="0 0 540 240" role="img" aria-label="Daily counts from 7 to 13 December. Accepted reports peak at 62 on Thursday, new incidents at 37 on Friday.">
        ${[0, 20, 40, 60, 80].map((n) => `<path d="M35 ${206 - n * 2.3}h480" stroke="var(--rule)"/><text x="12" y="${211 - n * 2.3}">${n}</text>`).join("")}
        ${reports.map((_, i) => `<text x="${35 + 78 * i}" y="232">${i + 7} Dec</text>`).join("")}
        ${plot(reports, "a")}${plot(created, "b")}
      </svg>
    </section>
    <section><h3>Active incidents by severity</h3><small>286 incidents · 14 Dec, 09:00</small>
      ${[8, 42, 112, 65, 47, 12].map((v, i) => `<div class="bar"><span>${severity[5 - i] || "Unknown"}</span><i style="width:${v * 1.4}px;background:var(--${severity[5 - i]?.toLowerCase() || "edge"})"></i><b>${v}</b></div>`).join("")}
    </section>
  </div>
  <div class="note"><h3>Critical incidents</h3><u>View all 8 ${icon("right", 16)}</u></div>
  <div class="alert">${icon(5, 26)}<b>Flooded road</b> Ring Road West ${level(5)} <span>Acknowledged</span> 08:42 ${icon("next")}</div>`,
);

const queue = workspace(
  "Incidents",
  "Incidents",
  `
  <div class="tools"><div class="field">${icon("search")} Search by ID, road or issue</div><b class="outline">All severities ${chevron}</b><b class="outline">Active ${chevron}</b></div>
  <div class="split"><section>
    <table><thead><tr><th>Incident</th><th>Severity</th><th>State</th><th>Updated ↓</th></tr></thead>
    <tbody>${incidents.map(([id, n, name, place, s, state, time]) => `<tr><td><b>${name}</b><small>${id} · ${place}</small></td><td>${level(s)}</td><td>${state}</td><td>${time}</td></tr>`).join("")}</tbody></table>
    <footer>1–8 of 286 active incidents <b>Previous　 Next →</b></footer>
  </section>
  <section class="detail"><small>INC-1482 · Selected</small><h3>Flooded road</h3><p>Ring Road West · Accra</p>
    <dl><dt>Severity</dt><dd>${level(5)}</dd><dt>Priority</dt><dd>Pending review</dd><dt>Linked reports</dt><dd>6</dd><dt>State</dt><dd>Acknowledged</dd></dl>
    <b class="btn">Review incident ${icon("right")}</b>
    <h4>Recent activity</h4>
    <p>08:42　<b>Acknowledged</b></p><p>08:33　Routed to demo office</p><p>08:26　Verification recorded</p>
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
  "Map",
  `
  <div class="geography">
    <section class="list"><h3>5 incidents in view</h3><small>Active · sorted by last update</small>
      ${points
        .map((_, i) => {
          const [, n, name, place, s] = incidents[i];
          return `<div class="issue">${icon(n, 24)}<div><b>${i + 1}. ${name}</b><small>${place}</small>${level(s)}</div>${icon("next", 16)}</div>`;
        })
        .join("")}
    </section>
    <section class="map">
      <svg viewBox="0 0 650 600" role="img" aria-label="Fictional street layout. Numbered markers correspond to the five listed incidents. The shaded circle indicates uncertain location.">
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
        <use href="#roads" stroke="#c1bfae" stroke-width="17" fill="none"/>
        <use href="#roads" stroke="white" stroke-width="14" fill="none"/>
        <g font-size="14" font-weight="600" fill="var(--map-label)" text-anchor="middle" stroke="white" stroke-width="3" paint-order="stroke">
          <text transform="translate(215 187) rotate(17)">Ring Road West</text>
          <text transform="translate(447 366) rotate(-70)">Castle Road</text>
          <text transform="translate(497 195) rotate(-75)">Liberation Road</text>
          <text x="334" y="306">Gardens</text>
          <text transform="translate(115 453) rotate(-32)">Independence Ave</text>
        </g>
        <circle cx="318" cy="218" r="53" fill="#304fd118" stroke="var(--focus)" stroke-dasharray="5 3" stroke-width="2"/>
        ${points
          .map(
            ([x, y], i) => `<g transform="translate(${x} ${y})">
          ${i ? "" : '<circle r="25" fill="white" stroke="var(--text)" stroke-width="3"/>'}
          <circle r="19" fill="var(--${severity[incidents[i][4]].toLowerCase()})" stroke="white" stroke-width="3"/>
          <text text-anchor="middle" y="6" fill="white" font-weight="700" font-size="19">${i + 1}</text></g>`,
          )
          .join("")}
      </svg>
      <b class="outline">${icon("layers")} Layers ${chevron}</b><div class="zoom">+<hr>−</div>
      <div class="legend"><b>Severity</b> ${level(5)} ${level(4)} ${level(3)} <span>◌ Approximate location</span></div>
      <small>Illustrative streets · fictional locations</small>
    </section>
  </div>`,
);

const specimen = `
  <div class="identity" data-tone="dark">${logo}<span>A Neuvora Product</span><b>Design study　 /　 01</b></div>
  <div class="palette">${["night", "pine", "paint", "clay", "paper"]
    .map(
      (c, i) =>
        `<div style="background:var(--${c});color:var(--${[2, 4].includes(i) ? "text" : "n0"})">${["Forest", "Pine", "Road paint", "Clay", "Paper"][i]}<br>${getComputedStyle(
          document.documentElement,
        )
          .getPropertyValue("--" + c)
          .trim()
          .toUpperCase()}</div>`,
    )
    .join("")}</div>
  <div class="samples">
    <section><small>Source Sans 3　/　400 – 700</small><h2>Road condition</h2><p>Ring Road West · Accra</p>
      <strong>1,286　 GHS 4,520.00</strong>
    </section>
    <section><small>Controls　/　Focus</small><div class="row"><b class="btn">Continue ${icon("right")}</b><b class="outline">Save draft</b></div><div class="field">${icon("search")} Search incidents</div></section>
    <section><small>Severity　/　Physical risk</small>${[1, 2, 3, 4, 5].map(level).join("")}</section>
  </div>
  <div class="labels"><h3>Reporting categories</h3><span>24 px　 /　Original icon sketches · short labels</span></div>
  <div class="categories">${categories.map(([name], i) => `<div>${icon(i + 1, 24)}<small>RW${String(i + 1).padStart(2, "0")}</small>${name}</div>`).join("")}</div>`;

function study(id, name, html, kind = "desk") {
  const width = kind === "phone" ? 390 : 1200;
  const height = kind === "phone" ? 816 : 768;
  return `<figure id="${id}" style="--w:${width};--h:${height}">
    <figcaption><a href="#${id}">${name} ↗</a><a href="#sheet">All studies ×</a></figcaption>
    <div class="frame"><div class="art ${kind}">${html}</div></div>
  </figure>`;
}
document.querySelector("#sheet").innerHTML =
  study("public", "01　Public landing", landing, "public") +
  '<div class="pair">' +
  study("citizen", "02　Citizen workspace", phone, "phone") +
  study("report", "03　New report", report, "phone") +
  "</div>" +
  study("dashboard", "04　Executive dashboard", dashboard) +
  study("queue", "05　Incident management", queue) +
  study("geo", "06　Geospatial intelligence", mapView) +
  study("system", "07　Design system", specimen, "specimen");

const observer = new ResizeObserver((entries) => {
  for (const { target, contentRect } of entries) {
    const art = target.firstElementChild;
    art.style.transform = "scale(" + contentRect.width / art.offsetWidth + ")";
  }
});
document.querySelectorAll(".frame").forEach((frame) => observer.observe(frame));
