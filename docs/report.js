const labels = {arrival:"Last delivery", observed:"Reported time", revision:"Source revision"};
const notes = {
  "Clean":"Every report arrives on time, once, with an accurate clock.",
  "Retries only":"10% of reports arrive again. A retry can overwrite a newer record.",
  "Delays only":"Each report has a 15% chance of arriving over a minute late.",
  "Clock only":"5% of servers report a final timestamp 90 seconds behind true time.",
  "All faults":"15% delay probability · 10% retried reports · 5% of servers with clock resets"
};
const choices = document.querySelector("#choices");
const metric = document.querySelector("#metric");
const chart = document.querySelector("#chart");
let scenario = "All faults";
function render() {
  for (const button of choices.children) {
    button.setAttribute("aria-pressed", button.textContent === scenario);
  }
  document.querySelector("#note").textContent = notes[scenario];
  const total = metric.value === "stale_assets" ? 100000 : 20000;
  chart.replaceChildren();
  for (const row of results.filter(r => r.scenario === scenario)) {
    const count = Number(row[metric.value]);
    const pct = 100 * count / total;
    const line = document.createElement("div");
    line.innerHTML = `<div class="row"><span>${labels[row.rule]}</span>
      <strong>${count.toLocaleString("en-US")} · ${pct.toFixed(2)}%</strong></div>
      <div class="track"><div class="${row.rule}" style="width:${pct}%"></div></div>`;
    chart.append(line);
  }
  const caption = document.createElement("small");
  caption.textContent = total === 100000 ? "Share of 100,000 servers" : "Share of 20,000 retirements";
  chart.append(caption);
}
for (const name of Object.keys(notes)) {
  const button = document.createElement("button");
  button.textContent = name;
  button.onclick = () => { scenario = name; render(); };
  choices.append(button);
}
metric.onchange = render;
render();
