// HomeSaldo sidebar panel: dashboard, components, settings and logbook.
// Plain web component without a build step, so anyone can read and change it.

const TEXTS = {
  en: {
    tabs: { dashboard: "Dashboard", components: "Appliances", settings: "Settings", logbook: "Logbook" },
    solar: "Sun", grid: "Grid", signal: "Control signal",
    importing: "importing", exporting: "exporting", balanced: "no import or export",
    simulationCount: (n, m) => `Simulation: ${n} of ${m} appliances`,
    overrideActive: "Override active",
    allAuto: "Everything back to Automatic",
    sim: "SIM", on: "On", off: "Off", unavailable: "Unavailable",
    modes: { auto: "Automatic", on: "On", off: "Off", leave: "Leave alone" },
    types: { switch_load: "Switch", climate_load: "Climate" },
    simulation: "Simulation",
    simulationHelp: "On: decide and explain, but switch nothing. Off: switch for real.",
    addComponent: "Add appliance",
    change: "Change",
    noComponents: "No appliances yet. Add one, for example a boiler on a smart plug.",
    notConfigured: "HomeSaldo is not set up yet.",
    sources: "Energy sources", solarSensors: "Solar power sensors", gridSensor: "Grid power sensor",
    importPositive: "Import from the grid is positive", yes: "yes", no: "no",
    controlSignals: { solar_power: "Solar power (with a home battery)", grid_export: "Grid export (without a home battery)" },
    changeSources: "Change energy sources",
    logEmpty: "Nothing switched yet, real or simulated.",
    warmup: "Just started: watching for two minutes.",
    rules: {
      switch_load: (c, i) =>
        `Between ${c.start} and ${c.end}, ${c.name} turns on when the control signal is above ${i("on_above")} kW. ` +
        `When it stays below ${i("off_below")} kW for ${i("off_delay")} minutes, it turns off again.`,
      climate_load: (c, i) =>
        `Between ${c.start} and ${c.end}, when the control signal is above ${i("on_above")} kW` +
        (c.outside ? ` and it is ${c.heat ? "colder" : "warmer"} than ${i("outside_limit")} °C outside` : "") +
        `, the units ${c.heat ? "heat" : "cool"} at ${i("setpoint")} °C. ` +
        `When it stays below ${i("off_below")} kW for ${i("off_delay")} minutes, they go back to how they were.`,
    },
  },
  nl: {
    tabs: { dashboard: "Dashboard", components: "Verbruikers", settings: "Instellingen", logbook: "Logboek" },
    solar: "Zon", grid: "Net", signal: "Stuursignaal",
    importing: "afnemen", exporting: "terugleveren", balanced: "geen afname of teruglevering",
    simulationCount: (n, m) => `Simulatie: ${n} van ${m} verbruikers`,
    overrideActive: "Override actief",
    allAuto: "Alles terug naar Automatisch",
    sim: "SIM", on: "Aan", off: "Uit", unavailable: "Niet bereikbaar",
    modes: { auto: "Automatisch", on: "Aan", off: "Uit", leave: "Met rust laten" },
    types: { switch_load: "Schakelaar", climate_load: "Klimaat" },
    simulation: "Simulatie",
    simulationHelp: "Aan: beslissen en uitleggen, maar niets schakelen. Uit: echt schakelen.",
    addComponent: "Verbruiker toevoegen",
    change: "Wijzigen",
    noComponents: "Nog geen verbruikers. Voeg er een toe, bijvoorbeeld een boiler op een slimme stekker.",
    notConfigured: "HomeSaldo is nog niet ingesteld.",
    sources: "Energiebronnen", solarSensors: "Sensoren zonnevermogen", gridSensor: "Sensor netvermogen",
    importPositive: "Afnemen van het net is positief", yes: "ja", no: "nee",
    controlSignals: { solar_power: "Zonvermogen (met thuisbatterij)", grid_export: "Teruglevering (zonder thuisbatterij)" },
    changeSources: "Energiebronnen wijzigen",
    logEmpty: "Er is nog niets geschakeld, echt of gesimuleerd.",
    warmup: "Net opgestart: eerst twee minuten kijken.",
    rules: {
      switch_load: (c, i) =>
        `Tussen ${c.start} en ${c.end} gaat ${c.name} aan als het stuursignaal boven ${i("on_above")} kW komt. ` +
        `Ligt het ${i("off_delay")} minuten onder ${i("off_below")} kW, dan gaat hij weer uit.`,
      climate_load: (c, i) =>
        `Tussen ${c.start} en ${c.end}: komt het stuursignaal boven ${i("on_above")} kW` +
        (c.outside ? ` en is het buiten ${c.heat ? "kouder" : "warmer"} dan ${i("outside_limit")} °C` : "") +
        `, dan ${c.heat ? "verwarmen" : "koelen"} de units op ${i("setpoint")} °C. ` +
        `Ligt het ${i("off_delay")} minuten onder ${i("off_below")} kW, dan gaan ze terug naar hoe ze stonden.`,
    },
  },
};

const MODE_ICONS = {
  auto: "mdi:alpha-a-circle-outline",
  on: "mdi:power",
  off: "mdi:power-off",
  leave: "mdi:pause-circle-outline",
};

const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

class HomeSaldoPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "dashboard";
    this._data = null;
    this._error = null;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._load();
      this._startPolling();
    }
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) menu.hass = hass;
  }

  set narrow(narrow) {
    this._narrow = narrow;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) menu.narrow = narrow;
  }

  connectedCallback() {
    if (this._hass) this._startPolling();
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = null;
  }

  get _t() {
    const lang = (this._hass?.language || "en").toLowerCase();
    return lang.startsWith("nl") ? TEXTS.nl : TEXTS.en;
  }

  _startPolling() {
    if (this._timer) return;
    this._timer = setInterval(() => this._load(), 5000);
  }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "homesaldo/state" });
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    // Do not redraw while someone is typing a number.
    const active = this.shadowRoot.activeElement;
    if (active && active.tagName === "INPUT") return;
    this._render();
  }

  _fmt(value, digits = 1) {
    if (value === null || value === undefined) return "–";
    const text = Number(value).toFixed(digits);
    return this._t === TEXTS.nl ? text.replace(".", ",") : text;
  }

  _navigate(path) {
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }

  async _call(domain, service, data) {
    await this._hass.callService(domain, service, data);
    setTimeout(() => this._load(), 400);
  }

  _render() {
    const t = this._t;
    const tabs = Object.entries(t.tabs)
      .map(([key, label]) => `<button class="tab ${this._tab === key ? "active" : ""}" data-tab="${key}">${label}</button>`)
      .join("");
    let body = "";
    if (this._error) body = `<div class="card error">${esc(this._error)}</div>`;
    else if (!this._data) body = `<div class="card">…</div>`;
    else if (!this._data.configured) body = `<div class="card">${t.notConfigured}</div>`;
    else body = this[`_render_${this._tab}`]();

    this.shadowRoot.innerHTML = `
      <style>${STYLE}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title">HomeSaldo</div>
      </div>
      <div class="tabs">${tabs}</div>
      <div class="content">${body}</div>`;

    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    this._bind();
  }

  _bind() {
    const root = this.shadowRoot;
    root.querySelectorAll("[data-tab]").forEach((el) =>
      el.addEventListener("click", () => {
        this._tab = el.dataset.tab;
        this._render();
      })
    );
    root.querySelectorAll("[data-mode]").forEach((el) =>
      el.addEventListener("click", () =>
        this._call("select", "select_option", { entity_id: el.dataset.entity, option: el.dataset.mode })
      )
    );
    root.querySelectorAll("[data-sim]").forEach((el) =>
      el.addEventListener("click", () =>
        this._call("switch", el.dataset.sim === "on" ? "turn_off" : "turn_on", { entity_id: el.dataset.entity })
      )
    );
    root.querySelectorAll("input[data-rule]").forEach((el) =>
      el.addEventListener("change", () => {
        const value = parseFloat(String(el.value).replace(",", "."));
        if (!Number.isNaN(value)) this._call("number", "set_value", { entity_id: el.dataset.entity, value });
      })
    );
    root.querySelectorAll("[data-all-auto]").forEach((el) =>
      el.addEventListener("click", () => {
        for (const c of this._data.components) {
          if (c.mode !== "auto" && c.entities.mode) {
            this._call("select", "select_option", { entity_id: c.entities.mode, option: "auto" });
          }
        }
      })
    );
    root.querySelectorAll("[data-nav]").forEach((el) => el.addEventListener("click", () => this._navigate(el.dataset.nav)));
  }

  _modeRow(c) {
    const t = this._t;
    return `<div class="modes">${c.modes
      .map((mode) => {
        const active = c.mode === mode;
        const cls = active ? (mode === "auto" ? "mode active" : "mode active manual") : "mode";
        return `<button class="${cls}" title="${esc(t.modes[mode] || mode)}" data-mode="${mode}" data-entity="${esc(c.entities.mode)}">
          <ha-icon icon="${MODE_ICONS[mode] || "mdi:circle-outline"}"></ha-icon><span>${esc(t.modes[mode] || mode)}</span></button>`;
      })
      .join("")}</div>`;
  }

  _render_dashboard() {
    const t = this._t;
    const hub = this._data.hub;
    const comps = this._data.components;
    const grid = hub.grid_kw;
    let gridText = t.balanced;
    if (grid !== null && grid > 0.03) gridText = `${this._fmt(grid)} kW ${t.importing}`;
    else if (grid !== null && grid < -0.03) gridText = `${this._fmt(-grid)} kW ${t.exporting}`;
    const simCount = comps.filter((c) => c.simulation).length;
    const manual = comps.filter((c) => c.mode !== "auto");

    const tiles = `
      <div class="tiles">
        <div class="tile sun"><div class="label">${t.solar}</div><div class="value">${this._fmt(hub.solar_kw)} kW</div></div>
        <div class="tile grid"><div class="label">${t.grid}</div><div class="value small">${gridText}</div></div>
        <div class="tile"><div class="label">${t.signal}</div><div class="value">${this._fmt(hub.signal_kw)} kW</div></div>
      </div>`;

    const status = `
      <div class="statusline">
        <span class="chip sim">${t.simulationCount(simCount, comps.length)}</span>
        ${manual.length ? `<span class="chip manual">${t.overrideActive}: ${manual.map((c) => `${esc(c.name)} ${esc(t.modes[c.mode] || c.mode)}`).join(", ")}</span>
          <button class="link" data-all-auto>${t.allAuto}</button>` : ""}
      </div>`;

    const cards = comps.length
      ? comps
          .map((c) => {
            const state = c.on === null ? t.unavailable : c.on ? t.on : t.off;
            return `<div class="card comp ${c.simulation ? "simulated" : ""} ${c.mode !== "auto" ? "override" : ""}">
              <div class="comp-head"><span class="name">${esc(c.name)}</span>
                <span class="type">${esc(t.types[c.type] || c.type)}</span>
                ${c.simulation ? `<span class="badge">${t.sim}</span>` : ""}</div>
              <div class="state ${c.on ? "on" : ""}">${state}</div>
              <div class="reason">${esc(c.reason || (hub.warming_up ? t.warmup : ""))}</div>
              ${this._modeRow(c)}
            </div>`;
          })
          .join("")
      : `<div class="card">${t.noComponents}</div>`;

    return `${tiles}${status}<div class="cards">${cards}</div>`;
  }

  _render_components() {
    const t = this._t;
    const integrationPage = "/config/integrations/integration/homesaldo";
    const cards = this._data.components
      .map((c) => {
        const input = (key) =>
          `<input data-rule="${key}" data-entity="${esc(c.entities.rules[key])}" value="${this._fmt(c.rules[key], key === "off_delay" ? 0 : 1)}" inputmode="decimal">`;
        const ctx = {
          name: esc(c.name),
          start: esc((c.config.window_start || "08:00").slice(0, 5)),
          end: esc((c.config.window_end || "20:00").slice(0, 5)),
          outside: !!c.config.outside_sensor,
          heat: c.config.hvac_mode === "heat",
        };
        const sentence = (t.rules[c.type] || t.rules.switch_load)(ctx, input);
        return `<div class="card comp">
          <div class="comp-head"><span class="name">${esc(c.name)}</span><span class="type">${esc(t.types[c.type] || c.type)}</span></div>
          <p class="sentence">${sentence}</p>
          <div class="row">
            <button class="toggle ${c.simulation ? "on" : ""}" data-sim="${c.simulation ? "on" : "off"}" data-entity="${esc(c.entities.simulation)}">
              <span class="knob"></span>${t.simulation}</button>
            <span class="help">${t.simulationHelp}</span>
          </div>
          ${this._modeRow(c)}
          <div class="targets">${c.config.targets.filter(Boolean).map((e) => `<code>${esc(e)}</code>`).join(" ")}</div>
        </div>`;
      })
      .join("");
    return `<div class="actions"><button class="primary" data-nav="${integrationPage}">${t.addComponent}</button>
      <button class="link" data-nav="${integrationPage}">${t.change}</button></div>
      ${cards || `<div class="card">${t.noComponents}</div>`}`;
  }

  _render_settings() {
    const t = this._t;
    const s = this._data.sources;
    return `<div class="card">
      <h3>${t.sources}</h3>
      <dl>
        <dt>${t.solarSensors}</dt><dd>${s.solar.map((e) => `<code>${esc(e)}</code>`).join(" ")}</dd>
        <dt>${t.gridSensor}</dt><dd><code>${esc(s.grid)}</code></dd>
        <dt>${t.importPositive}</dt><dd>${s.import_positive ? t.yes : t.no}</dd>
        <dt>${t.signal}</dt><dd>${esc(t.controlSignals[s.control_signal] || s.control_signal)}</dd>
      </dl>
      <button class="primary" data-nav="/config/integrations/integration/homesaldo">${t.changeSources}</button>
    </div>`;
  }

  _render_logbook() {
    const t = this._t;
    const rows = [];
    for (const c of this._data.components) for (const h of c.history) rows.push({ ...h, name: c.name });
    rows.sort((a, b) => (a.time < b.time ? 1 : -1));
    if (!rows.length) return `<div class="card">${t.logEmpty}</div>`;
    const lang = this._t === TEXTS.nl ? "nl-NL" : "en-GB";
    return `<div class="card"><table>${rows
      .map((r) => {
        const when = new Date(r.time).toLocaleString(lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
        return `<tr><td class="when">${esc(when)}</td><td><b>${esc(r.name)}</b></td>
          <td>${r.simulated ? `<span class="badge">${t.sim}</span> ` : ""}${esc(r.reason)}</td></tr>`;
      })
      .join("")}</table></div>`;
  }
}

const STYLE = `
  :host { display: block; min-height: 100vh; background: var(--primary-background-color); color: var(--primary-text-color);
    font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); --hs-sun: #f2b134; --hs-grid: #7aa2d6;
    --hs-on: #2bb091; --hs-manual: #a371f7; }
  .toolbar { display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 12px; background: var(--app-header-background-color, var(--primary-color));
    color: var(--app-header-text-color, #fff); }
  .title { font-size: 20px; }
  .tabs { display: flex; gap: 4px; padding: 8px 12px 0; border-bottom: 1px solid var(--divider-color); overflow-x: auto; }
  .tab { background: none; border: none; color: var(--secondary-text-color); padding: 10px 14px; font-size: 15px; cursor: pointer;
    border-bottom: 2px solid transparent; }
  .tab.active { color: var(--primary-color); border-bottom-color: var(--primary-color); }
  .content { padding: 16px; max-width: 1200px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }
  .card { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 16px; }
  .card.error { color: var(--error-color); }
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
  .tile { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 14px; }
  .tile.sun { border-color: var(--hs-sun); }
  .tile.grid { border-color: var(--hs-grid); }
  .label { color: var(--secondary-text-color); font-size: 13px; }
  .value { font-size: 26px; margin-top: 4px; }
  .value.small { font-size: 18px; }
  .tile.sun .value { color: var(--hs-sun); }
  .tile.grid .value { color: var(--hs-grid); }
  .statusline { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .chip { border: 1px dashed var(--secondary-text-color); border-radius: 999px; padding: 4px 12px; font-size: 14px; }
  .chip.manual { border: 1px solid var(--hs-manual); color: var(--hs-manual); }
  .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
  .comp { display: flex; flex-direction: column; gap: 8px; }
  .comp.simulated { border-style: dashed; }
  .comp.override { border-color: var(--hs-manual); border-style: solid; }
  .comp-head { display: flex; align-items: baseline; gap: 8px; }
  .name { font-weight: 600; font-size: 16px; }
  .type { color: var(--secondary-text-color); font-size: 13px; }
  .badge { margin-left: auto; border: 1px dashed var(--secondary-text-color); color: var(--secondary-text-color); border-radius: 6px;
    padding: 0 6px; font-size: 11px; }
  td .badge { margin-left: 0; }
  .state { font-size: 22px; color: var(--secondary-text-color); }
  .state.on { color: var(--hs-on); }
  .reason { color: var(--secondary-text-color); font-size: 14px; min-height: 20px; }
  .modes { display: flex; gap: 6px; flex-wrap: wrap; margin-top: auto; }
  .mode { display: inline-flex; align-items: center; gap: 4px; border: 1px solid var(--divider-color); background: none;
    color: var(--secondary-text-color); border-radius: 999px; padding: 4px 10px 4px 6px; cursor: pointer; font-size: 13px; }
  .mode ha-icon { --mdc-icon-size: 20px; }
  .mode.active { color: var(--primary-text-color); border-color: var(--primary-text-color); }
  .mode.active.manual { color: var(--hs-manual); border-color: var(--hs-manual); }
  .sentence { line-height: 2; margin: 0; }
  .sentence input { width: 4.2em; font-size: 15px; padding: 2px 6px; border-radius: 6px; border: 1px solid var(--divider-color);
    background: var(--primary-background-color); color: var(--primary-text-color); text-align: right; }
  .row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .help { color: var(--secondary-text-color); font-size: 13px; }
  .toggle { display: inline-flex; align-items: center; gap: 8px; border: 1px solid var(--divider-color); background: none;
    color: var(--primary-text-color); border-radius: 999px; padding: 4px 12px 4px 4px; cursor: pointer; }
  .knob { width: 34px; height: 18px; border-radius: 9px; background: var(--divider-color); position: relative; }
  .knob::after { content: ""; position: absolute; top: 2px; left: 2px; width: 14px; height: 14px; border-radius: 50%;
    background: var(--card-background-color); transition: left 0.15s; }
  .toggle.on .knob { background: var(--primary-color); }
  .toggle.on .knob::after { left: 18px; }
  .targets code, dd code { font-size: 12px; }
  .actions { display: flex; gap: 12px; align-items: center; }
  .primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border: none; border-radius: 8px;
    padding: 10px 16px; cursor: pointer; font-size: 14px; }
  .link { background: none; border: none; color: var(--primary-color); cursor: pointer; font-size: 14px; }
  dl { display: grid; grid-template-columns: max-content 1fr; gap: 8px 16px; }
  dt { color: var(--secondary-text-color); }
  dd { margin: 0; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 6px 8px; border-bottom: 1px solid var(--divider-color); vertical-align: top; font-size: 14px; }
  td.when { white-space: nowrap; color: var(--secondary-text-color); }
  @media (max-width: 600px) { .content { padding: 10px; } .value { font-size: 22px; } dl { grid-template-columns: 1fr; } }
`;

customElements.define("homesaldo-panel", HomeSaldoPanel);
