// HomeSaldo sidebar panel: dashboard, appliances, settings and logbook.
// Plain web component without a build step, so anyone can read and change it.

const TEXTS = {
  en: {
    tabs: { dashboard: "Dashboard", appliances: "Appliances", settings: "Settings", logbook: "Logbook" },
    sun: "Sun", grid: "Grid", home: "Meter cupboard", homeSub: "house use", battery: "Battery",
    noBattery: "Not set up", importing: "importing", exporting: "exporting", balanced: "no import or export",
    charging: "charging", discharging: "discharging", idle: "idle",
    house: "House", export: "Export", restOfHouse: "Rest of the house", sunWord: "sun", simWouldRun: "would run",
    flowAria: "Where the power comes from and where it goes",
    powerFixed: (x) => `Not measured: HomeSaldo counts ${x} kW when it runs.`,
    powerLearning: (now) => `Now ${now}. Still learning what it usually uses; that needs some history.`,
    powerProfile: (now, typ, lo, hi, start, share, kwh) =>
      `Now ${now} · usually ${typ} kW` + (lo !== hi ? ` (${lo}–${hi})` : "") + (start ? ` · start-up up to ${start} kW` : "") +
      ` · runs ${share}% of the time, ${kwh} kWh a day`,
    suggest: "Suggest thresholds",
    suggestConfirm: (on, off, base, typ, hi) =>
      `Suggestion: on above ${on} kW, off below ${off} kW.\n\n` +
      (base ? `The house uses ${base} kW at night; ` : "") + `this appliance usually uses ${typ} kW, up to ${hi} kW.\n\nUse these values?`,
    simulationCount: (n, m) => `Simulation: ${n} of ${m} appliances`,
    overrideActive: "Override active", allAuto: "Everything back to Automatic",
    sim: "SIM", on: "On", off: "Off", unavailable: "Unavailable",
    modes: { auto: "Automatic", on: "On", off: "Off", leave: "Leave alone" },
    types: { switch_load: "Switch", climate_load: "Climate" },
    simulation: "Simulation", simulationHelp: "On: decide and explain, but switch nothing. Off: switch for real.",
    add: "Add appliance", edit: "Change", remove: "Remove", save: "Save", cancel: "Cancel",
    confirmRemove: (n) => `Remove ${n}? Its settings are deleted; the device itself is not touched.`,
    saved: "Saved. HomeSaldo reloads in a moment.",
    noAppliances: "No appliances yet. Add one, for example a boiler on a smart plug.",
    notConfigured: "HomeSaldo is not set up yet.", adminOnly: "Only administrators can change this.",
    logEmpty: "Nothing switched yet, real or simulated.", warmup: "Just started: watching for two minutes.",
    f: {
      name: "Name", type: "Type", target_entity: "Device to switch", target_entities: "Air conditioners",
      hvac_mode: "What they do on solar power", cool: "Cool", heat: "Heat", outside_sensor: "Outside temperature sensor (optional)",
      window_start: "Allowed from", window_end: "Allowed until", min_on_minutes: "Minimum on time (min)",
      min_off_minutes: "Minimum off time (min)", nominal_power_kw: "Power when not measured (kW)",
      power_sensors: "Power measured by (optional)", power_sensors_climate: "Power measured by (optional; one sensor per outdoor unit)",
      revert: "Manual mode goes back to Automatic", midnight: "At midnight", never: "Never",
      solar_sensors: "Solar power sensors", grid_sensor: "Grid power sensor (P1)", grid_import_positive: "Import from the grid is positive",
      control_signal: "What the rules look at", solar_power: "Solar power (with a home battery)",
      grid_export: "Export to the grid (without a home battery)", battery_soc_sensor: "Battery charge (%) (optional)",
      battery_power_sensor: "Battery power (optional)", battery_charge_positive: "Charging the battery is positive",
      addEntity: "Add", language: "Language of HomeSaldo's texts", langAuto: "Follow Home Assistant",
    },
    sourcesTitle: "Energy sources",
    above: { solar_power: (x) => `the solar panels deliver more than ${x} kW`, grid_export: (x) => `more than ${x} kW goes to the grid` },
    below: {
      solar_power: (y, z) => `When they deliver less than ${y} kW for ${z} minutes`,
      grid_export: (y, z) => `When less than ${y} kW goes to the grid for ${z} minutes`,
    },
    rules: {
      switch_load: (c, i, s) =>
        `Between ${c.start} and ${c.end}, ${c.name} turns on when ${s.above(i("on_above"))}. ` +
        `${s.below(i("off_below"), i("off_delay"))}, it turns off again.`,
      climate_load: (c, i, s) =>
        `Between ${c.start} and ${c.end}, when ${s.above(i("on_above"))}` +
        (c.outside ? ` and it is ${c.heat ? "colder" : "warmer"} than ${i("outside_limit")} °C outside` : "") +
        `, the units ${c.heat ? "heat" : "cool"} at ${i("setpoint")} °C. ` +
        `${s.below(i("off_below"), i("off_delay"))}, they go back to how they were.`,
    },
  },
  nl: {
    tabs: { dashboard: "Dashboard", appliances: "Verbruikers", settings: "Instellingen", logbook: "Logboek" },
    sun: "Zon", grid: "Net", home: "Meterkast", homeSub: "verbruik huis", battery: "Batterij",
    noBattery: "Niet ingesteld", importing: "afnemen", exporting: "terugleveren", balanced: "geen afname of teruglevering",
    charging: "laadt", discharging: "levert", idle: "staat stil",
    house: "Huis", export: "Teruglevering", restOfHouse: "Rest van het huis", sunWord: "zon", simWouldRun: "zou aan staan",
    flowAria: "Waar de stroom vandaan komt en waar hij heen gaat",
    powerFixed: (x) => `Niet gemeten: HomeSaldo rekent met ${x} kW als hij draait.`,
    powerLearning: (now) => `Nu ${now}. HomeSaldo leert nog wat hij meestal gebruikt; daar is wat history voor nodig.`,
    powerProfile: (now, typ, lo, hi, start, share, kwh) =>
      `Nu ${now} · meestal ${typ} kW` + (lo !== hi ? ` (${lo}–${hi})` : "") + (start ? ` · bij opstarten tot ${start} kW` : "") +
      ` · draait ${share}% van de tijd, ${kwh} kWh per dag`,
    suggest: "Stel drempels voor",
    suggestConfirm: (on, off, base, typ, hi) =>
      `Voorstel: aan vanaf ${on} kW, uit onder ${off} kW.\n\n` +
      (base ? `Het huis gebruikt 's nachts ${base} kW; ` : "") + `dit apparaat meestal ${typ} kW, tot ${hi} kW.\n\nDeze waarden overnemen?`,
    simulationCount: (n, m) => `Simulatie: ${n} van ${m} verbruikers`,
    overrideActive: "Override actief", allAuto: "Alles terug naar Automatisch",
    sim: "SIM", on: "Aan", off: "Uit", unavailable: "Niet bereikbaar",
    modes: { auto: "Automatisch", on: "Aan", off: "Uit", leave: "Met rust laten" },
    types: { switch_load: "Schakelaar", climate_load: "Klimaat" },
    simulation: "Simulatie", simulationHelp: "Aan: beslissen en uitleggen, maar niets schakelen. Uit: echt schakelen.",
    add: "Verbruiker toevoegen", edit: "Wijzigen", remove: "Verwijderen", save: "Opslaan", cancel: "Annuleren",
    confirmRemove: (n) => `${n} verwijderen? De instellingen gaan weg; het apparaat zelf blijft ongemoeid.`,
    saved: "Opgeslagen. HomeSaldo laadt zo opnieuw.",
    noAppliances: "Nog geen verbruikers. Voeg er een toe, bijvoorbeeld een boiler op een slimme stekker.",
    notConfigured: "HomeSaldo is nog niet ingesteld.", adminOnly: "Alleen beheerders kunnen dit wijzigen.",
    logEmpty: "Er is nog niets geschakeld, echt of gesimuleerd.", warmup: "Net opgestart: eerst twee minuten kijken.",
    f: {
      name: "Naam", type: "Soort", target_entity: "Apparaat om te schakelen", target_entities: "Airco's",
      hvac_mode: "Wat ze doen op zon", cool: "Koelen", heat: "Verwarmen", outside_sensor: "Sensor buitentemperatuur (optioneel)",
      window_start: "Toegestaan vanaf", window_end: "Toegestaan tot", min_on_minutes: "Minimale aan-tijd (min)",
      min_off_minutes: "Minimale uit-tijd (min)", nominal_power_kw: "Vermogen als je niet meet (kW)",
      power_sensors: "Vermogen gemeten door (optioneel)", power_sensors_climate: "Vermogen gemeten door (optioneel; één sensor per buitenunit)",
      revert: "Handmatige stand gaat terug naar Automatisch", midnight: "Om 00:00", never: "Nooit",
      solar_sensors: "Sensoren zonnevermogen", grid_sensor: "Sensor netvermogen (P1)", grid_import_positive: "Afnemen van het net is positief",
      control_signal: "Waar de spelregels naar kijken", solar_power: "Zonvermogen (met thuisbatterij)",
      grid_export: "Teruglevering (zonder thuisbatterij)", battery_soc_sensor: "Batterijlading (%) (optioneel)",
      battery_power_sensor: "Batterijvermogen (optioneel)", battery_charge_positive: "Laden van de batterij is positief",
      addEntity: "Toevoegen", language: "Taal van de HomeSaldo-teksten", langAuto: "Volg Home Assistant",
    },
    sourcesTitle: "Energiebronnen",
    above: { solar_power: (x) => `de zonnepanelen meer dan ${x} kW leveren`, grid_export: (x) => `er meer dan ${x} kW naar het net gaat` },
    below: {
      solar_power: (y, z) => `Leveren ze ${z} minuten lang minder dan ${y} kW`,
      grid_export: (y, z) => `Gaat er ${z} minuten lang minder dan ${y} kW naar het net`,
    },
    rules: {
      switch_load: (c, i, s) =>
        `Tussen ${c.start} en ${c.end} gaat ${c.name} aan als ${s.above(i("on_above"))}. ` +
        `${s.below(i("off_below"), i("off_delay"))}, dan gaat hij weer uit.`,
      climate_load: (c, i, s) =>
        `Tussen ${c.start} en ${c.end}: als ${s.above(i("on_above"))}` +
        (c.outside ? ` en het buiten ${c.heat ? "kouder" : "warmer"} is dan ${i("outside_limit")} °C` : "") +
        `, dan ${c.heat ? "verwarmen" : "koelen"} de units op ${i("setpoint")} °C. ` +
        `${s.below(i("off_below"), i("off_delay"))}, dan gaan ze terug naar hoe ze stonden.`,
    },
  },
};

// Icon paths from Material Design Icons (Apache License 2.0), embedded so the diagram needs nothing else.
const FLOW_ICONS = {"sun": "M3.33 16H11V13H4L3.33 16M13 16H20.67L20 13H13V16M21.11 18H13V22H22L21.11 18M2 22H11V18H2.89L2 22M11 8H13V11H11V8M15.76 7.21L17.18 5.79L19.3 7.91L17.89 9.33L15.76 7.21M4.71 7.91L6.83 5.79L8.24 7.21L6.12 9.33L4.71 7.91M3 2H6V4H3V2M18 2H21V4H18V2M12 7C14.76 7 17 4.76 17 2H7C7 4.76 9.24 7 12 7Z", "grid": "M8.28,5.45L6.5,4.55L7.76,2H16.23L17.5,4.55L15.72,5.44L15,4H9L8.28,5.45M18.62,8H14.09L13.3,5H10.7L9.91,8H5.38L4.1,10.55L5.89,11.44L6.62,10H17.38L18.1,11.45L19.89,10.56L18.62,8M17.77,22H15.7L15.46,21.1L12,15.9L8.53,21.1L8.3,22H6.23L9.12,11H11.19L10.83,12.35L12,14.1L13.16,12.35L12.81,11H14.88L17.77,22M11.4,15L10.5,13.65L9.32,18.13L11.4,15M14.68,18.12L13.5,13.64L12.6,15L14.68,18.12Z", "home": "M5 20V12H2L12 3L22 12H19V20H5M12 5.69L7 10.19V18H17V10.19L12 5.69M11.5 18V14H9L12.5 7V11H15L11.5 18Z", "battery": "M16 20H8V6H16M16.67 4H15V2H9V4H7.33C6.6 4 6 4.6 6 5.33V20.67C6 21.4 6.6 22 7.33 22H16.67C17.41 22 18 21.41 18 20.67V5.33C18 4.6 17.4 4 16.67 4M15 16H9V19H15V16M15 7H9V10H15V7M15 11.5H9V14.5H15V11.5Z", "switch_load": "M7.5,10.5A1.5,1.5 0 0,1 9,12A1.5,1.5 0 0,1 7.5,13.5C6.66,13.5 6,12.83 6,12A1.5,1.5 0 0,1 7.5,10.5M16.5,10.5A1.5,1.5 0 0,1 18,12A1.5,1.5 0 0,1 16.5,13.5A1.5,1.5 0 0,1 15,12A1.5,1.5 0 0,1 16.5,10.5M4.22,2H19.78C21,2 22,3 22,4.22V19.78A2.22,2.22 0 0,1 19.78,22H4.22C3,22 2,21 2,19.78V4.22A2.22,2.22 0 0,1 4.22,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "climate_load": "M6.59,0.66C8.93,-1.15 11.47,1.06 12.04,4.5C12.47,4.5 12.89,4.62 13.27,4.84C13.79,4.24 14.25,3.42 14.07,2.5C13.65,0.35 16.06,-1.39 18.35,1.58C20.16,3.92 17.95,6.46 14.5,7.03C14.5,7.46 14.39,7.89 14.16,8.27C14.76,8.78 15.58,9.24 16.5,9.06C18.63,8.64 20.38,11.04 17.41,13.34C15.07,15.15 12.53,12.94 11.96,9.5C11.53,9.5 11.11,9.37 10.74,9.15C10.22,9.75 9.75,10.58 9.93,11.5C10.35,13.64 7.94,15.39 5.65,12.42C3.83,10.07 6.05,7.53 9.5,6.97C9.5,6.54 9.63,6.12 9.85,5.74C9.25,5.23 8.43,4.76 7.5,4.94C5.37,5.36 3.62,2.96 6.59,0.66M5,16H7A2,2 0 0,1 9,18V24H7V22H5V24H3V18A2,2 0 0,1 5,16M5,18V20H7V18H5M12.93,16H15L12.07,24H10L12.93,16M18,16H21V18H18V22H21V24H18A2,2 0 0,1 16,22V18A2,2 0 0,1 18,16Z", "ev_load": "M18.92 2C18.72 1.42 18.16 1 17.5 1H6.5C5.84 1 5.29 1.42 5.08 2L3 8V16C3 16.55 3.45 17 4 17H5C5.55 17 6 16.55 6 16V15H18V16C18 16.55 18.45 17 19 17H20C20.55 17 21 16.55 21 16V8L18.92 2M6.5 12C5.67 12 5 11.33 5 10.5S5.67 9 6.5 9 8 9.67 8 10.5 7.33 12 6.5 12M17.5 12C16.67 12 16 11.33 16 10.5S16.67 9 17.5 9 19 9.67 19 10.5 18.33 12 17.5 12M5 7L6.5 2.5H17.5L19 7H5M7 20H11V18L17 21H13V23L7 20Z", "boiler": "M8 2C6.89 2 6 2.89 6 4V16C6 17.11 6.89 18 8 18H9V20H6V22H9C10.11 22 11 21.11 11 20V18H13V20C13 21.11 13.89 22 15 22H18V20H15V18H16C17.11 18 18 17.11 18 16V4C18 2.89 17.11 2 16 2H8M12 4.97A2 2 0 0 1 14 6.97A2 2 0 0 1 12 8.97A2 2 0 0 1 10 6.97A2 2 0 0 1 12 4.97M10 14.5H14V16H10V14.5Z"};

const COLORS = { sun: "#f2b134", grid: "#7aa2d6", battery: "#2bb091", on: "#2bb091", manual: "#a371f7" };

const MODE_ICONS = { auto: "mdi:alpha-a-circle-outline", on: "mdi:power", off: "mdi:power-off", leave: "mdi:pause-circle-outline" };

const APPLIANCE_DEFAULTS = {
  window_start: "08:00:00", window_end: "20:00:00", min_on_minutes: 5, min_off_minutes: 5,
  nominal_power_kw: 0.4, revert: "midnight", hvac_mode: "cool", power_sensors: [],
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
    this._form = null;
    this._notice = null;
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
    if (!this._resize && window.ResizeObserver) {
      // The flow diagram is drawn at the real width, so text stays readable on a phone.
      this._resize = new ResizeObserver(() => {
        const width = this.clientWidth;
        if (Math.abs(width - (this._width || 0)) < 40) return;
        this._width = width;
        const active = this.shadowRoot.activeElement;
        if (this._data && !this._form && !(active && ["INPUT", "SELECT"].includes(active.tagName))) this._render();
      });
      this._resize.observe(this);
    }
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = null;
    this._resize?.disconnect();
    this._resize = null;
  }

  get _t() {
    // HomeSaldo's own language setting wins; otherwise follow Home Assistant.
    const lang = this._data?.hub?.lang || this._hass?.language || "en";
    return lang.toLowerCase().startsWith("nl") ? TEXTS.nl : TEXTS.en;
  }

  get _isAdmin() {
    return !!this._hass?.user?.is_admin;
  }

  _startPolling() {
    if (!this._timer) this._timer = setInterval(() => this._load(), 5000);
  }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "homesaldo/state" });
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    // Leave the page alone while someone is typing or filling in a form.
    const active = this.shadowRoot.activeElement;
    if (this._form || (active && ["INPUT", "SELECT"].includes(active.tagName))) return;
    this._render();
  }

  _fmt(value, digits = 1) {
    if (value === null || value === undefined) return "–";
    const text = Number(value).toFixed(digits);
    return this._t === TEXTS.nl ? text.replace(".", ",") : text;
  }

  async _call(domain, service, data) {
    await this._hass.callService(domain, service, data);
    setTimeout(() => this._load(), 400);
  }

  async _ws(message) {
    try {
      await this._hass.callWS(message);
      this._form = null;
      this._notice = this._t.saved;
      this._render();
      setTimeout(() => {
        this._notice = null;
        this._load();
      }, 2500);
    } catch (err) {
      this._notice = `⚠ ${err?.message || err}`;
      this._render();
    }
  }

  // ---------- rendering ----------

  _render() {
    const t = this._t;
    const tabs = Object.entries(t.tabs)
      .map(([key, label]) => `<button class="tab ${this._tab === key ? "active" : ""}" data-tab="${key}">${label}</button>`)
      .join("");
    let body;
    if (this._error) body = `<div class="card error">${esc(this._error)}</div>`;
    else if (!this._data) body = `<div class="card">…</div>`;
    else if (!this._data.configured) body = `<div class="card">${t.notConfigured}</div>`;
    else body = this[`_render_${this._tab}`]();
    const notice = this._notice ? `<div class="notice">${esc(this._notice)}</div>` : "";

    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <div class="toolbar"><ha-menu-button></ha-menu-button><div class="title">HomeSaldo</div></div>
      <div class="tabs">${tabs}</div>
      <div class="content">${notice}${body}</div>`;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    this._bind();
  }

  _signalTexts() {
    const t = this._t;
    const signal = this._data.hub.control_signal === "grid_export" ? "grid_export" : "solar_power";
    return { above: t.above[signal], below: t.below[signal] };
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

  _applianceCard(c) {
    const t = this._t;
    const hub = this._data.hub;
    const state = c.on === null ? t.unavailable : c.on ? t.on : t.off;
    return `<div class="card comp ${c.simulation ? "simulated" : ""} ${c.mode !== "auto" ? "override" : ""}" data-card="${esc(c.id)}">
      <div class="comp-head"><span class="name">${esc(c.name)}</span><span class="type">${esc(t.types[c.type] || c.type)}</span>
        ${c.simulation ? `<span class="badge">${t.sim}</span>` : ""}</div>
      <div class="state ${c.on ? "on" : ""}">${state}</div>
      <div class="reason">${esc(c.reason || (hub.warming_up ? t.warmup : ""))}</div>
      ${this._modeRow(c)}
    </div>`;
  }

  _render_dashboard() {
    const t = this._t;
    const hub = this._data.hub;
    const comps = this._data.components;
    const simCount = comps.filter((c) => c.simulation).length;
    const manual = comps.filter((c) => c.mode !== "auto");

    const flow = `<div class="sankey">${this._sankey(hub, comps)}</div>`;

    const status = `<div class="statusline">
      <span class="chip sim">${t.simulationCount(simCount, comps.length)}</span>
      ${manual.length ? `<span class="chip manual">${t.overrideActive}: ${manual.map((c) => `${esc(c.name)} ${esc(t.modes[c.mode] || c.mode)}`).join(", ")}</span>
        <button class="link" data-all-auto>${t.allAuto}</button>` : ""}</div>`;

    const cards = comps.length ? comps.map((c) => this._applianceCard(c)).join("") : `<div class="card">${t.noAppliances}</div>`;
    return `${flow}${status}<div class="cards">${cards}</div>`;
  }

  // Where the power comes from (left), the house (middle) and where it goes (right).
  // Band width is kW. The house mixes its sources, so each appliance band shows
  // how much of it comes from the sun, the battery and the grid.
  _sankey(hub, comps) {
    const t = this._t;
    const now = performance.now() / 1000;
    const W = Math.round(Math.max(340, Math.min(1100, (this.clientWidth || 900) - 32)));
    const narrow = W < 600;
    const nodeW = 10;
    const x0 = 0;
    const x2 = W - (narrow ? 122 : 200) - nodeW;
    const x1 = Math.round((x0 + x2) / 2);
    const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : 0);
    const EPS = 0.01;

    const S = Math.max(0, num(hub.solar_kw));
    const G = num(hub.grid_kw);
    const B = hub.has_battery ? num(hub.battery_kw) : 0;
    const gi = Math.max(0, G), ge = Math.max(0, -G), bc = Math.max(0, B), bd = Math.max(0, -B);
    // House use follows from the same three numbers, so everything adds up.
    const known = hub.solar_kw !== null && hub.solar_kw !== undefined || hub.grid_kw !== null && hub.grid_kw !== undefined;
    const H = Math.max(0, known ? S + G - B : num(hub.house_kw));
    // The sun feeds the house first, then the battery, then the grid.
    const sH = Math.min(S, H);
    const sB = Math.min(S - sH, bc);
    const sG = Math.max(0, S - sH - sB);
    const bH = Math.min(bd, Math.max(0, H - sH));
    const bG = Math.max(0, bd - bH);
    const gH = Math.max(0, H - sH - bH);
    const gB = Math.max(0, bc - sB);
    const mix = H > 0 ? [[COLORS.sun, sH / H], [COLORS.battery, bH / H], [COLORS.grid, gH / H]] : [];
    const sunShare = H > 0 ? sH / H : 0;

    let used = comps.map((c) => Math.max(0, num(c.power_kw)));
    const usedSum = used.reduce((a, v) => a + v, 0);
    if (usedSum > H && usedSum > 0) used = used.map((v) => (v * H) / usedSum);
    const restH = Math.max(0, H - used.reduce((a, v) => a + v, 0));

    const soc = hub.battery_soc;
    const battLabel = soc !== null && soc !== undefined ? `${t.battery} ${this._fmt(soc, 0)}%` : t.battery;
    const kw = (v) => `${this._fmt(v)} kW`;
    const nodes = [];
    nodes.push({ id: "sun", col: 0, value: S, color: COLORS.sun, icon: "sun", label: t.sun, sub: kw(S) });
    if (hub.has_battery && bd > EPS)
      nodes.push({ id: "bout", col: 0, value: bd, color: COLORS.battery, icon: "battery", label: battLabel, sub: `${t.discharging} ${kw(bd)}` });
    const gridIdle = gi <= EPS && ge <= EPS;
    if (gi > EPS || gridIdle)
      nodes.push({ id: "gin", col: 0, value: gi, color: COLORS.grid, icon: "grid", label: t.grid, sub: gridIdle ? t.balanced : `${t.importing} ${kw(gi)}` });
    nodes.push({ id: "house", col: 1, value: H, color: "var(--primary-text-color)", icon: "home", label: t.house, sub: kw(H) });
    if (hub.has_battery && (bc > EPS || bd <= EPS))
      nodes.push({ id: "bin", col: 1, value: bc, color: COLORS.battery, icon: "battery", label: battLabel, sub: bc > EPS ? `${t.charging} ${kw(bc)}` : t.idle });
    if (sG + bG > EPS) nodes.push({ id: "gout", col: 1, value: sG + bG, color: COLORS.grid, icon: "grid", label: t.export, sub: kw(sG + bG) });
    comps.forEach((c, i) => {
      const value = used[i];
      const color = c.mode !== "auto" ? COLORS.manual : value > EPS || c.on ? COLORS.on : "var(--secondary-text-color)";
      const sub = value > EPS
        ? `${kw(value)} · ${this._fmt(sunShare * 100, 0)}% ${t.sunWord}`
        : c.on && c.simulation ? t.simWouldRun : c.on ? t.on : t.off;
      nodes.push({ id: `c${i}`, col: 2, value, color, icon: c.type, label: c.name, sub, jump: c.id, sim: c.simulation });
    });
    nodes.push({ id: "rest", col: 2, value: restH, color: "var(--secondary-text-color)", icon: null, label: t.restOfHouse, sub: kw(restH) });

    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    const links = [];
    const link = (from, to, value, color) => {
      if (value > 0.005 && byId[from] && byId[to]) links.push({ from, to, value, color });
    };
    link("sun", "house", sH, COLORS.sun);
    link("sun", "bin", sB, COLORS.sun);
    link("sun", "gout", sG, COLORS.sun);
    link("bout", "house", bH, COLORS.battery);
    link("bout", "gout", bG, COLORS.battery);
    link("gin", "house", gH, COLORS.grid);
    link("gin", "bin", gB, COLORS.grid);
    comps.forEach((_, i) => link("house", `c${i}`, used[i], null));
    link("house", "rest", restH, null);

    // Layout: every node gets at least room for its two label lines.
    const total = Math.max(S + bd + gi, H + bc + ge, 1.5);
    const k = (narrow ? 190 : 250) / total;
    const minSlot = 36, gap = 10, top = 10;
    const cols = [0, 1, 2].map((col) => nodes.filter((n) => n.col === col));
    const colHeight = (list) => list.reduce((a, n) => a + Math.max(n.value * k, minSlot), 0) + gap * Math.max(0, list.length - 1);
    const maxH = Math.max(...cols.map(colHeight));
    const xs = [x0, x1, x2];
    cols.forEach((list, col) => {
      let y = top + (maxH - colHeight(list)) / 2;
      for (const n of list) {
        const slot = Math.max(n.value * k, minSlot);
        n.h = Math.max(n.value * k, 2);
        n.x = xs[col];
        n.y = y + (slot - n.h) / 2;
        n.cy = y + slot / 2;
        n.out = n.y;
        n.in = n.y;
        y += slot + gap;
      }
    });

    const f = (v) => v.toFixed(1);
    // Each band fades from its source colour, which gives the diagram depth.
    const grads = new Map();
    const fill = (color) => {
      if (!grads.has(color)) grads.set(color, `hsg${grads.size}`);
      return `url(#${grads.get(color)})`;
    };
    let bands = "";
    let flows = "";
    for (const l of links) {
      const a = byId[l.from];
      const b = byId[l.to];
      const th = l.value * k;
      const sx = a.x + nodeW, tx = b.x, mx = (sx + tx) / 2;
      const sy = a.out, ty = b.in;
      a.out += th;
      b.in += th;
      const parts = l.color ? [[l.color, 1]] : mix.filter(([, share]) => share > 0.001);
      let ya = sy, yb = ty;
      for (const [color, share] of parts) {
        const h = th * share;
        if (h >= 0.3) {
          bands += `<path class="band" style="fill:${fill(color)}" d="M${f(sx)},${f(ya)} C${f(mx)},${f(ya)} ${f(mx)},${f(yb)} ${f(tx)},${f(yb)} L${f(tx)},${f(yb + h)} C${f(mx)},${f(yb + h)} ${f(mx)},${f(ya + h)} ${f(sx)},${f(ya + h)} Z"/>`;
        }
        ya += h;
        yb += h;
      }
      if (th >= 1.2) {
        const dot = l.color || [...parts].sort((p, q) => q[1] - p[1])[0]?.[0] || COLORS.grid;
        const dur = Math.min(4, Math.max(0.7, 2.2 / (l.value + 0.25)));
        const width = Math.min(4.5, Math.max(1.8, th * 0.25));
        const y1 = sy + th / 2, y2 = ty + th / 2;
        flows += `<path class="flow" d="M${f(sx)},${f(y1)} C${f(mx)},${f(y1)} ${f(mx)},${f(y2)} ${f(tx)},${f(y2)}"
          style="stroke:${dot};stroke-width:${f(width)}px;animation-duration:${dur.toFixed(2)}s;animation-delay:${(-(now % dur)).toFixed(2)}s"/>`;
      }
    }

    let labels = "";
    for (const n of nodes) {
      const lx = n.x + nodeW + 6;
      const icon = n.icon && FLOW_ICONS[n.icon]
        ? `<path d="${FLOW_ICONS[n.icon]}" transform="translate(${f(lx)},${f(n.cy - 16)}) scale(0.6)" style="fill:${n.color}"/>` : "";
      const name = n.label.length > 24 ? `${n.label.slice(0, 23)}…` : n.label;
      const attrs = n.jump ? ` class="node app" data-jump="${esc(n.jump)}"` : ` class="node"`;
      labels += `<g${attrs}><rect x="${n.x}" y="${f(n.y)}" width="${nodeW}" height="${f(n.h)}" rx="3" class="${n.sim ? "sim" : ""}" style="fill:${n.color}"/>
        ${icon}<text class="nl" x="${f(lx + (icon ? 18 : 0))}" y="${f(n.cy - 3)}">${esc(name)}${n.sim ? ` <tspan class="simtag">${t.sim}</tspan>` : ""}</text>
        <text class="nv" x="${f(lx)}" y="${f(n.cy + 12)}">${esc(n.sub)}</text></g>`;
    }
    const defs = [...grads]
      .map(([color, id]) => `<linearGradient id="${id}" x1="0" x2="1" y1="0" y2="0">
        <stop offset="0" style="stop-color:${color};stop-opacity:0.62"/><stop offset="1" style="stop-color:${color};stop-opacity:0.3"/></linearGradient>`)
      .join("");
    const height = Math.ceil(maxH + top * 2);
    return `<svg viewBox="0 0 ${W} ${height}" role="img" aria-label="${esc(t.flowAria)}"><defs>${defs}</defs>${bands}${flows}${labels}</svg>`;
  }

  _render_appliances() {
    const t = this._t;
    if (this._form?.kind === "appliance") return this._applianceForm();
    const signal = this._signalTexts();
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
        const sentence = (t.rules[c.type] || t.rules.switch_load)(ctx, input, signal);
        const manage = this._isAdmin
          ? `<div class="manage"><button class="link" data-edit="${esc(c.id)}">${t.edit}</button>
             <button class="link danger" data-remove="${esc(c.id)}">${t.remove}</button></div>`
          : "";
        return `<div class="card comp">
          <div class="comp-head"><span class="name">${esc(c.name)}</span><span class="type">${esc(t.types[c.type] || c.type)}</span>${manage}</div>
          <p class="sentence">${sentence}</p>
          <div class="power">${esc(this._powerLine(c))}
            ${c.suggestion && c.entities.rules.on_above ? `<button class="link" data-suggest="${esc(c.id)}">${t.suggest}</button>` : ""}</div>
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
    const add = this._isAdmin ? `<div class="actions"><button class="primary" data-add>${t.add}</button></div>` : "";
    return `${add}${cards || `<div class="card">${t.noAppliances}</div>`}`;
  }

  _powerLine(c) {
    const t = this._t;
    const p = c.profile;
    if (!c.power_measured) return t.powerFixed(this._fmt(c.data.nominal_power_kw ?? 0.4));
    const now = c.power_kw === null || c.power_kw === undefined ? "–" : `${this._fmt(c.power_kw)} kW`;
    if (!p) return t.powerLearning(now);
    return t.powerProfile(now, this._fmt(p.typical_kw), this._fmt(p.low_kw), this._fmt(p.high_kw),
      p.start_kw && p.start_kw > p.high_kw + 0.1 ? this._fmt(p.start_kw) : null, this._fmt(p.on_share * 100, 0), this._fmt(p.kwh_per_day));
  }

  _render_settings() {
    if (this._form?.kind !== "sources") {
      const s = this._data.sources;
      this._sourcesDraft = {
        solar_sensors: [...s.solar], grid_sensor: s.grid, grid_import_positive: s.import_positive,
        control_signal: s.control_signal || "solar_power", battery_soc_sensor: s.battery_soc || "",
        battery_power_sensor: s.battery_power || "", battery_charge_positive: s.battery_charge_positive,
        language: s.language || "auto",
      };
      return this._sourcesForm(this._sourcesDraft);
    }
    return this._sourcesForm(this._form.data);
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

  // ---------- forms ----------

  _entities(filter) {
    return Object.keys(this._hass.states)
      .filter((id) => filter(id, this._hass.states[id]))
      .sort()
      .map((id) => `<option value="${esc(id)}">${esc(this._hass.states[id].attributes.friendly_name || "")}</option>`)
      .join("");
  }

  _entityField(field, label, value, filter, multiple) {
    const list = `dl-${field}`;
    const datalist = `<datalist id="${list}">${this._entities(filter)}</datalist>`;
    if (!multiple) {
      return `<label class="field"><span>${label}</span>
        <input list="${list}" data-field="${field}" value="${esc(value || "")}" placeholder="…">${datalist}</label>`;
    }
    const chips = (value || [])
      .map((v, i) => `<span class="chip-e"><code>${esc(v)}</code><button class="x" data-chip-remove="${field}" data-index="${i}">×</button></span>`)
      .join("");
    return `<div class="field"><span>${label}</span><div class="chips">${chips}</div>
      <div class="addrow"><input list="${list}" data-chip-input="${field}" placeholder="…">${datalist}
      <button class="link" data-chip-add="${field}">${this._t.f.addEntity}</button></div></div>`;
  }

  _textField(field, label, value, type = "text", step) {
    return `<label class="field"><span>${label}</span><input type="${type}" ${step ? `step="${step}"` : ""} data-field="${field}" value="${esc(value ?? "")}"></label>`;
  }

  _selectField(field, label, value, options) {
    return `<label class="field"><span>${label}</span><select data-field="${field}">${options
      .map(([v, l]) => `<option value="${esc(v)}" ${v === value ? "selected" : ""}>${esc(l)}</option>`)
      .join("")}</select></label>`;
  }

  _checkField(field, label, value) {
    return `<label class="check"><input type="checkbox" data-field="${field}" ${value ? "checked" : ""}> ${label}</label>`;
  }

  _applianceForm() {
    const t = this._t;
    const f = t.f;
    const d = this._form.data;
    const temp = (id, s) => id.startsWith("sensor.") && ["°C", "°F"].includes(s.attributes.unit_of_measurement);
    const typeFields =
      d.component_type === "climate_load"
        ? this._entityField("target_entities", f.target_entities, d.target_entities, (id) => id.startsWith("climate."), true) +
          this._selectField("hvac_mode", f.hvac_mode, d.hvac_mode, [["cool", f.cool], ["heat", f.heat]]) +
          this._entityField("outside_sensor", f.outside_sensor, d.outside_sensor, temp, false)
        : this._entityField("target_entity", f.target_entity, d.target_entity,
            (id) => ["switch.", "input_boolean.", "light."].some((p) => id.startsWith(p)), false);
    return `<div class="card form">
      ${this._textField("title", f.name, this._form.title)}
      ${this._form.subentry_id ? "" : this._selectField("component_type", f.type, d.component_type,
        [["switch_load", t.types.switch_load], ["climate_load", t.types.climate_load]])}
      ${typeFields}
      <div class="two">${this._textField("window_start", f.window_start, (d.window_start || "").slice(0, 5), "time")}
        ${this._textField("window_end", f.window_end, (d.window_end || "").slice(0, 5), "time")}</div>
      <div class="two">${this._textField("min_on_minutes", f.min_on_minutes, d.min_on_minutes, "number", "1")}
        ${this._textField("min_off_minutes", f.min_off_minutes, d.min_off_minutes, "number", "1")}</div>
      ${this._entityField("power_sensors", d.component_type === "climate_load" ? f.power_sensors_climate : f.power_sensors, d.power_sensors || [],
        (id, st) => id.startsWith("sensor.") && ["W", "kW"].includes(st.attributes.unit_of_measurement), true)}
      <div class="two">${this._textField("nominal_power_kw", f.nominal_power_kw, d.nominal_power_kw, "number", "0.1")}
        ${this._selectField("revert", f.revert, d.revert, [["midnight", f.midnight], ["never", f.never]])}</div>
      <div class="actions"><button class="primary" data-save-appliance>${t.save}</button><button class="link" data-cancel>${t.cancel}</button></div>
    </div>`;
  }

  _sourcesForm(d) {
    const t = this._t;
    const f = t.f;
    if (!this._isAdmin) return `<div class="card">${t.adminOnly}</div>`;
    const power = (id, s) => id.startsWith("sensor.") && ["W", "kW", "MW"].includes(s.attributes.unit_of_measurement);
    const pct = (id, s) => id.startsWith("sensor.") && s.attributes.unit_of_measurement === "%";
    return `<div class="card form"><h3>${t.sourcesTitle}</h3>
      ${this._entityField("solar_sensors", f.solar_sensors, d.solar_sensors, power, true)}
      ${this._entityField("grid_sensor", f.grid_sensor, d.grid_sensor, power, false)}
      ${this._checkField("grid_import_positive", f.grid_import_positive, d.grid_import_positive)}
      ${this._selectField("control_signal", f.control_signal, d.control_signal, [["solar_power", f.solar_power], ["grid_export", f.grid_export]])}
      ${this._entityField("battery_soc_sensor", f.battery_soc_sensor, d.battery_soc_sensor, pct, false)}
      ${this._entityField("battery_power_sensor", f.battery_power_sensor, d.battery_power_sensor, power, false)}
      ${this._checkField("battery_charge_positive", f.battery_charge_positive, d.battery_charge_positive)}
      ${this._selectField("language", f.language, d.language, [["auto", f.langAuto], ["en", "English"], ["nl", "Nederlands"]])}
      <div class="actions"><button class="primary" data-save-sources>${t.save}</button></div>
    </div>`;
  }

  _formData() {
    // The appliance form edits this._form.data; the settings tab starts editing its draft on the first change.
    if (this._form) return this._form.data;
    this._form = { kind: "sources", data: this._sourcesDraft };
    return this._form.data;
  }

  // ---------- events ----------

  _bind() {
    const root = this.shadowRoot;
    const on = (selector, event, handler) =>
      root.querySelectorAll(selector).forEach((el) => el.addEventListener(event, () => handler(el)));

    on("[data-tab]", "click", (el) => {
      this._tab = el.dataset.tab;
      this._form = null;
      this._render();
    });
    on("[data-mode]", "click", (el) => this._call("select", "select_option", { entity_id: el.dataset.entity, option: el.dataset.mode }));
    on("[data-sim]", "click", (el) =>
      this._call("switch", el.dataset.sim === "on" ? "turn_off" : "turn_on", { entity_id: el.dataset.entity })
    );
    on("input[data-rule]", "change", (el) => {
      const value = parseFloat(String(el.value).replace(",", "."));
      if (!Number.isNaN(value)) this._call("number", "set_value", { entity_id: el.dataset.entity, value });
    });
    on("[data-suggest]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.suggest);
      const sug = c?.suggestion;
      if (!sug) return;
      const typ = c.profile ? c.profile.typical_kw : c.data.nominal_power_kw ?? 0.4;
      const hi = c.profile ? c.profile.high_kw : typ;
      const base = this._data.hub.control_signal === "grid_export" ? null : this._data.hub.base_kw;
      const text = this._t.suggestConfirm(this._fmt(sug.on_above), this._fmt(sug.off_below),
        base === null || base === undefined ? null : this._fmt(base), this._fmt(typ), this._fmt(hi));
      if (!window.confirm(text)) return;
      this._call("number", "set_value", { entity_id: c.entities.rules.on_above, value: sug.on_above });
      this._call("number", "set_value", { entity_id: c.entities.rules.off_below, value: sug.off_below });
    });
    on("[data-jump]", "click", (el) => {
      const card = root.querySelector(`[data-card="${el.dataset.jump}"]`);
      if (card) card.scrollIntoView({ behavior: "smooth", block: "center" });
    });
    on("[data-all-auto]", "click", () => {
      for (const c of this._data.components) {
        if (c.mode !== "auto" && c.entities.mode) this._call("select", "select_option", { entity_id: c.entities.mode, option: "auto" });
      }
    });
    on("[data-add]", "click", () => {
      this._form = { kind: "appliance", title: "", data: { component_type: "switch_load", ...APPLIANCE_DEFAULTS, target_entities: [] } };
      this._render();
    });
    on("[data-edit]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.edit);
      this._form = { kind: "appliance", subentry_id: c.id, title: c.name, data: { ...APPLIANCE_DEFAULTS, ...c.data } };
      this._render();
    });
    on("[data-remove]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.remove);
      if (window.confirm(this._t.confirmRemove(c.name))) this._ws({ type: "homesaldo/appliance/remove", subentry_id: c.id });
    });
    on("[data-cancel]", "click", () => {
      this._form = null;
      this._render();
    });

    on("[data-field]", "change", (el) => {
      const field = el.dataset.field;
      if (field === "title") {
        this._form.title = el.value;
        return;
      }
      const data = this._formData();
      let value = el.type === "checkbox" ? el.checked : el.value;
      if (el.type === "number") value = parseFloat(String(value).replace(",", "."));
      if (el.type === "time" && value) value = `${value}:00`;
      data[field] = value;
      if (field === "component_type") this._render();
    });
    on("[data-chip-add]", "click", (el) => {
      const field = el.dataset.chipAdd;
      const input = root.querySelector(`[data-chip-input="${field}"]`);
      const value = (input?.value || "").trim();
      if (!value) return;
      const data = this._formData();
      data[field] = [...(data[field] || []).filter((v) => v !== value), value];
      this._render();
    });
    on("[data-chip-remove]", "click", (el) => {
      const data = this._formData();
      const field = el.dataset.chipRemove;
      data[field] = (data[field] || []).filter((_, i) => i !== Number(el.dataset.index));
      this._render();
    });
    on("[data-save-appliance]", "click", () => {
      const title = root.querySelector('[data-field="title"]')?.value || this._form.title;
      const message = { type: "homesaldo/appliance/save", title, data: this._cleanAppliance(this._form.data) };
      if (this._form.subentry_id) message.subentry_id = this._form.subentry_id;
      this._ws(message);
    });
    on("[data-save-sources]", "click", () => {
      const data = { ...this._formData() };
      for (const key of ["battery_soc_sensor", "battery_power_sensor"]) if (!data[key]) delete data[key];
      this._ws({ type: "homesaldo/sources/save", data });
    });
  }

  _cleanAppliance(d) {
    const keep = ["component_type", "window_start", "window_end", "min_on_minutes", "min_off_minutes", "nominal_power_kw", "revert", "power_sensors"];
    const typeKeys = d.component_type === "climate_load" ? ["target_entities", "hvac_mode", "outside_sensor"] : ["target_entity"];
    const out = {};
    for (const key of [...keep, ...typeKeys]) if (d[key] !== undefined && d[key] !== "" && d[key] !== null) out[key] = d[key];
    return out;
  }
}

const STYLE = `
  :host { display: block; min-height: 100vh; background: var(--primary-background-color); color: var(--primary-text-color);
    font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); --hs-sun: #f2b134; --hs-grid: #7aa2d6;
    --hs-on: #2bb091; --hs-manual: #a371f7; }
  .toolbar { display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 12px;
    background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, #fff); }
  .title { font-size: 20px; }
  .tabs { display: flex; gap: 4px; padding: 8px 12px 0; border-bottom: 1px solid var(--divider-color); overflow-x: auto; }
  .tab { background: none; border: none; color: var(--secondary-text-color); padding: 10px 14px; font-size: 15px; cursor: pointer;
    border-bottom: 2px solid transparent; white-space: nowrap; }
  .tab.active { color: var(--primary-color); border-bottom-color: var(--primary-color); }
  .content { padding: 16px; max-width: 1200px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }
  .card { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 16px; }
  .card.error { color: var(--error-color); }
  .notice { border: 1px solid var(--primary-color); border-radius: 8px; padding: 8px 12px; }
  .label { color: var(--secondary-text-color); font-size: 13px; }
  .value { font-size: 26px; margin-top: 4px; }
  .value.small { font-size: 18px; }
  .sub { color: var(--secondary-text-color); font-size: 13px; margin-top: 2px; }

  .sankey { width: 100%; }
  .sankey svg { width: 100%; height: auto; display: block; overflow: visible; }
  .sankey .band { opacity: 1; }
  .sankey .flow { fill: none; stroke-linecap: round; stroke-dasharray: 0.1 16; opacity: 0.9; animation: hsflow linear infinite; }
  @keyframes hsflow { to { stroke-dashoffset: -32; } }
  .sankey text { font-family: inherit; paint-order: stroke; stroke: var(--primary-background-color); stroke-width: 3px; stroke-linejoin: round; }
  .sankey .nl { fill: var(--primary-text-color); font-size: 13px; font-weight: 500; }
  .sankey .nv { fill: var(--secondary-text-color); font-size: 11.5px; }
  .sankey .simtag { fill: var(--secondary-text-color); font-size: 9.5px; letter-spacing: 0.5px; }
  .sankey rect.sim { fill-opacity: 0.45; }
  .sankey .app { cursor: pointer; }
  .power { color: var(--secondary-text-color); font-size: 13px; display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; }
  .power .link { font-size: 13px; padding: 0; }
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
  .badge { margin-left: auto; border: 1px dashed var(--secondary-text-color); color: var(--secondary-text-color);
    border-radius: 6px; padding: 0 6px; font-size: 11px; }
  td .badge { margin-left: 0; }
  .manage { margin-left: auto; display: flex; gap: 4px; }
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
  code { font-size: 12px; }
  .actions { display: flex; gap: 12px; align-items: center; }
  .primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border: none; border-radius: 8px;
    padding: 10px 16px; cursor: pointer; font-size: 14px; }
  .link { background: none; border: none; color: var(--primary-color); cursor: pointer; font-size: 14px; padding: 4px 6px; }
  .link.danger { color: var(--error-color, #db4437); }
  .form { display: flex; flex-direction: column; gap: 14px; max-width: 720px; }
  .form h3 { margin: 0; }
  .field { display: flex; flex-direction: column; gap: 4px; font-size: 14px; }
  .field > span { color: var(--secondary-text-color); font-size: 13px; }
  .field input, .field select, .addrow input { font-size: 15px; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--divider-color);
    background: var(--primary-background-color); color: var(--primary-text-color); }
  .two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .check { display: flex; gap: 8px; align-items: center; font-size: 14px; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip-e { display: inline-flex; align-items: center; gap: 4px; border: 1px solid var(--divider-color); border-radius: 999px; padding: 2px 4px 2px 10px; }
  .x { background: none; border: none; color: var(--secondary-text-color); cursor: pointer; font-size: 16px; }
  .addrow { display: flex; gap: 8px; }
  .addrow input { flex: 1; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 6px 8px; border-bottom: 1px solid var(--divider-color); vertical-align: top; font-size: 14px; }
  td.when { white-space: nowrap; color: var(--secondary-text-color); }
  @media (max-width: 700px) {
    .content { padding: 10px; }
    .value { font-size: 22px; }
    .two { grid-template-columns: 1fr; }
  }
`;

customElements.define("homesaldo-panel", HomeSaldoPanel);
