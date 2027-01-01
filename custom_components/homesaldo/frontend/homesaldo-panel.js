// HomeSaldo sidebar panel: dashboard, appliances, settings and logbook.
// Plain web component without a build step, so anyone can read and change it.
const TEXTS = {
  en: {
    tabs: { dashboard: "Dashboard", appliances: "Appliances", plan: "Now & next", settings: "Settings", logbook: "Logbook" },
    subtitle: "Net metering, settled at home",
    sect: {
      status: "System status", attention: "Attention points", tips: "Tips", flow: "Where your power goes now", appliances: "Appliances",
      order: "What gets the sun first?", sunNow: "What has enough sun now?", today: "Today", tomorrow: "Tomorrow", report: "In simulation", ownSun: "What your appliances used today",
      sources: "Energy sources", battery: "Home battery", notifications: "Notifications", night: "Room for the sun",
      behaviour: "Language", holiday: "Holiday", backup: "Backup", explain: "Explained", price: "Power price",
    },
    st: {
      next: "Next on",
      price: "Power price", perKwh: (m) => `${m} per kWh`, cheap: "counts as sun",
      active: "On", paused: "Off: HomeSaldo touches nothing", holiday: "Holiday", touchesNothing: "off, touches nothing", sim: "Simulation", sun: "Sun now", battery: "Home battery", batteryFirst: "Battery first",
      night: "Room for the sun", today: "Used yourself today", off: "off", on: "on", upTo: (v) => `up to ${v}%`, upToToday: (v) => `up to ${v}%, or earlier when it gets full today anyway`, none: "not set", noMeasure: "no measurement",
      fromGrid: (kw) => `of which ${kw} kW from the grid`, toGrid: (kw) => `of which ${kw} kW back to the grid`,
    },
    hide: "Hide",
    backupHelp: "A readable JSON file with your energy sources and every appliance with its numbers. Handy as a backup, to move to another Home Assistant, or to share when someone helps you. Imported appliances always start in simulation.",
    exportBtn: "Export configuration", importBtn: "Import configuration",
    importTitle: (n) => `Import ${n} ${n === 1 ? "appliance" : "appliances"}`,
    importHelp: "Add them to the appliances you have, or replace everything. The energy sources from the file are taken over too. Everything imported starts in simulation.",
    importAdd: "Add", importReplace: "Replace everything",
    importDone: (a, r) => `Imported: ${a} added${r ? `, ${r} removed` : ""}.`, importBad: "This file is not a HomeSaldo configuration.",
    errors: {
      not_loaded: "HomeSaldo is not running right now. Reload it under Settings → Devices & services.",
      not_found: "That appliance no longer exists. Refresh the page.",
      invalid_type: "That kind of appliance is not known.",
      invalid: "Not saved, something does not fit",
      invalid_data: "Not saved, something does not fit",
      unauthorized: "Only an administrator can change this.",
    },
    notifyHelp: "The standard phones for every notification. An appliance can have its own phones instead (at Change); then only those get its notifications.",
    notifyStandard: "standard phones", notifyTo: "Notifications go to",
    usingStandard: "The standard phones (Settings > Notifications). Tap a phone to choose for this appliance.", backToStandard: "Back to the standard phones", noPhones: "No phones with the Home Assistant app found.",
    phonesOwnHelp: "Nothing chosen: the standard phones under Settings > Notifications.",
    nightKeepHelp: "Below this, HomeSaldo switches nothing on before sunrise. The battery itself keeps delivering to the house, down to its own minimum; keep this above it.",
    nightHelp: "At night your house runs on the battery anyway. This is only about appliances that would otherwise wait for the sun: HomeSaldo switches them on a little earlier, on what is left in the battery, so the battery is empty enough when the sun comes up. Which appliances: tick it at Change of that appliance.",
    helpBtn: "Explanation", gone: "no longer exists", pick: "Choose…",
    legMore: "Grey bar: may run. Dashed green: would run (simulation). Pink: the battery charged. Grey block: room for the sun.",
    planHelp: "Today at a glance: what the sun did and will probably do, and when each appliance may run, ran or will probably run. The grey line is the rest of the house, without the appliances below.",
    leg: { forecast: "sun forecast", sun: "sun", house: "rest of the house", surplus: "solar surplus", allowed: "may run", expected: "probably", ran: "ran", batt: "battery charged",
      sim: "would run (simulation)", night: "room for the sun", now: "now" },
    planTable: "When there is probably enough sun",
    nothingToday: "Probably not enough sun today", nothingTomorrow: "Probably not enough sun tomorrow", nothingMore: "No more sun expected today",
    planHelpTomorrow: "Tomorrow, from the forecast: when each appliance may run and will probably run.", planNoTomorrow: "No forecast for tomorrow yet.",
    batteryTomorrow: (w, kwh, first) => `Probably charges on solar surplus ${w}, about ${kwh} kWh tomorrow.${first ? ` Appliances wait until it is at ${first}% (Battery first).` : ""}`,
    batteryNoneTomorrow: "Tomorrow probably hardly any solar surplus: the house uses the sun itself, so the battery hardly charges.",
    forecastSource: { energy: "Hourly forecast of your energy dashboard.", estimate: "Estimated from the day total of your solar forecast.", none: "No solar forecast found." },
    today: "Today",
    box: { now: "Now", control: "Control", rules: "Rules", usage: "Usage", linked: "Linked" },
    usageSrc: { measured: (names, days) => `${names}, last ${days} days`, learning: (names) => names,
      fixed: (kw) => `estimated with the fixed power of ${kw} kW` },
    usageFixed: "Not measured. Add a power sensor at Change and HomeSaldo learns what it really uses.",
    roles: { controls: "Controls", power: "Measures the power", reads: "Reads" },
    expect: { on: (start, end) => `Will probably turn on around ${start}, until about ${end}`,
      stays: (end) => `Probably stays on until about ${end}`,
      window: (end) => `Probably enough sun for it until about ${end}`,
      none: "No sun expected for it today", noneLeft: "No more sun expected for it today" },
    trial: { line: (day, n) => `Day ${day} of the simulation: ${n} ${n === 1 ? "decision" : "decisions"}`,
      sun: (kwh, days) => `${days === 1 ? "today" : `in the last ${days} days`} live it would have used ${kwh} kWh more sun`,
      thumbs: (up, down) => `Your rating: ${up} × 👍, ${down} × 👎`,
      ask: "Rate its decisions in the logbook: would you have wanted this?",
      doubt: "You gave a 👎, so HomeSaldo does not advise going live yet." },
    fb: { up: "I would have wanted this", down: "I would not have wanted this" },
    preview: { today: "today", tomorrow: "tomorrow",
      line: (day, h, spans, was) => `With these numbers ${day}: about ${h} h (${spans}); now ${was} h`,
      same: (day, h) => `With these numbers ${day}: about ${h} h, the same as now`,
      none: (day, was) => `With these numbers it would not run ${day} (now ${was} h)` },
    hero: { and: "and",
      sun: (kw) => `The sun gives ${kw} kW now.`,
      running: (names) => ` On now: ${names}.`,
      next: (name, limit, left, start, sim) => ` Next${sim ? " (simulation)" : ""}: ${name}, from ${limit} kW${left ? ` left over (now ${left})` : ""}${start ? `, around ${start}` : ""}.`,
      dark: "No sun now; HomeSaldo waits for the next sunny hours.",
      noMeasure: "HomeSaldo gets no measurement of the sun or the grid right now, so it switches nothing on." },
    flowRing: { from: { sun: "sun", battery: "battery", grid: "grid" }, to: { house: "house", battery: "battery", grid: "export" },
      fromLong: { sun: "from the sun", battery: "from the battery", grid: "from the grid" },
      toLong: { house: "the house", battery: "the battery", export: "the grid" } },
    looks: { ring: "Ring", bar: "Bar" },
    saldo: { title: "Home balance today",
      used: "used", usedHead: (kwh) => `Used: ${kwh} kWh`, aria: "Where your power came from today",
      sunWent: (kwh, pct) => `Solar power (${kwh} kWh, ${pct}% used yourself) went to:`,
      help: "Net metering let the grid count what you exported against what you took. Without it, every kWh of solar power that you use yourself is worth the full price, and every kWh you export much less. HomeSaldo balances at home: as much solar power as possible into your own appliances and battery." },
    health: { ok: "All good", noMeasure: "No measurement", warn: (n) => `${n} ${n === 1 ? "point" : "points"} to look at`, trial: (n) => `${n} in simulation` },
    sub: { measure: "Measuring", steer: "Steering on", first: "Battery first", buy: "Buying", sell: "Selling back",
      cheap: "Cheap power", standard: "Standard", per: "Per appliance" },
    batteryNext: (w, kwh, first) => `Probably charges on solar surplus ${w}, about ${kwh} kWh more today.${first ? ` Appliances wait until it is at ${first}% (Battery first).` : ""}`,
    batteryToday: (x) => ` The battery needs ${x.need} kWh more and about ${x.left} kWh of sun is still coming, so the appliances ${x.ok ? "do not have to wait" : "wait"}.`,
    batteryCapHelp: (kw) => `Capacity and charging power tell HomeSaldo what the battery takes first, for example in the car's picture.${kw ? ` Learned: at most ${kw} kW.` : ""}`,
    batteryTodayHelp: "Forecasts are often too sunny, so HomeSaldo only counts on part of it. It checks again all day: if the battery falls behind, it goes first again.",
    batteryNone: "Today probably hardly any solar surplus: the house uses the sun itself, so the battery hardly charges.",
    goLive: "Switch to live", readyLive: "Ready to go live", goLiveConfirm: (n) => `Switch ${n} to live? From then on HomeSaldo really switches it.`,
    noData: "No measurements yet today.",
    sun: "Sun", grid: "Grid", home: "Meter cupboard", battery: "Battery",
    importing: "importing", exporting: "exporting", balanced: "in balance",
    charging: "charging", discharging: "discharging", idle: "idle",
    views: { flows: "Flows", circles: "Circles" },
    house: "House", export: "Export", exportShort: "To grid", restOfHouse: "Rest of the house", sunWord: "sun",
    flowAria: "Where the power comes from and where it goes",
    noFlow: "No measurement of the sun or the grid right now. This picture is back as soon as there is one.",
    powerFixed: (x) => `Not measured: HomeSaldo counts ${x} kW when it runs.`,
    powerLearning: (now) => `Now ${now}. Still learning what it usually uses; that needs some history.`,
    powerProfile: (now, typ, lo, hi, start, share, kwh) =>
      `Now ${now} · usually ${typ} kW` + (lo !== hi ? ` (${lo}–${hi})` : "") + (start ? ` · start-up up to ${start} kW` : "") +
      ` · runs ${share}% of the time, ${kwh} kWh a day`,
    suggest: "Suggest numbers from its measurements",
    suggestConfirm: (on, off, base, typ, hi) =>
      `Suggestion: on above ${on} kW, off below ${off} kW.\n\n` +
      (base ? `The house uses ${base} kW at night; ` : "") + `this appliance usually uses ${typ} kW, up to ${hi} kW.\n\nUse these values?`,
    overrideActive: "Set by hand", allAuto: "Everything back to Automatic",
    on: "On", off: "Off", unavailable: "Unavailable",
    modes: { auto: "Automatic", on: "On", off: "Off", leave: "Leave alone" },
    evModes: { auto: "Automatic", full: "Full", solar: "Sun only", off: "Don't charge", leave: "Leave alone" },
    evModesLong: { full: "Full, whatever it costs" },
    solarMinHelp: (kw) => `About 1.4 kW on one phase (or when the charger switches phases), 4.2 kW on three phases. HomeSaldo uses ${kw} kW now, to see whether the coming day has sun for the car.`,
    // What a mode does, under its name in the menu and under the buttons in the window.
    modeHelp: {
      auto: "HomeSaldo switches it on the sun, by its rules.",
      on: "Stays on, whatever the sun does.",
      off: "Stays off: HomeSaldo does not switch it on.",
      leave: "HomeSaldo keeps its hands off: you or your own automations decide.",
    },
    evModeHelp: {
      auto: "HomeSaldo decides: at night up to the night level, by day on the sun.",
      full: "Charge at full power, also from the grid or the battery.",
      solar: "Only charge on the sun, not at night.",
      off: "Do not charge.",
      leave: "HomeSaldo keeps its hands off the charger.",
    },
    notifyModeHelp: { auto: "A notification when there is enough sun.", off: "No notifications." },
    evAnyHelp: { auto: "HomeSaldo decides: below the level from the grid at any time, above it on the sun.", solar: "Only charge on the sun, never from the grid." },
    remoteModeHelp: { auto: "Starts on the sun once you made it ready.", on: "Starts as soon as it may, once; then automatic again.",
      off: "HomeSaldo does not start it and sends no messages." },
    simManualNote: "In simulation a manual mode switches nothing either: HomeSaldo only shows what it would do.",
    // On the tile: what it really does, and next to it what HomeSaldo would do in simulation.
    hpState: { on: "Turned up on the sun", off: "Normal" },
    simSays: { on: "With HomeSaldo live it would be on now", off: "With HomeSaldo live it would be off now", up: "With HomeSaldo live it would be a little higher now" },
    notByUs: "Not switched on by HomeSaldo",
    notifyModes: { auto: "Automatic", off: "No notifications" },
    remoteModes: { auto: "Automatic", on: "Start now", off: "Off" },
    remoteType: "Remote start",
    remoteState: { ready: "Ready to start", notReady: "Not ready", pressed: "Started" },
    remoteHelp: "With a start button HomeSaldo starts it itself on the sun, instead of sending a message. Make it ready on the machine (for a Bosch or Siemens: Remote Start). It never stops a program, and starting it yourself always works.",
    typePick: { switch_load: "Switch or smart plug", climate_load: "Air conditioner", heatpump_load: "Heat pump", ev_load: "Car (charger)", notify_load: "Washer, dryer or dishwasher" },
    typeHelp: { switch_load: "HomeSaldo switches it on when there is enough sun, and off again.", climate_load: "HomeSaldo lets them cool or heat on the sun, and then puts them back as they were.",
      ev_load: "HomeSaldo chooses the charger's mode: on the sun, at full power, or stop.",
      notify_load: "You get a message when there is enough sun. With a start button HomeSaldo starts it itself." },
    types: { switch_load: "Switch", climate_load: "Air conditioner", heatpump_load: "Heat pump", ev_load: "EV charger", notify_load: "Notification" },
    notifyState: { running: "Running", ranToday: "Ran today", sent: "Notification sent", waiting: "Waiting for sun" },
    windowToday: (w) => `Best time today: ${w}`,
    pause: "Turn off", resume: "Turn on", paused: "Off: HomeSaldo touches nothing",
    ev: {
      charging: (kw) => `Charging ${kw}`, notCharging: "Not charging", unplugged: "No car connected",
      fullNote: "full: the car stops at its own charge limit", stopNote: "charging stops there",
    },
    evp: {
      day: { today: "Today", tomorrow: "Tomorrow" }, tag: { today: "today", tomorrow: "tomorrow" },
      drag: "Drag the dots to change the levels.",
      legSun: "sun (forecast)", legGreen: "hour the car can charge on sun", legBatt: (soc) => `home battery first, up to ${soc}%`,
      legHouse: "rest of the house", legLine: "the car charges on sun above this line",
      start: "Charges on sun from", learned: "learned", phase1: "1 phase", phase3: "3 phases",
      battery: (soc, need, first, day) =>
        `The home battery is about ${soc}% ${day === "tomorrow" ? "tomorrow morning" : "now"} and first takes ${need} kWh of sun, up to ${first}%.`,
      green: (n) => (n === 0 ? "no green hour" : n === 1 ? "1 green hour" : `${n} green hours`),
      verdict: (name, green, kwh, level, unit, anyTime) => `${name}: ${green}, ${kwh} kWh of sun expected. ${anyTime ? "From the grid" : "At night"} it charges up to ${level} ${unit}.`,
      hasEnough: (level, unit, anyTime) => ` The car already has ${level} ${unit}, so it does not charge from the grid${anyTime ? "" : " tonight"}.`,
      noHours: "No forecast per hour, so HomeSaldo cannot see which hours have sun.",
    },
    simulation: "Simulation", simulationHelp: { on: "HomeSaldo shows what it would do, but does not do it.", off: "HomeSaldo does it for real." },
    pickFirst: (what) => `Choose first: ${what}.`,
    coffee: "Buy me a coffee (Ko-fi)",
    offAboveOn: (kw) => `The number for Off is higher than the one for On. HomeSaldo uses ${kw} kW for Off too.`,
    add: "Add appliance", edit: "Change", remove: "Remove", save: "Save", cancel: "Cancel",
    confirmRemove: (n) => `Remove ${n}? Its settings are deleted. If HomeSaldo has it on now, it first goes back to how it was.`,
    saved: "Saved. HomeSaldo reloads in a moment.",
    noAppliances: "No appliances yet. Add one, for example a boiler on a smart plug.",
    notConfigured: "HomeSaldo is not set up yet.", adminOnly: "View only: only an administrator can change the settings.",
    logEmpty: "Nothing switched yet, real or simulated.", warmup: "Just started: watching for two minutes.",
    f: {
      name: "Name", type: "Type", target_entity: "Device to switch", target_entities: "Air conditioners",
      hvac_mode: "What they do on solar power", cool: "Cool", heat: "Heat", auto: "Automatic (heats and cools)", outside_sensor: "Outside temperature sensor (optional)",
      window_start: "Allowed from", window_end: "Allowed until", min_on_minutes: "Minimum on time (min)",
      min_off_minutes: "Minimum off time (min)", nominal_power_kw: "No meter? Fill in what it uses (kW)",
      power_sensors: "Power meter (optional)", power_sensors_climate: "Power meter (optional; one per outdoor unit)",
      power_sensors_hp: "Power meter of the heat pump (recommended: it shows whether it runs by itself)", thermostat: "Thermostat",
      revert: "Manual mode goes back to Automatic", midnight: "At midnight", never: "Never",
      solar_sensors: "Solar power sensors", grid_sensor: "Grid power sensor (P1)", grid_import_positive: "It shows a plus when you take power from the grid",
      control_signal: "HomeSaldo looks at", solar_power: "The sun (with a home battery)",
      grid_export: "What goes to the grid (without a home battery)", battery_soc_sensor: "Battery charge (%) (optional)",
      battery_power_sensor: "Battery power (optional)", battery_charge_positive: "It shows a plus when the battery charges",
      addEntity: "Add", language: "Language of HomeSaldo's texts", langAuto: "Follow Home Assistant (everyone their own)",
      battery_first_soc: "Appliances wait until the battery is at (%, 0 = no waiting)",
      battery_full_today: "Do not wait when today's sun will fill it anyway",
      battery_capacity_kwh: "Battery capacity (kWh)", battery_max_kw: "Most it charges with (kW, empty: learned)", battery_full_margin: "Count on this share of the forecast (%)",
      buffer_degrees: "Solar buffer: with a lot of sun this many degrees extra (0 = off)", notify_default: "Phones for notifications",
      notify_services_own: "Send to (empty: the phones under Settings > Notifications)",
      pause_entity: "On holiday when this is on (optional, for example your own holiday mode)",
      busy_sensor: "What shows that it runs? (optional; an on/off sensor, its program or a power meter)",
      start_entity: "Start button (optional; then HomeSaldo starts it itself on the sun)",
      ready_sensor: "Ready to start (optional; for example Remote Start allowed)",
      latest_start: "Start at the latest at (optional; also without sun)",
      run_hours: "How long does a program take? (hours)", morning: "Every morning a message with the best time of the day",
      morning_time: "Morning advice at",
      night_remainder: "Before sunrise, use what is left in the battery",
      price_sensor: "Power price, sensor (optional)", price_buy: "Or a fixed price per kWh",
      price_sell_sensor: "What exporting pays, sensor (optional)", price_sell: "Or a fixed amount per kWh (may be negative)",
      cheap_below: "Below this price, power counts as sun (per kWh, empty: never)",
      night_keep_soc: "Keep this much in the battery (%)", night_forecast_sensor: "Solar forecast today, kWh (optional)",
      night_refill_kwh: "Only when at least this much sun is coming (kWh)", night_minutes: "Start this long before sunrise (min)",
      use_night_remainder: "Room for the sun: before sunrise, switch on early on what is left in the battery",
      level_sensor: "Charge level of the car (% or km)", level_max: "Full car (100 for %, or the range in km)",
      solar_min_kw: "Charges on sun from (kW, empty: learned)",
      mode_select: "Charger mode (select)", solar_option: "Its mode for charging on the sun", full_option: "Its mode for full power",
      charge_switch: "Charge switch (optional; to stop at the solar limit)", plug_sensor: "Car connected (optional)",
      forecast_today: "Solar forecast today, kWh (optional)", forecast_tomorrow: "Solar forecast tomorrow, kWh (optional)",
      night_start: "Night charging from", night_end: "Night charging until", unplug: "When the car is unplugged",
      ev_when: "Charging from the grid", ev_when_night: "Only at night", ev_when_day: "The whole day",
    },
    orderHelp: "Not enough sun for everything? Then the one higher up goes first. Drag ≡ to change the order, tap an appliance for its rules. The eye shows or hides it on the dashboard.",
    orderHelpView: "Not enough sun for everything? Then the one higher up goes first. Tap an appliance for its rules. Only an administrator can change the order.",
    sunChart: {
      signalSun: "Sun", signalExport: "Surplus", rest: "Rest of the house", free: "Left over", freeTo: "to the battery or the grid", on: "on", would: "would be on", charging: "charging", sent: "notification sent",
      short: (kw) => `${kw} kW short`, waits: "waits", sim: "simulation", noSignal: "No measurement of the sun right now.",
      battFull: "full enough", away: "not connected", battFirst: (pct) => `charges first, up to ${pct}%`,
      legOn: "runs", legAvail: "sun for it", legShort: "short",
      help: "Everything in kW, on one scale. From the top down, each appliance gets the sun that is left. Solid: it runs. Light: the sun there is for it. Striped: what it is short to start. When everything fits, everything runs at the same time. The number an appliance starts at already leaves room for the rest of your house.",
    },
    chain: {
      surplus: "Solar surplus", sun: (kw) => `sun the house does not use itself (sun now ${kw} kW)`,
      batteryFirst: (upto) => `charges first, ${upto}`, batteryBefore: "charges first: the appliances get what would go to the grid",
      batteryAfter: "charges with what is left after the appliances", grid: "what is still left goes to the grid",
      switch: (kw, h) => `on from ${kw} kW · ${h}`, climate: (heat, sp, kw, h) => `${heat ? "heat" : "cool"} to ${sp} °C from ${kw} kW · ${h}`, climateAuto: (hsp, csp, kw, h) => `heat to ${hsp} or cool to ${csp} °C from ${kw} kW · ${h}`,
      heatpump: (b, kw, h) => `thermostat ${b} °C further from ${kw} kW · ${h}`, notify: (kw, h) => `notification from ${kw} kW · ${h}`,
      remote: (kw, h) => `starts itself from ${kw} kW · ${h}`,
      ev: (night, sun, anyTime) => `${anyTime ? "always" : "at night up"} to ${night} · on sun up to ${sun}`, full: "full",
    },
    dragHint: "Drag to change the order (or use the arrow keys)", showOnDash: "Shown on the dashboard", hiddenOnDash: "Hidden on the dashboard",
    configure: "Settings of this appliance", openEntity: "Open in Home Assistant", close: "Close",
    simTitle: "In simulation: HomeSaldo decides and explains, but switches nothing", changeMode: "Change the mode",
    simBar: (n, m, ready) => `${n} of ${m} appliances in simulation${ready ? `, ${ready} ready to go live` : ""}. HomeSaldo explains what it would do, but switches nothing.`,
    advanced: "Advanced",
    advancedHint: { outside: "outside temperature and solar buffer", delays: "delays", night: "Room for the sun",
      phones: "phones", morning: "morning message", plug: "plug sensor, full car, charges on sun from", forecast: "forecast", revert: "when a manual mode ends" },
    tl: { sun: "Sun", house: "Rest of the house", forecast: "Sun forecast", surplus: "Solar surplus", on: "On", sim: "Would run", nothing: "Nothing measured yet" },
    log: { all: "All", today: "Today", yesterday: "Yesterday" },
    holidayStart: "Turn on", holidayStop: "Turn off", holidayNow: "On holiday now", holidayBy: (n) => `because ${n} is on`,
    holidayKeeps: (list) => `On · keeps going: ${list}`, holidayAllAlone: "On · everything left alone",
    holidayHelp: "On holiday HomeSaldo puts back what it switched on itself, and then leaves your appliances alone. Tick what should keep going, for example an air conditioner, so the empty house does not get too warm. It then cools to 27 °C unless you change it: enough against the worst heat, on little power. One that heats keeps its own temperature.",
    holidayList: "Keep going on holiday", holidayTo: { cool: "cool to", heat: "heat to" }, holidayAlone: "left alone", holidayGoes: "keeps going", holidayGuard: (buffer) => `keeps going, only on sun${buffer ? ", without solar buffer" : ""}`,
    yieldLive: "of solar power went into your appliances today", yieldSim: "of solar power would have gone into your appliances today, in simulation",
    yieldNone: "No sun yet today in the appliances HomeSaldo runs.",
    yieldSaved: (m, sim) => (sim ? ` (≈ ${m})` : `, ≈ ${m} saved`), yieldPlusSim: (v, m) => `In simulation another ${v} kWh${m ? ` (≈ ${m})` : ""}.`,
    priceNow: (m, cheap) => `Now ${m} per kWh${cheap ? ": counts as sun" : ""}.`,
    priceHelp: "Optional. With a price, HomeSaldo shows what the solar power in your appliances was worth: an indication, the kWh times the price of buying minus what exporting pays. With a limit, power below it counts as sun: appliances on Automatic go on within their allowed times (the battery does not have to go first), and the car charges at full power up to its solar limit. Nothing is planned ahead on prices.",
    untilTime: (hm) => `until ${hm}`, untilTomorrow: (hm) => `until tomorrow ${hm}`, untilMidnight: "until midnight", untilUnplug: "until unplugged",
    howLong: "for how long?", oneHour: "1 hour", threeHours: "3 hours", keepMidnight: "Until midnight", keepUnplug: "Until unplugged", keepNever: "Until I change it",
    untilLine: (mode, until) => `${mode} ${until}, then back to Automatic.`, untilNever: (mode) => `${mode} until you change it.`,
    testSend: "Send test notification", testSending: "Sending…", testNone: "No phones chosen yet.",
    testSent: (names) => `Sent to ${names}; check your phone.`, testFailed: (names) => `Could not send to ${names}.`,
    welcome: {
      title: "Getting started",
      intro: "Three steps to run your house on the sun. Every appliance starts in simulation: HomeSaldo explains what it would do, but switches nothing until you say so.",
      steps: {
        sources: ["Energy sources", "Where the sun, the grid and the home battery are measured.", "Settings"],
        appliances: ["Appliances", "Let HomeSaldo find them, or add one yourself.", "Find appliances"],
        live: ["Go live", "Watch the simulation for a few days, then switch an appliance to live.", "View the simulation"],
      },
    },
    heatpumpHelp: "HomeSaldo never changes the mode of the thermostat: when it heats, it goes a little warmer on the sun; when it cools, a little cooler. Afterwards it goes back, also after a restart. If someone changes the thermostat meanwhile, that wins.",
    hiddenNote: (n) => `${n} ${n === 1 ? "appliance is" : "appliances are"} hidden here; the eye in the order list on Appliances shows ${n === 1 ? "it" : "them"} again.`,
    up: "Higher", down: "Lower",
    discover: "Discover", discoverTitle: "Suggestions", discovering: "HomeSaldo is looking around your house…",
    discoverHelp: "Appliances that could run on the sun, the biggest users first. Nothing is added until you choose, and new appliances start in simulation.",
    discoverNone: "Nothing new found.", discoverShowIgnored: (n) => `Show ${n} hidden ${n === 1 ? "suggestion" : "suggestions"} again`,
    addThis: "Add", never: "Never suggest",
    sharedUnit: "These share an outdoor unit, so they become one appliance with one power sensor.",
    evFound: (solar) => `Charger with a solar mode (${solar}).`,
    discoverLine: (typ, share, kwh) => `usually ${typ} kW · runs ${share}% of the time · ${kwh} kWh a day`,
    above: { solar_power: (x) => `the sun delivers more than ${x} kW`, grid_export: (x) => `more than ${x} kW goes to the grid` },
    aboveFor: {
      solar_power: (x, z) => `the sun delivers more than ${x} kW for ${z} min`,
      grid_export: (x, z) => `more than ${x} kW goes to the grid for ${z} min`,
    },
    below: {
      solar_power: (y, z) => `the sun delivers less than ${y} kW for ${z} min`,
      grid_export: (y, z) => `less than ${y} kW goes to the grid for ${z} min`,
    },
    // The rule of an appliance as short lines: a word on the left, the numbers in the line.
    rl: { when: "When", on: "On", off: "Off", extra: "Extra", night: "Night", notify: "Notification", to: "To", morning: "Morning",
      start: "Start", latest: "At the latest", manual: "Yourself",
      sunnyDay: "Sunny day", normalDay: "Normal day", everyNight: "Every night", always: "Always", greyDay: "Day without sun", sunUpTo: "Charge up to" },
    rules: {
      switch_load: (c, i, s) => [
        ["when", `between ${c.start} and ${c.end}`],
        ["on", `when ${s.above(i("on_above"))}`],
        ["off", `when ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "before sunrise already on, on what is left in the home battery, to make room for the sun"],
      ],
      climate_load: (c, i, s) => c.auto ? [
        ["when", `between ${c.start} and ${c.end}, when it is colder than ${i("heat_limit")} °C or warmer than ${i("cool_limit")} °C inside`],
        ["on", `heat to ${i("heat_setpoint")} °C or cool to ${i("cool_setpoint")} °C when ${s.above(i("on_above"))}`],
        c.buffer && ["extra", `${c.buffer} °C further when ${s.above(i("buffer_above"))}`],
        ["off", `back to how ${c.units > 1 ? "they were" : "it was"} when ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "before sunrise already on, on what is left in the home battery, to make room for the sun"],
      ] : [
        ["when", `between ${c.start} and ${c.end}` +
          (c.inside ? `, when it is ${c.heat ? "colder" : "warmer"} than ${i("inside_limit")} °C inside` : "") +
          (c.outside ? `${c.inside ? " and" : ", when it is"} ${c.heat ? "colder" : "warmer"} than ${i("outside_limit")} °C outside` : "")],
        ["on", `${c.heat ? "heat" : "cool"} to ${i("setpoint")} °C when ${s.above(i("on_above"))}`],
        c.buffer && ["extra", `${c.buffer} °C ${c.heat ? "warmer" : "cooler"} when ${s.above(i("buffer_above"))}`],
        ["off", `back to how ${c.units > 1 ? "they were" : "it was"} when ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "before sunrise already on, on what is left in the home battery, to make room for the sun"],
      ],
      heatpump_load: (c, i, s) => [
        ["when", `between ${c.start} and ${c.end}` +
          (c.hpMeasured ? `, only while the heat pump itself runs (at least ${i("hp_min_kw")} kW), so a boiler stays off` : "")],
        ["on", `thermostat ${i("boost")} °C higher (when cooling: lower) when ${s.above(i("on_above"))}`],
        ["off", `back to where it was when ${s.below(i("off_below"), i("off_delay"))}`],
      ],
      notify_load: (c, i, s) => c.remote ? [
        ["when", `between ${c.start} and ${c.end}` + (c.ready ? ", when you made it ready (Remote Start on the machine)" : ", at most once a day")],
        ["start", `when ${s.aboveFor(i("on_above"), i("steady_minutes"))}`],
        c.latest && ["latest", `at ${c.latest} anyway, also without sun`],
        ["manual", "always: on the machine, or with Start now. HomeSaldo never stops a program."],
        ["notify", `not made ready? Then once a day "${c.name}: now is a good moment", on the same sun`],
        c.who && ["to", `messages (started, good moment): ${c.who}`],
        c.morning && ["morning", `at ${c.morning} the best time of the day`],
      ] : [
        ["when", `between ${c.start} and ${c.end}, once a day, not when it already ran`],
        ["notify", `"${c.name}: now is a good moment" when ${s.aboveFor(i("on_above"), i("steady_minutes"))}`],
        c.who && ["to", c.who],
        c.morning && ["morning", `at ${c.morning} the best time of the day`],
      ],
      ev_load: (c, i) => [
        { head: `Charging ${c.anyTime ? "at any time of day" : `at night (${c.start}–${c.end})`}, from the grid or the home battery. How far depends on the day that ${c.anyTime ? "is coming" : "comes after it"}:` },
        c.forecast && { icon: "sunny", key: "sunnyDay", v: `${i("sunny_night_level")} ${c.unit}`, tag: c.tag("sunny"),
          note: `when more than ${i("sunny_kwh")} kWh of sun is expected, and at least one hour is green` },
        { icon: "min", key: c.forecast || c.grey ? "normalDay" : c.anyTime ? "always" : "everyNight", v: `${i("min_level")} ${c.unit}`, tag: c.tag("normal"),
          note: c.grey ? "when at least one hour is green" : c.forecast ? "on other days" : undefined },
        c.grey && { icon: "grey", key: "greyDay", v: `${i("grey_night_level")} ${c.unit}`, tag: c.tag("grey"),
          note: "when no hour is green: the car gets no sun that day" },
        { head: "By day on the sun:" },
        { icon: "max", key: "sunUpTo", v: `${i("solar_max")} ${c.unit}`, note: c.maxNote, live: true },
      ],
    },
  },
  nl: {
    tabs: { dashboard: "Dashboard", appliances: "Verbruikers", plan: "Nu & straks", settings: "Instellingen", logbook: "Logboek" },
    subtitle: "Salderen doen we voortaan zelf",
    sect: {
      status: "Systeemstatus", attention: "Aandachtspunten", tips: "Tips", flow: "Waar je stroom nu heen gaat", appliances: "Verbruikers",
      order: "Wat krijgt de zon eerst?", sunNow: "Wat heeft nu genoeg zon?", today: "Vandaag", tomorrow: "Morgen", report: "In simulatie", ownSun: "Wat je verbruikers vandaag gebruikten",
      sources: "Energiebronnen", battery: "Thuisbatterij", notifications: "Meldingen", night: "Ruimte voor de zon",
      behaviour: "Taal", holiday: "Vakantie", backup: "Back-up", explain: "Uitleg", price: "Stroomprijs",
    },
    st: {
      next: "Volgende aan",
      price: "Stroomprijs", perKwh: (m) => `${m} per kWh`, cheap: "telt als zon",
      active: "Aan", paused: "Uit: HomeSaldo raakt niets aan", holiday: "Vakantie", touchesNothing: "uit, raakt niets aan", sim: "Simulatie", sun: "Zon nu", battery: "Thuisbatterij", batteryFirst: "Batterij eerst",
      night: "Ruimte voor de zon", today: "Vandaag zelf gebruikt", off: "uit", on: "aan", upTo: (v) => `tot ${v}%`, upToToday: (v) => `tot ${v}%, of eerder als hij vandaag toch vol wordt`, none: "niet ingesteld", noMeasure: "geen meting",
      fromGrid: (kw) => `waarvan ${kw} kW uit het net`, toGrid: (kw) => `waarvan ${kw} kW terug naar het net`,
    },
    hide: "Verbergen",
    backupHelp: "Een leesbaar JSON-bestand met je energiebronnen en alle verbruikers met hun getallen. Handig als back-up, om te verhuizen naar een andere Home Assistant, of om te delen als iemand je helpt. Geïmporteerde verbruikers beginnen altijd in simulatie.",
    exportBtn: "Configuratie exporteren", importBtn: "Configuratie importeren",
    importTitle: (n) => `${n} ${n === 1 ? "verbruiker" : "verbruikers"} importeren`,
    importHelp: "Voeg ze toe aan je huidige verbruikers, of vervang alles. De energiebronnen uit het bestand worden ook overgenomen. Alles wat je importeert begint in simulatie.",
    importAdd: "Toevoegen", importReplace: "Alles vervangen",
    importDone: (a, r) => `Geïmporteerd: ${a} toegevoegd${r ? `, ${r} verwijderd` : ""}.`, importBad: "Dit bestand is geen HomeSaldo-configuratie.",
    errors: {
      not_loaded: "HomeSaldo draait nu niet. Herlaad hem onder Settings → Devices & services.",
      not_found: "Die verbruiker bestaat niet meer. Ververs de pagina.",
      invalid_type: "Dat soort verbruiker is niet bekend.",
      invalid: "Niet opgeslagen, er klopt iets niet",
      invalid_data: "Niet opgeslagen, er klopt iets niet",
      unauthorized: "Alleen een beheerder kan dit wijzigen.",
    },
    notifyHelp: "De standaardtelefoons voor alle meldingen. Een verbruiker kan eigen telefoons krijgen (bij Wijzigen); dan krijgen alleen die zijn meldingen.",
    notifyStandard: "standaardtelefoons", notifyTo: "Meldingen gaan naar",
    usingStandard: "De standaardtelefoons (Instellingen > Meldingen). Tik op een telefoon om voor deze verbruiker te kiezen.", backToStandard: "Terug naar de standaardtelefoons", noPhones: "Geen telefoons met de Home Assistant-app gevonden.",
    phonesOwnHelp: "Niets gekozen: de standaardtelefoons bij Instellingen > Meldingen.",
    nightKeepHelp: "Daaronder zet HomeSaldo voor zonsopkomst niets meer aan. De batterij zelf levert gewoon door aan het huis, tot zijn eigen minimum; houd dit daarboven.",
    nightHelp: "'s Nachts draait je huis toch al op de batterij. Dit gaat alleen over verbruikers die anders op de zon wachten: HomeSaldo zet ze iets eerder aan, op wat er nog in de batterij zit, zodat de batterij leeg genoeg is als de zon opkomt. Welke verbruikers: vink het aan bij Wijzigen van die verbruiker.",
    helpBtn: "Uitleg", gone: "bestaat niet meer", pick: "Kies…",
    legMore: "Grijze balk: mag draaien. Groen gestippeld: zou draaien (simulatie). Roze: de batterij laadde. Grijs vlak: ruimte voor de zon.",
    planHelp: "Vandaag in één oogopslag: wat de zon deed en waarschijnlijk nog doet, en wanneer elke verbruiker mag, draaide of waarschijnlijk gaat draaien. De grijze lijn is de rest van het huis, zonder de verbruikers hieronder.",
    leg: { forecast: "verwachting zon", sun: "zon", house: "rest van het huis", surplus: "zonoverschot", allowed: "mag draaien", expected: "waarschijnlijk", ran: "draaide", batt: "batterij laadde",
      sim: "zou draaien (simulatie)", night: "ruimte voor de zon", now: "nu" },
    planTable: "Wanneer er waarschijnlijk genoeg zon is",
    nothingToday: "Vandaag waarschijnlijk niet genoeg zon", nothingTomorrow: "Morgen waarschijnlijk niet genoeg zon", nothingMore: "Vandaag geen zon meer verwacht",
    planHelpTomorrow: "Morgen, uit de verwachting: wanneer elke verbruiker mag en waarschijnlijk gaat draaien.", planNoTomorrow: "Nog geen verwachting voor morgen.",
    batteryTomorrow: (w, kwh, first) => `Laadt waarschijnlijk met zonoverschot ${w}, morgen ongeveer ${kwh} kWh.${first ? ` Verbruikers wachten tot hij op ${first}% staat (Batterij eerst).` : ""}`,
    batteryNoneTomorrow: "Morgen waarschijnlijk nauwelijks zonoverschot: het huis gebruikt de zon zelf, dus de batterij laadt nauwelijks.",
    forecastSource: { energy: "Verwachting per uur van je energiedashboard.", estimate: "Geschat uit het dagtotaal van je zonverwachting.", none: "Geen zonverwachting gevonden." },
    today: "Vandaag",
    box: { now: "Nu", control: "Bediening", rules: "Regels", usage: "Verbruik", linked: "Gekoppeld" },
    usageSrc: { measured: (names, days) => `${names}, afgelopen ${days} dagen`, learning: (names) => names,
      fixed: (kw) => `geschat met het vaste vermogen van ${kw} kW` },
    usageFixed: "Niet gemeten. Voeg bij Wijzigen een vermogenssensor toe, dan leert HomeSaldo wat hij echt gebruikt.",
    roles: { controls: "Bedient", power: "Meet het vermogen", reads: "Leest" },
    expect: { on: (start, end) => `Gaat waarschijnlijk rond ${start} aan, tot ±${end}`,
      stays: (end) => `Blijft waarschijnlijk aan tot ±${end}`,
      window: (end) => `Waarschijnlijk genoeg zon voor hem tot ±${end}`,
      none: "Vandaag verwacht HomeSaldo er geen zon voor", noneLeft: "Vandaag komt er waarschijnlijk geen zon meer voor" },
    trial: { line: (day, n) => `Dag ${day} van de simulatie: ${n} ${n === 1 ? "beslissing" : "beslissingen"}`,
      sun: (kwh, days) => `${days === 1 ? "vandaag" : `de afgelopen ${days} dagen`} had dit live ${kwh} kWh meer zon gebruikt`,
      thumbs: (up, down) => `Jouw oordeel: ${up} × 👍, ${down} × 👎`,
      ask: "Beoordeel de beslissingen in het logboek: had je dit gewild?",
      doubt: "Je gaf een 👎, dus HomeSaldo raadt live zetten nog niet aan." },
    fb: { up: "Had ik gewild", down: "Had ik niet gewild" },
    preview: { today: "vandaag", tomorrow: "morgen",
      line: (day, h, spans, was) => `Met deze getallen ${day}: ±${h} uur (${spans}); nu ${was} uur`,
      same: (day, h) => `Met deze getallen ${day}: ±${h} uur, net als nu`,
      none: (day, was) => `Met deze getallen draait hij ${day} niet (nu ${was} uur)` },
    hero: { and: "en",
      sun: (kw) => `De zon levert nu ${kw} kW.`,
      running: (names) => ` Nu aan: ${names}.`,
      next: (name, limit, left, start, sim) => ` Als volgende${sim ? " (simulatie)" : ""}: ${name}, vanaf ${limit} kW${left ? ` over (nu ${left})` : ""}${start ? `, rond ${start}` : ""}.`,
      dark: "Er is nu geen zon; HomeSaldo wacht op de volgende zonnige uren.",
      noMeasure: "HomeSaldo krijgt nu geen meting van de zon of het net, en zet daarom niets aan." },
    flowRing: { from: { sun: "zon", battery: "batterij", grid: "net" }, to: { house: "huis", battery: "batterij", grid: "terug" },
      fromLong: { sun: "van de zon", battery: "uit de batterij", grid: "uit het net" },
      toLong: { house: "huis", battery: "batterij", export: "het net" } },
    looks: { ring: "Ring", bar: "Balk" },
    saldo: { title: "Thuissaldo vandaag",
      used: "verbruikt", usedHead: (kwh) => `Verbruikt: ${kwh} kWh`, aria: "Waar je stroom vandaag vandaan kwam",
      sunWent: (kwh, pct) => `Zonnestroom (${kwh} kWh, ${pct}% zelf gebruikt) ging naar:`,
      help: "Met salderen trok het net wat je terugleverde af van wat je afnam. Zonder salderen is elke kWh zonnestroom die je zelf gebruikt de volle prijs waard, en elke kWh die je teruglevert veel minder. HomeSaldo saldeert thuis: zoveel mogelijk zonnestroom naar je eigen verbruikers en batterij." },
    health: { ok: "Alles in orde", noMeasure: "Geen meting", warn: (n) => `${n} ${n === 1 ? "punt" : "punten"} om naar te kijken`, trial: (n) => `${n} in simulatie` },
    sub: { measure: "Meten", steer: "Sturen op", first: "Batterij eerst", buy: "Inkoop", sell: "Teruglevering",
      cheap: "Goedkope stroom", standard: "Standaard", per: "Per verbruiker" },
    batteryNext: (w, kwh, first) => `Laadt waarschijnlijk met zonoverschot ${w}, vandaag nog ongeveer ${kwh} kWh.${first ? ` Verbruikers wachten tot hij op ${first}% staat (Batterij eerst).` : ""}`,
    batteryToday: (x) => ` De batterij heeft nog ${x.need} kWh nodig en er komt nog ongeveer ${x.left} kWh zon, dus de verbruikers ${x.ok ? "hoeven niet te wachten" : "wachten"}.`,
    batteryCapHelp: (kw) => `Capaciteit en laadvermogen vertellen HomeSaldo wat de batterij eerst krijgt, bijvoorbeeld in de grafiek van de auto.${kw ? ` Geleerd: maximaal ${kw} kW.` : ""}`,
    batteryTodayHelp: "Zonverwachtingen zijn vaak te rooskleurig, dus HomeSaldo rekent maar met een deel ervan. Hij kijkt de hele dag opnieuw: loopt de batterij achter, dan gaat hij weer voor.",
    batteryNone: "Vandaag waarschijnlijk nauwelijks zonoverschot: het huis gebruikt de zon zelf, dus de batterij laadt nauwelijks.",
    goLive: "Live zetten", readyLive: "Klaar om live te gaan", goLiveConfirm: (n) => `${n} live zetten? Vanaf dan schakelt HomeSaldo hem echt.`,
    noData: "Vandaag nog geen metingen.",
    sun: "Zon", grid: "Net", home: "Meterkast", battery: "Batterij",
    importing: "afnemen", exporting: "terugleveren", balanced: "in balans",
    charging: "laadt", discharging: "levert", idle: "staat stil",
    views: { flows: "Stromen", circles: "Bolletjes" },
    house: "Huis", export: "Teruglevering", exportShort: "Naar net", restOfHouse: "Rest van het huis", sunWord: "zon",
    flowAria: "Waar de stroom vandaan komt en waar hij heen gaat",
    noFlow: "Nu geen meting van de zon of het net. Dit plaatje is terug zodra die er weer is.",
    powerFixed: (x) => `Niet gemeten: HomeSaldo rekent met ${x} kW als hij draait.`,
    powerLearning: (now) => `Nu ${now}. HomeSaldo leert nog wat hij meestal gebruikt; daar is wat geschiedenis voor nodig.`,
    powerProfile: (now, typ, lo, hi, start, share, kwh) =>
      `Nu ${now} · meestal ${typ} kW` + (lo !== hi ? ` (${lo}–${hi})` : "") + (start ? ` · bij opstarten tot ${start} kW` : "") +
      ` · draait ${share}% van de tijd, ${kwh} kWh per dag`,
    suggest: "Getallen voorstellen uit metingen",
    suggestConfirm: (on, off, base, typ, hi) =>
      `Voorstel: aan vanaf ${on} kW, uit onder ${off} kW.\n\n` +
      (base ? `Het huis gebruikt 's nachts ${base} kW; ` : "") + `dit apparaat meestal ${typ} kW, tot ${hi} kW.\n\nDeze waarden overnemen?`,
    overrideActive: "Met de hand gezet", allAuto: "Alles terug naar Automatisch",
    on: "Aan", off: "Uit", unavailable: "Niet bereikbaar",
    modes: { auto: "Automatisch", on: "Aan", off: "Uit", leave: "Met rust laten" },
    evModes: { auto: "Automatisch", full: "Vol", solar: "Alleen zon", off: "Niet laden", leave: "Met rust laten" },
    evModesLong: { full: "Vol, koste wat kost" },
    solarMinHelp: (kw) => `Ongeveer 1,4 kW op één fase (of als de laadpaal van fase wisselt), 4,2 kW op drie fasen. HomeSaldo rekent nu met ${kw} kW, om te zien of de komende dag zon heeft voor de auto.`,
    modeHelp: {
      auto: "HomeSaldo schakelt hem op de zon, volgens zijn regels.",
      on: "Blijft aan, wat de zon ook doet.",
      off: "Blijft uit: HomeSaldo zet hem niet aan.",
      leave: "HomeSaldo blijft eraf: jij of je eigen automatiseringen bepalen.",
    },
    evModeHelp: {
      auto: "HomeSaldo kiest: 's nachts tot het nachtniveau, overdag op de zon.",
      full: "Laden op vol vermogen, ook uit net of batterij.",
      solar: "Alleen laden op zon, 's nachts niet.",
      off: "Niet laden.",
      leave: "HomeSaldo blijft van de laadpaal af.",
    },
    notifyModeHelp: { auto: "Een melding als er genoeg zon is.", off: "Geen meldingen." },
    evAnyHelp: { auto: "HomeSaldo kiest: onder het niveau meteen van het net, daarboven op de zon.", solar: "Alleen laden op zon, nooit van het net." },
    remoteModeHelp: { auto: "Start op de zon zodra je hem klaargezet hebt.", on: "Start zodra het mag, één keer; daarna weer automatisch.",
      off: "HomeSaldo start hem niet en stuurt geen meldingen." },
    simManualNote: "In simulatie schakelt ook een handmatige stand niets: HomeSaldo laat alleen zien wat hij zou doen.",
    hpState: { on: "Hoger op de zon", off: "Normaal" },
    simSays: { on: "Met HomeSaldo live was hij nu aan", off: "Met HomeSaldo live was hij nu uit", up: "Met HomeSaldo live stond hij nu iets hoger" },
    notByUs: "Niet door HomeSaldo aangezet",
    notifyModes: { auto: "Automatisch", off: "Geen meldingen" },
    remoteModes: { auto: "Automatisch", on: "Nu starten", off: "Uit" },
    remoteType: "Start op afstand",
    remoteState: { ready: "Klaar om te starten", notReady: "Niet klaargezet", pressed: "Gestart" },
    remoteHelp: "Met een startknop start HomeSaldo hem zelf op de zon, in plaats van een melding te sturen. Zet hem klaar op de machine (bij Bosch of Siemens: Remote Start). Een programma stopt HomeSaldo nooit, en zelf starten kan altijd.",
    typePick: { switch_load: "Schakelaar of slimme stekker", climate_load: "Airco", heatpump_load: "Warmtepomp", ev_load: "Auto (laadpaal)", notify_load: "Wasmachine, droger of vaatwasser" },
    typeHelp: { switch_load: "HomeSaldo zet hem aan als er genoeg zon is, en weer uit.", climate_load: "HomeSaldo laat ze koelen of verwarmen op de zon, en zet ze daarna terug zoals ze stonden.",
      ev_load: "HomeSaldo kiest de stand van de laadpaal: op de zon, op vol vermogen, of stoppen.",
      notify_load: "Je krijgt een melding als er genoeg zon is. Met een startknop start HomeSaldo hem zelf." },
    types: { switch_load: "Schakelaar", climate_load: "Airco", heatpump_load: "Warmtepomp", ev_load: "Laadpaal", notify_load: "Melding" },
    notifyState: { running: "Draait", ranToday: "Heeft vandaag gedraaid", sent: "Melding verstuurd", waiting: "Wacht op zon" },
    windowToday: (w) => `Beste moment vandaag: ${w}`,
    pause: "Uitzetten", resume: "Aanzetten", paused: "Uit: HomeSaldo raakt niets aan",
    ev: {
      charging: (kw) => `Laadt ${kw}`, notCharging: "Laadt niet", unplugged: "Geen auto aangesloten",
      fullNote: "vol: de auto stopt zelf op zijn laadlimiet", stopNote: "daar stopt het laden",
    },
    evp: {
      day: { today: "Vandaag", tomorrow: "Morgen" }, tag: { today: "vandaag", tomorrow: "morgen" },
      drag: "Sleep de bolletjes om de niveaus te wijzigen.",
      legSun: "zon (verwachting)", legGreen: "uur waarin de auto op zon kan laden", legBatt: (soc) => `thuisbatterij eerst, tot ${soc}%`,
      legHouse: "rest van het huis", legLine: "boven deze lijn laadt de auto op zon",
      start: "Laadt op zon vanaf", learned: "geleerd", phase1: "1 fase", phase3: "3 fasen",
      battery: (soc, need, first, day) =>
        `De thuisbatterij is ${day === "tomorrow" ? "morgenochtend" : "nu"} ongeveer ${soc}% en krijgt eerst ${need} kWh zon, tot ${first}%.`,
      green: (n) => (n === 0 ? "geen groen uur" : n === 1 ? "1 groen uur" : `${n} groene uren`),
      verdict: (name, green, kwh, level, unit, anyTime) => `${name}: ${green}, ${kwh} kWh zon verwacht. ${anyTime ? "Van het net" : "'s Nachts"} laden tot ${level} ${unit}.`,
      hasEnough: (level, unit, anyTime) => ` De auto heeft al ${level} ${unit}, dus hij laadt ${anyTime ? "niet" : "'s nachts niet"} van het net.`,
      noHours: "Geen zonverwachting per uur: HomeSaldo ziet niet welke uren zon hebben.",
    },
    simulation: "Simulatie", simulationHelp: { on: "HomeSaldo laat zien wat hij zou doen, maar doet het niet.", off: "HomeSaldo doet het echt." },
    pickFirst: (what) => `Kies eerst: ${what}.`,
    coffee: "Trakteer op een koffie (Ko-fi)",
    offAboveOn: (kw) => `Het getal bij Uit is hoger dan dat bij Aan. HomeSaldo rekent daarom ook voor Uit met ${kw} kW.`,
    add: "Verbruiker toevoegen", edit: "Wijzigen", remove: "Verwijderen", save: "Opslaan", cancel: "Annuleren",
    confirmRemove: (n) => `${n} verwijderen? De instellingen gaan weg. Heeft HomeSaldo hem nu aan staan, dan gaat hij eerst terug naar hoe hij stond.`,
    saved: "Opgeslagen. HomeSaldo laadt zo opnieuw.",
    noAppliances: "Nog geen verbruikers. Voeg er een toe, bijvoorbeeld een boiler op een slimme stekker.",
    notConfigured: "HomeSaldo is nog niet ingesteld.", adminOnly: "Je kijkt mee: alleen een beheerder kan de instellingen wijzigen.",
    logEmpty: "Er is nog niets geschakeld, echt of gesimuleerd.", warmup: "Net opgestart: eerst twee minuten kijken.",
    f: {
      name: "Naam", type: "Soort", target_entity: "Apparaat om te schakelen", target_entities: "Airco's",
      hvac_mode: "Wat ze doen op zon", cool: "Koelen", heat: "Verwarmen", auto: "Automatisch (verwarmt en koelt)", outside_sensor: "Sensor buitentemperatuur (optioneel)",
      window_start: "Toegestaan vanaf", window_end: "Toegestaan tot", min_on_minutes: "Minimale aan-tijd (min)",
      min_off_minutes: "Minimale uit-tijd (min)", nominal_power_kw: "Geen meter? Vul in wat hij gebruikt (kW)",
      power_sensors: "Vermogensmeter (optioneel)", power_sensors_climate: "Vermogensmeter (optioneel; één per buitenunit)",
      power_sensors_hp: "Vermogensmeter van de warmtepomp (aanbevolen: die laat zien of hij zelf draait)", thermostat: "Thermostaat",
      revert: "Handmatige stand gaat terug naar Automatisch", midnight: "Om 00:00", never: "Nooit",
      solar_sensors: "Sensoren zonnevermogen", grid_sensor: "Sensor netvermogen (P1)", grid_import_positive: "Die geeft een plusgetal als je stroom afneemt",
      control_signal: "HomeSaldo kijkt naar", solar_power: "De zon (met thuisbatterij)",
      grid_export: "Wat er naar het net gaat (zonder thuisbatterij)", battery_soc_sensor: "Batterijlading (%) (optioneel)",
      battery_power_sensor: "Batterijvermogen (optioneel)", battery_charge_positive: "Die geeft een plusgetal als de batterij laadt",
      addEntity: "Toevoegen", language: "Taal van de HomeSaldo-teksten", langAuto: "Volg Home Assistant (ieder zijn eigen taal)",
      battery_first_soc: "Verbruikers wachten tot de batterij staat op (%, 0 = niet wachten)",
      battery_full_today: "Niet wachten als de zon hem vandaag toch wel vol krijgt",
      battery_capacity_kwh: "Capaciteit van de batterij (kWh)", battery_max_kw: "Maximaal laadvermogen (kW, leeg: geleerd)", battery_full_margin: "Reken op dit deel van de verwachting (%)",
      buffer_degrees: "Zonnebuffer: bij veel zon zoveel graden extra (0 = uit)", notify_default: "Telefoons voor meldingen",
      notify_services_own: "Sturen naar (leeg: de telefoons bij Instellingen > Meldingen)",
      pause_entity: "Op vakantie als dit aan staat (optioneel, bijvoorbeeld je eigen vakantiestand)",
      busy_sensor: "Waaraan zie je dat hij draait? (optioneel; een aan/uit-sensor, zijn programma of een vermogensmeter)",
      start_entity: "Startknop (optioneel; dan start HomeSaldo hem zelf op de zon)",
      ready_sensor: "Mag starten (optioneel; bijvoorbeeld Remote Start allowed)",
      latest_start: "Uiterlijk starten om (optioneel; ook zonder zon)",
      run_hours: "Hoe lang duurt een programma? (uur)", morning: "Elke ochtend een bericht met het beste moment van de dag",
      morning_time: "Ochtendadvies om",
      night_remainder: "Voor zonsopkomst gebruiken wat er nog in de batterij zit",
      price_sensor: "Stroomprijs, sensor (optioneel)", price_buy: "Of een vaste prijs per kWh",
      price_sell_sensor: "Vergoeding voor terugleveren, sensor (optioneel)", price_sell: "Of een vast bedrag per kWh (mag negatief)",
      cheap_below: "Onder deze prijs telt stroom als zon (per kWh, leeg: nooit)",
      night_keep_soc: "Zoveel blijft in de batterij (%)", night_forecast_sensor: "Zonverwachting vandaag, kWh (optioneel)",
      night_refill_kwh: "Alleen als er minstens zoveel zon komt (kWh)", night_minutes: "Begin zo lang voor zonsopkomst (min)",
      use_night_remainder: "Ruimte voor de zon: voor zonsopkomst alvast aan op wat er nog in de batterij zit",
      level_sensor: "Lading van de auto (% of km)", level_max: "Volle auto (100 bij %, of de actieradius in km)",
      solar_min_kw: "Laadt op zon vanaf (kW, leeg: geleerd)",
      mode_select: "Stand van de laadpaal (select)", solar_option: "Zijn stand voor laden op zon", full_option: "Zijn stand voor vol vermogen",
      charge_switch: "Laadschakelaar (optioneel; om te stoppen bij de zongrens)", plug_sensor: "Auto aangesloten (optioneel)",
      forecast_today: "Zonverwachting vandaag, kWh (optioneel)", forecast_tomorrow: "Zonverwachting morgen, kWh (optioneel)",
      night_start: "Nachtladen vanaf", night_end: "Nachtladen tot", unplug: "Als de kabel eruit gaat",
      ev_when: "Laden van het net", ev_when_night: "Alleen 's nachts", ev_when_day: "De hele dag",
    },
    orderHelp: "Niet genoeg zon voor alles? Dan gaat voor wat hoger staat. Sleep ≡ om de volgorde te wijzigen, tik op een verbruiker voor zijn regels. Het oogje toont of verbergt hem op het dashboard.",
    orderHelpView: "Niet genoeg zon voor alles? Dan gaat voor wat hoger staat. Tik op een verbruiker voor zijn regels. Alleen een beheerder kan de volgorde wijzigen.",
    sunChart: {
      signalSun: "Zon", signalExport: "Overschot", rest: "Rest van het huis", free: "Over", freeTo: "naar de batterij of het net", on: "aan", would: "zou aan staan", charging: "laadt", sent: "melding gestuurd",
      short: (kw) => `${kw} kW tekort`, waits: "wacht", sim: "simulatie", noSignal: "Nu geen meting van de zon.",
      battFull: "vol genoeg", away: "niet aangesloten", battFirst: (pct) => `laadt eerst, tot ${pct}%`,
      legOn: "draait", legAvail: "zon voor hem", legShort: "tekort",
      help: "Alles in kW, op één schaal. Van boven naar beneden krijgt elke verbruiker de zon die er nog over is. Vol: hij draait. Licht: de zon die er voor hem is. Gestreept: wat hij tekortkomt om te starten. Past alles, dan draait alles tegelijk. Het getal waarop een verbruiker start houdt al ruimte voor de rest van je huis.",
    },
    chain: {
      surplus: "Zonoverschot", sun: (kw) => `zon die het huis niet zelf gebruikt (zon nu ${kw} kW)`,
      batteryFirst: (upto) => `laadt eerst, ${upto}`, batteryBefore: "laadt eerst: de verbruikers krijgen wat anders naar het net zou gaan",
      batteryAfter: "laadt met wat er na de verbruikers over is", grid: "wat er dan nog over is, gaat naar het net",
      switch: (kw, h) => `aan vanaf ${kw} kW · ${h}`, climate: (heat, sp, kw, h) => `${heat ? "verwarmen" : "koelen"} op ${sp} °C vanaf ${kw} kW · ${h}`, climateAuto: (hsp, csp, kw, h) => `verwarmen op ${hsp} of koelen op ${csp} °C vanaf ${kw} kW · ${h}`,
      heatpump: (b, kw, h) => `thermostaat ${b} °C verder vanaf ${kw} kW · ${h}`, notify: (kw, h) => `melding vanaf ${kw} kW · ${h}`,
      remote: (kw, h) => `start zelf vanaf ${kw} kW · ${h}`,
      ev: (night, sun, anyTime) => `${anyTime ? "altijd" : "'s nachts"} tot ${night} · op zon tot ${sun}`, full: "vol",
    },
    dragHint: "Sleep om de volgorde te wijzigen (of gebruik de pijltjestoetsen)", showOnDash: "Zichtbaar op het dashboard", hiddenOnDash: "Verborgen op het dashboard",
    configure: "Instellingen van deze verbruiker", openEntity: "Openen in Home Assistant", close: "Sluiten",
    simTitle: "In simulatie: HomeSaldo beslist en legt uit, maar schakelt niets", changeMode: "Stand wijzigen",
    simBar: (n, m, ready) => `${n} van ${m} verbruikers in simulatie${ready ? `, ${ready} klaar om live te gaan` : ""}. HomeSaldo legt uit wat hij zou doen, maar schakelt niets.`,
    advanced: "Geavanceerd",
    advancedHint: { outside: "buitentemperatuur en zonnebuffer", delays: "vertragingen", night: "ruimte voor de zon",
      phones: "telefoons", morning: "ochtendbericht", plug: "stekkersensor, volle auto, laadt op zon vanaf", forecast: "verwachting", revert: "wanneer een handmatige stand stopt" },
    tl: { sun: "Zon", house: "Rest van het huis", forecast: "Verwachting zon", surplus: "Zonoverschot", on: "Aan", sim: "Zou draaien", nothing: "Nog niets gemeten" },
    log: { all: "Alles", today: "Vandaag", yesterday: "Gisteren" },
    holidayStart: "Aanzetten", holidayStop: "Uitzetten", holidayNow: "Nu op vakantie", holidayBy: (n) => `omdat ${n} aan staat`,
    holidayKeeps: (list) => `Aan · gaat door: ${list}`, holidayAllAlone: "Aan · alles met rust gelaten",
    holidayHelp: "Op vakantie zet HomeSaldo terug wat hij zelf aanzette, en laat daarna je verbruikers met rust. Vink aan wat moet doorgaan, bijvoorbeeld een airco, zodat het lege huis niet te warm wordt. Die koelt dan tot 27 °C, tenzij je dat wijzigt: genoeg tegen de ergste hitte, met weinig stroom. Een airco die verwarmt houdt zijn eigen temperatuur aan.",
    holidayList: "Doorgaan op vakantie", holidayTo: { cool: "koelen tot", heat: "verwarmen tot" }, holidayAlone: "met rust gelaten", holidayGoes: "gaat door", holidayGuard: (buffer) => `gaat door, alleen op zon${buffer ? ", zonder zonnebuffer" : ""}`,
    yieldLive: "zonnestroom ging vandaag in je verbruikers", yieldSim: "zonnestroom was vandaag in je verbruikers gegaan, in simulatie",
    yieldNone: "Vandaag nog geen zon in de verbruikers die HomeSaldo stuurt.",
    yieldSaved: (m, sim) => (sim ? ` (≈ ${m})` : `, ≈ ${m} bespaard`), yieldPlusSim: (v, m) => `In simulatie nog ${v} kWh erbij${m ? ` (≈ ${m})` : ""}.`,
    priceNow: (m, cheap) => `Nu ${m} per kWh${cheap ? ": telt als zon" : ""}.`,
    priceHelp: "Optioneel. Met een prijs laat HomeSaldo zien wat de zonnestroom in je verbruikers waard was: een indicatie, de kWh maal de inkoopprijs min wat terugleveren oplevert. Met een grens telt stroom onder die prijs als zon: verbruikers op Automatisch gaan aan binnen hun toegestane tijden (de batterij hoeft dan niet eerst), en de auto laadt op vol vermogen tot zijn zongrens. Er wordt niets vooruit gepland op prijzen.",
    untilTime: (hm) => `tot ${hm}`, untilTomorrow: (hm) => `tot morgen ${hm}`, untilMidnight: "tot middernacht", untilUnplug: "tot afkoppelen",
    howLong: "hoe lang?", oneHour: "1 uur", threeHours: "3 uur", keepMidnight: "Tot middernacht", keepUnplug: "Tot afkoppelen", keepNever: "Tot ik het wijzig",
    untilLine: (mode, until) => `${mode} ${until}, daarna weer Automatisch.`, untilNever: (mode) => `${mode} tot je het wijzigt.`,
    testSend: "Stuur testmelding", testSending: "Versturen…", testNone: "Nog geen telefoons gekozen.",
    testSent: (names) => `Verstuurd naar ${names}; kijk op je telefoon.`, testFailed: (names) => `Niet gelukt naar ${names}.`,
    welcome: {
      title: "Aan de slag",
      intro: "Drie stappen om je huis op de zon te laten draaien. Elke verbruiker begint in simulatie: HomeSaldo legt uit wat hij zou doen, maar schakelt niets tot jij dat zegt.",
      steps: {
        sources: ["Energiebronnen", "Waar de zon, het net en de thuisbatterij gemeten worden.", "Instellingen"],
        appliances: ["Verbruikers", "Laat HomeSaldo ze zoeken, of voeg er zelf een toe.", "Verbruikers zoeken"],
        live: ["Live gaan", "Kijk een paar dagen naar de simulatie en zet dan een verbruiker live.", "Simulatie bekijken"],
      },
    },
    heatpumpHelp: "HomeSaldo verandert nooit de stand van de thermostaat: verwarmt hij, dan gaat hij op de zon iets warmer; koelt hij, dan iets koeler. Daarna gaat hij terug, ook na een herstart. Verandert iemand de thermostaat tussendoor, dan gaat dat voor.",
    hiddenNote: (n) => `${n} ${n === 1 ? "verbruiker is" : "verbruikers zijn"} hier verborgen; het oogje in de volgorde bij Verbruikers maakt ${n === 1 ? "hem" : "ze"} weer zichtbaar.`,
    up: "Hoger", down: "Lager",
    discover: "Ontdekken", discoverTitle: "Voorstellen", discovering: "HomeSaldo kijkt rond in je huis…",
    discoverHelp: "Apparaten die op de zon kunnen draaien, de grootste verbruikers eerst. Er wordt niets toegevoegd tot jij kiest, en nieuwe verbruikers beginnen in simulatie.",
    discoverNone: "Niets nieuws gevonden.", discoverShowIgnored: (n) => `${n} verborgen ${n === 1 ? "voorstel" : "voorstellen"} weer tonen`,
    addThis: "Toevoegen", never: "Nooit voorstellen",
    sharedUnit: "Deze delen een buitenunit en worden daarom één verbruiker met één vermogenssensor.",
    evFound: (solar) => `Laadpaal met een zonnestand (${solar}).`,
    discoverLine: (typ, share, kwh) => `meestal ${typ} kW · draait ${share}% van de tijd · ${kwh} kWh per dag`,
    above: { solar_power: (x) => `de zon meer dan ${x} kW levert`, grid_export: (x) => `er meer dan ${x} kW naar het net gaat` },
    aboveFor: {
      solar_power: (x, z) => `de zon ${z} min lang meer dan ${x} kW levert`,
      grid_export: (x, z) => `er ${z} min lang meer dan ${x} kW naar het net gaat`,
    },
    below: {
      solar_power: (y, z) => `de zon ${z} min lang minder dan ${y} kW levert`,
      grid_export: (y, z) => `er ${z} min lang minder dan ${y} kW naar het net gaat`,
    },
    rl: { when: "Wanneer", on: "Aan", off: "Uit", extra: "Extra", night: "Nacht", notify: "Melding", to: "Naar", morning: "Ochtend",
      start: "Start", latest: "Uiterlijk", manual: "Zelf",
      sunnyDay: "Zonnige dag", normalDay: "Gewone dag", everyNight: "Elke nacht", always: "Altijd", greyDay: "Dag zonder zon", sunUpTo: "Laden tot" },
    rules: {
      switch_load: (c, i, s) => [
        ["when", `tussen ${c.start} en ${c.end}`],
        ["on", `als ${s.above(i("on_above"))}`],
        ["off", `als ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "voor zonsopkomst alvast aan op wat er nog in de thuisbatterij zit, om ruimte te maken voor de zon"],
      ],
      climate_load: (c, i, s) => c.auto ? [
        ["when", `tussen ${c.start} en ${c.end}, als het binnen kouder is dan ${i("heat_limit")} °C of warmer dan ${i("cool_limit")} °C`],
        ["on", `verwarmen op ${i("heat_setpoint")} °C of koelen op ${i("cool_setpoint")} °C als ${s.above(i("on_above"))}`],
        c.buffer && ["extra", `${c.buffer} °C verder als ${s.above(i("buffer_above"))}`],
        ["off", `terug naar hoe ${c.units > 1 ? "ze stonden" : "hij stond"} als ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "voor zonsopkomst alvast aan op wat er nog in de thuisbatterij zit, om ruimte te maken voor de zon"],
      ] : [
        ["when", `tussen ${c.start} en ${c.end}` +
          (c.inside ? `, als het binnen ${c.heat ? "kouder" : "warmer"} is dan ${i("inside_limit")} °C` : "") +
          (c.outside ? (c.inside ? ` en buiten ${c.heat ? "kouder" : "warmer"} dan ${i("outside_limit")} °C`
            : `, als het buiten ${c.heat ? "kouder" : "warmer"} is dan ${i("outside_limit")} °C`) : "")],
        ["on", `${c.heat ? "verwarmen" : "koelen"} op ${i("setpoint")} °C als ${s.above(i("on_above"))}`],
        c.buffer && ["extra", `${c.buffer} °C ${c.heat ? "warmer" : "koeler"} als ${s.above(i("buffer_above"))}`],
        ["off", `terug naar hoe ${c.units > 1 ? "ze stonden" : "hij stond"} als ${s.below(i("off_below"), i("off_delay"))}`],
        c.night && ["night", "voor zonsopkomst alvast aan op wat er nog in de thuisbatterij zit, om ruimte te maken voor de zon"],
      ],
      heatpump_load: (c, i, s) => [
        ["when", `tussen ${c.start} en ${c.end}` +
          (c.hpMeasured ? `, alleen als de warmtepomp zelf draait (minstens ${i("hp_min_kw")} kW), zodat een ketel uit blijft` : "")],
        ["on", `thermostaat ${i("boost")} °C hoger (bij koelen: lager) als ${s.above(i("on_above"))}`],
        ["off", `terug naar waar hij stond als ${s.below(i("off_below"), i("off_delay"))}`],
      ],
      notify_load: (c, i, s) => c.remote ? [
        ["when", `tussen ${c.start} en ${c.end}` + (c.ready ? ", als je hem klaarzet (Remote Start op de machine)" : ", hooguit één keer per dag")],
        ["start", `als ${s.aboveFor(i("on_above"), i("steady_minutes"))}`],
        c.latest && ["latest", `om ${c.latest} toch, ook zonder zon`],
        ["manual", "kan altijd: op de machine, of met Nu starten. HomeSaldo stopt nooit een programma."],
        ["notify", `niet klaargezet? Dan één keer per dag "${c.name}: nu is een goed moment", bij dezelfde zon`],
        c.who && ["to", `meldingen (gestart, goed moment): ${c.who}`],
        c.morning && ["morning", `om ${c.morning} het beste moment van de dag`],
      ] : [
        ["when", `tussen ${c.start} en ${c.end}, één keer per dag, niet als hij al gedraaid heeft`],
        ["notify", `"${c.name}: nu is een goed moment" als ${s.aboveFor(i("on_above"), i("steady_minutes"))}`],
        c.who && ["to", c.who],
        c.morning && ["morning", `om ${c.morning} het beste moment van de dag`],
      ],
      ev_load: (c, i) => [
        { head: `${c.anyTime ? "De hele dag laden" : `'s Nachts laden (${c.start}–${c.end})`}, uit net of thuisbatterij. Tot hoever, hangt af van de ${c.anyTime ? "komende dag" : "dag die daarna komt"}:` },
        c.forecast && { icon: "sunny", key: "sunnyDay", v: `${i("sunny_night_level")} ${c.unit}`, tag: c.tag("sunny"),
          note: `als er meer dan ${i("sunny_kwh")} kWh zon verwacht wordt, en minstens één uur groen is` },
        { icon: "min", key: c.forecast || c.grey ? "normalDay" : c.anyTime ? "always" : "everyNight", v: `${i("min_level")} ${c.unit}`, tag: c.tag("normal"),
          note: c.grey ? "als minstens één uur groen is" : c.forecast ? "op andere dagen" : undefined },
        c.grey && { icon: "grey", key: "greyDay", v: `${i("grey_night_level")} ${c.unit}`, tag: c.tag("grey"),
          note: "als geen enkel uur groen is: de auto komt die dag niet aan zon toe" },
        { head: "Overdag op de zon:" },
        { icon: "max", key: "sunUpTo", v: `${i("solar_max")} ${c.unit}`, note: c.maxNote, live: true },
      ],
    },
  },
};

// Icon paths from Material Design Icons (Apache License 2.0), embedded so the diagram needs nothing else.
const FLOW_ICONS_BASE = {"sun": "M3.33 16H11V13H4L3.33 16M13 16H20.67L20 13H13V16M21.11 18H13V22H22L21.11 18M2 22H11V18H2.89L2 22M11 8H13V11H11V8M15.76 7.21L17.18 5.79L19.3 7.91L17.89 9.33L15.76 7.21M4.71 7.91L6.83 5.79L8.24 7.21L6.12 9.33L4.71 7.91M3 2H6V4H3V2M18 2H21V4H18V2M12 7C14.76 7 17 4.76 17 2H7C7 4.76 9.24 7 12 7Z", "grid": "M8.28,5.45L6.5,4.55L7.76,2H16.23L17.5,4.55L15.72,5.44L15,4H9L8.28,5.45M18.62,8H14.09L13.3,5H10.7L9.91,8H5.38L4.1,10.55L5.89,11.44L6.62,10H17.38L18.1,11.45L19.89,10.56L18.62,8M17.77,22H15.7L15.46,21.1L12,15.9L8.53,21.1L8.3,22H6.23L9.12,11H11.19L10.83,12.35L12,14.1L13.16,12.35L12.81,11H14.88L17.77,22M11.4,15L10.5,13.65L9.32,18.13L11.4,15M14.68,18.12L13.5,13.64L12.6,15L14.68,18.12Z", "home": "M5 20V12H2L12 3L22 12H19V20H5M12 5.69L7 10.19V18H17V10.19L12 5.69M11.5 18V14H9L12.5 7V11H15L11.5 18Z", "battery": "M16 20H8V6H16M16.67 4H15V2H9V4H7.33C6.6 4 6 4.6 6 5.33V20.67C6 21.4 6.6 22 7.33 22H16.67C17.41 22 18 21.41 18 20.67V5.33C18 4.6 17.4 4 16.67 4M15 16H9V19H15V16M15 7H9V10H15V7M15 11.5H9V14.5H15V11.5Z", "switch_load": "M7.5,10.5A1.5,1.5 0 0,1 9,12A1.5,1.5 0 0,1 7.5,13.5C6.66,13.5 6,12.83 6,12A1.5,1.5 0 0,1 7.5,10.5M16.5,10.5A1.5,1.5 0 0,1 18,12A1.5,1.5 0 0,1 16.5,13.5A1.5,1.5 0 0,1 15,12A1.5,1.5 0 0,1 16.5,10.5M4.22,2H19.78C21,2 22,3 22,4.22V19.78A2.22,2.22 0 0,1 19.78,22H4.22C3,22 2,21 2,19.78V4.22A2.22,2.22 0 0,1 4.22,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "climate_load": "M6.59,0.66C8.93,-1.15 11.47,1.06 12.04,4.5C12.47,4.5 12.89,4.62 13.27,4.84C13.79,4.24 14.25,3.42 14.07,2.5C13.65,0.35 16.06,-1.39 18.35,1.58C20.16,3.92 17.95,6.46 14.5,7.03C14.5,7.46 14.39,7.89 14.16,8.27C14.76,8.78 15.58,9.24 16.5,9.06C18.63,8.64 20.38,11.04 17.41,13.34C15.07,15.15 12.53,12.94 11.96,9.5C11.53,9.5 11.11,9.37 10.74,9.15C10.22,9.75 9.75,10.58 9.93,11.5C10.35,13.64 7.94,15.39 5.65,12.42C3.83,10.07 6.05,7.53 9.5,6.97C9.5,6.54 9.63,6.12 9.85,5.74C9.25,5.23 8.43,4.76 7.5,4.94C5.37,5.36 3.62,2.96 6.59,0.66M5,16H7A2,2 0 0,1 9,18V24H7V22H5V24H3V18A2,2 0 0,1 5,16M5,18V20H7V18H5M12.93,16H15L12.07,24H10L12.93,16M18,16H21V18H18V22H21V24H18A2,2 0 0,1 16,22V18A2,2 0 0,1 18,16Z", "ev_load": "M18.92 2C18.72 1.42 18.16 1 17.5 1H6.5C5.84 1 5.29 1.42 5.08 2L3 8V16C3 16.55 3.45 17 4 17H5C5.55 17 6 16.55 6 16V15H18V16C18 16.55 18.45 17 19 17H20C20.55 17 21 16.55 21 16V8L18.92 2M6.5 12C5.67 12 5 11.33 5 10.5S5.67 9 6.5 9 8 9.67 8 10.5 7.33 12 6.5 12M17.5 12C16.67 12 16 11.33 16 10.5S16.67 9 17.5 9 19 9.67 19 10.5 18.33 12 17.5 12M5 7L6.5 2.5H17.5L19 7H5M7 20H11V18L17 21H13V23L7 20Z", "boiler": "M8 2C6.89 2 6 2.89 6 4V16C6 17.11 6.89 18 8 18H9V20H6V22H9C10.11 22 11 21.11 11 20V18H13V20C13 21.11 13.89 22 15 22H18V20H15V18H16C17.11 18 18 17.11 18 16V4C18 2.89 17.11 2 16 2H8M12 4.97A2 2 0 0 1 14 6.97A2 2 0 0 1 12 8.97A2 2 0 0 1 10 6.97A2 2 0 0 1 12 4.97M10 14.5H14V16H10V14.5Z"};
const FLOW_ICONS = { ...FLOW_ICONS_BASE, heatpump_load: "M19 3H5C3.9 3 3 3.9 3 5V19C3 20.1 3.9 21 5 21H19C20.1 21 21 20.1 21 19V5C21 3.9 20.1 3 19 3M19 19H5V5H19V19M12 18C15.31 18 18 15.31 18 12S15.31 6 12 6 6 8.69 6 12 8.69 18 12 18M11.25 15.92C10.7 15.82 10.2 15.6 9.75 15.3L11.25 13.8V15.92M12.75 15.92V13.81L14.25 15.31C13.8 15.61 13.3 15.82 12.75 15.92M15.31 14.25L13.81 12.75H15.92C15.82 13.3 15.61 13.8 15.31 14.25M15.92 11.25H13.81L15.31 9.75C15.61 10.2 15.82 10.7 15.92 11.25M12.75 8.08C13.3 8.18 13.8 8.4 14.25 8.7L12.75 10.2V8.08M12 11C12.55 11 13 11.45 13 12S12.55 13 12 13 11 12.55 11 12 11.45 11 12 11M11.25 8.08V10.19L9.75 8.69C10.2 8.39 10.7 8.18 11.25 8.08M8.69 9.75L10.19 11.25H8.08C8.18 10.7 8.39 10.2 8.69 9.75M10.19 12.75L8.69 14.25C8.39 13.81 8.18 13.3 8.07 12.75H10.19Z", notify_load: "M14.83,11.17C16.39,12.73 16.39,15.27 14.83,16.83C13.27,18.39 10.73,18.39 9.17,16.83L14.83,11.17M6,2H18A2,2 0 0,1 20,4V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V4A2,2 0 0,1 6,2M7,4A1,1 0 0,0 6,5A1,1 0 0,0 7,6A1,1 0 0,0 8,5A1,1 0 0,0 7,4M10,4A1,1 0 0,0 9,5A1,1 0 0,0 10,6A1,1 0 0,0 11,5A1,1 0 0,0 10,4M12,8A6,6 0 0,0 6,14A6,6 0 0,0 12,20A6,6 0 0,0 18,14A6,6 0 0,0 12,8Z" };


const UI2 = {"dashboard": "M19,5V7H15V5H19M9,5V11H5V5H9M19,13V19H15V13H19M9,17V19H5V17H9M21,3H13V9H21V3M11,3H3V13H11V3M21,11H13V21H21V11M11,15H3V21H11V15Z", "appliances": "M16 7V3H14V7H10V3H8V7C7 7 6 8 6 9V14.5L9.5 18V21H14.5V18L18 14.5V9C18 8 17 7 16 7M16 13.67L13.09 16.59L12.67 17H11.33L10.92 16.59L8 13.67V9.09C8 9.06 8.06 9 8.09 9H15.92C15.95 9 16 9.06 16 9.09V13.67Z", "plan": "M4 2V8H2V2H4M2 22V16H4V22H2M5 12C5 13.11 4.11 14 3 14C1.9 14 1 13.11 1 12C1 10.9 1.9 10 3 10C4.11 10 5 10.9 5 12M16 4C20.42 4 24 7.58 24 12C24 16.42 20.42 20 16 20C12.4 20 9.36 17.62 8.35 14.35L6 12L8.35 9.65C9.36 6.38 12.4 4 16 4M16 6C12.69 6 10 8.69 10 12C10 15.31 12.69 18 16 18C19.31 18 22 15.31 22 12C22 8.69 19.31 6 16 6M15 13V8H16.5V12.2L19.5 14L18.68 15.26L15 13Z", "settings": "M8 13C6.14 13 4.59 14.28 4.14 16H2V18H4.14C4.59 19.72 6.14 21 8 21S11.41 19.72 11.86 18H22V16H11.86C11.41 14.28 9.86 13 8 13M8 19C6.9 19 6 18.1 6 17C6 15.9 6.9 15 8 15S10 15.9 10 17C10 18.1 9.1 19 8 19M19.86 6C19.41 4.28 17.86 3 16 3S12.59 4.28 12.14 6H2V8H12.14C12.59 9.72 14.14 11 16 11S19.41 9.72 19.86 8H22V6H19.86M16 9C14.9 9 14 8.1 14 7C14 5.9 14.9 5 16 5S18 5.9 18 7C18 8.1 17.1 9 16 9Z", "logbook": "M7,5H21V7H7V5M7,13V11H21V13H7M4,4.5A1.5,1.5 0 0,1 5.5,6A1.5,1.5 0 0,1 4,7.5A1.5,1.5 0 0,1 2.5,6A1.5,1.5 0 0,1 4,4.5M4,10.5A1.5,1.5 0 0,1 5.5,12A1.5,1.5 0 0,1 4,13.5A1.5,1.5 0 0,1 2.5,12A1.5,1.5 0 0,1 4,10.5M7,19V17H21V19H7M4,16.5A1.5,1.5 0 0,1 5.5,18A1.5,1.5 0 0,1 4,19.5A1.5,1.5 0 0,1 2.5,18A1.5,1.5 0 0,1 4,16.5Z", "warn": "M11,15H13V17H11V15M11,7H13V13H11V7M12,2C6.47,2 2,6.5 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20Z", "info": "M11,9H13V7H11M12,20C7.59,20 4,16.41 4,12C4,7.59 7.59,4 12,4C16.41,4 20,7.59 20,12C20,16.41 16.41,20 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M11,17H13V11H11V17Z", "ok": "M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M12 20C7.59 20 4 16.41 4 12S7.59 4 12 4 20 7.59 20 12 16.41 20 12 20M16.59 7.58L10 14.17L7.41 11.59L6 13L10 17L18 9L16.59 7.58Z", "solar": "M4,2H20A2,2 0 0,1 22,4V14A2,2 0 0,1 20,16H15V20H18V22H13V16H11V22H6V20H9V16H4A2,2 0 0,1 2,14V4A2,2 0 0,1 4,2M4,4V8H11V4H4M4,14H11V10H4V14M20,14V10H13V14H20M20,4H13V8H20V4Z", "battery": "M16 20H8V6H16M16.67 4H15V2H9V4H7.33C6.6 4 6 4.6 6 5.33V20.67C6 21.4 6.6 22 7.33 22H16.67C17.41 22 18 21.41 18 20.67V5.33C18 4.6 17.4 4 16.67 4M15 16H9V19H15V16M15 7H9V10H15V7M15 11.5H9V14.5H15V11.5Z", "bell": "M10,21H14A2,2 0 0,1 12,23A2,2 0 0,1 10,21M21,19V20H3V19L5,17V11C5,7.9 7.03,5.17 10,4.29C10,4.19 10,4.1 10,4A2,2 0 0,1 12,2A2,2 0 0,1 14,4C14,4.1 14,4.19 14,4.29C16.97,5.17 19,7.9 19,11V17L21,19M17,11A5,5 0 0,0 12,6A5,5 0 0,0 7,11V18H17V11M19.75,3.19L18.33,4.61C20.04,6.3 21,8.6 21,11H23C23,8.07 21.84,5.25 19.75,3.19M1,11H3C3,8.6 3.96,6.3 5.67,4.61L4.25,3.19C2.16,5.25 1,8.07 1,11Z", "night": "M17.75,4.09L15.22,6.03L16.13,9.09L13.5,7.28L10.87,9.09L11.78,6.03L9.25,4.09L12.44,4L13.5,1L14.56,4L17.75,4.09M21.25,11L19.61,12.25L20.2,14.23L18.5,13.06L16.8,14.23L17.39,12.25L15.75,11L17.81,10.95L18.5,9L19.19,10.95L21.25,11M18.97,15.95C19.8,15.87 20.69,17.05 20.16,17.8C19.84,18.25 19.5,18.67 19.08,19.07C15.17,23 8.84,23 4.94,19.07C1.03,15.17 1.03,8.83 4.94,4.93C5.34,4.53 5.76,4.17 6.21,3.85C6.96,3.32 8.14,4.21 8.06,5.04C7.79,7.9 8.75,10.87 10.95,13.06C13.14,15.26 16.1,16.22 18.97,15.95M17.33,17.97C14.5,17.81 11.7,16.64 9.53,14.5C7.36,12.31 6.2,9.5 6.04,6.68C3.23,9.82 3.34,14.64 6.35,17.66C9.37,20.67 14.19,20.78 17.33,17.97Z", "pause": "M13,16V8H15V16H13M9,16V8H11V16H9M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "exportI": "M17.86 18L18.9 19C17.5 20.2 14.94 21 12 21C7.59 21 4 19.21 4 17V7C4 4.79 7.58 3 12 3C14.95 3 17.5 3.8 18.9 5L17.86 6L17.5 6.4C16.65 5.77 14.78 5 12 5C8.13 5 6 6.5 6 7S8.13 9 12 9C13.37 9 14.5 8.81 15.42 8.54L16.38 9.5H13.5V10.92C13 10.97 12.5 11 12 11C9.61 11 7.47 10.47 6 9.64V12.45C7.3 13.4 9.58 14 12 14C12.5 14 13 13.97 13.5 13.92V14.5H16.38L15.38 15.5L15.5 15.61C14.41 15.86 13.24 16 12 16C9.72 16 7.61 15.55 6 14.77V17C6 17.5 8.13 19 12 19C14.78 19 16.65 18.23 17.5 17.61L17.86 18M18.92 7.08L17.5 8.5L20 11H15V13H20L17.5 15.5L18.92 16.92L23.84 12L18.92 7.08Z", "importI": "M8.84 12L3.92 16.92L2.5 15.5L5 13H0V11H5L2.5 8.5L3.92 7.08L8.84 12M12 3C8.59 3 5.68 4.07 4.53 5.57L5 6L6.03 7.07C6 7.05 6 7 6 7C6 6.5 8.13 5 12 5S18 6.5 18 7 15.87 9 12 9C9.38 9 7.58 8.31 6.68 7.72L9.8 10.84C10.5 10.94 11.24 11 12 11C14.39 11 16.53 10.47 18 9.64V12.45C16.7 13.4 14.42 14 12 14C11.04 14 10.1 13.9 9.24 13.73L7.59 15.37C8.91 15.77 10.41 16 12 16C14.28 16 16.39 15.55 18 14.77V17C18 17.5 15.87 19 12 19S6 17.5 6 17V16.96L5 18L4.54 18.43C5.69 19.93 8.6 21 12 21C16.41 21 20 19.21 20 17V7C20 4.79 16.42 3 12 3Z", "order": "M3,13H15V11H3M3,6V8H21V6M3,18H9V16H3V18Z", "lang": "M12.87,15.07L10.33,12.56L10.36,12.53C12.1,10.59 13.34,8.36 14.07,6H17V4H10V2H8V4H1V6H12.17C11.5,7.92 10.44,9.75 9,11.35C8.07,10.32 7.3,9.19 6.69,8H4.69C5.42,9.63 6.42,11.17 7.67,12.56L2.58,17.58L4,19L9,14L12.11,17.11L12.87,15.07M18.5,10H16.5L12,22H14L15.12,19H19.87L21,22H23L18.5,10M15.88,17L17.5,12.67L19.12,17H15.88Z", "status": "M6.27 17.05C6.72 17.58 7 18.25 7 19C7 20.66 5.66 22 4 22S1 20.66 1 19 2.34 16 4 16C4.18 16 4.36 16 4.53 16.05L7.6 10.69L5.86 9.7L9.95 8.58L11.07 12.67L9.33 11.68L6.27 17.05M20 16C18.7 16 17.6 16.84 17.18 18H11V16L8 19L11 22V20H17.18C17.6 21.16 18.7 22 20 22C21.66 22 23 20.66 23 19S21.66 16 20 16M12 8C12.18 8 12.36 8 12.53 7.95L15.6 13.31L13.86 14.3L17.95 15.42L19.07 11.33L17.33 12.32L14.27 6.95C14.72 6.42 15 5.75 15 5C15 3.34 13.66 2 12 2S9 3.34 9 5 10.34 8 12 8Z", "flows": "M22 5H4V2H2V22H22V20H4V9C8.09 9 10.13 11 12.29 13.21S17.09 18 22 18V16C17.91 16 15.87 14 13.71 11.79S8.91 7 4 7H22Z", "close": "M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z", "up": "M15,20H9V12H4.16L12,4.16L19.84,12H15V20Z", "down": "M9,4H15V12H19.84L12,19.84L4.16,12H9V4Z", "sim": "M5,19A1,1 0 0,0 6,20H18A1,1 0 0,0 19,19C19,18.79 18.93,18.59 18.82,18.43L13,8.35V4H11V8.35L5.18,18.43C5.07,18.59 5,18.79 5,19M6,22A3,3 0 0,1 3,19C3,18.4 3.18,17.84 3.5,17.37L9,7.81V6A1,1 0 0,1 8,5V4A2,2 0 0,1 10,2H14A2,2 0 0,1 16,4V5A1,1 0 0,1 15,6V7.81L20.5,17.37C20.82,17.84 21,18.4 21,19A3,3 0 0,1 18,22H6M13,16L14.34,14.66L16.27,18H7.73L10.39,13.39L13,16M12.5,12A0.5,0.5 0 0,1 13,12.5A0.5,0.5 0 0,1 12.5,13A0.5,0.5 0 0,1 12,12.5A0.5,0.5 0 0,1 12.5,12Z", "grid": "M8.28,5.45L6.5,4.55L7.76,2H16.23L17.5,4.55L15.72,5.44L15,4H9L8.28,5.45M18.62,8H14.09L13.3,5H10.7L9.91,8H5.38L4.1,10.55L5.89,11.44L6.62,10H17.38L18.1,11.45L19.89,10.56L18.62,8M17.77,22H15.7L15.46,21.1L12,15.9L8.53,21.1L8.3,22H6.23L9.12,11H11.19L10.83,12.35L12,14.1L13.16,12.35L12.81,11H14.88L17.77,22M11.4,15L10.5,13.65L9.32,18.13L11.4,15M14.68,18.12L13.5,13.64L12.6,15L14.68,18.12Z", "report": "M14 2H6C4.9 2 4 2.9 4 4V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V8L14 2M18 20H6V4H13V9H18V20M9 13V19H7V13H9M15 15V19H17V15H15M11 11V19H13V11H11Z", "magnify": "M9.5,3A6.5,6.5 0 0,1 16,9.5C16,11.11 15.41,12.59 14.44,13.73L14.71,14H15.5L20.5,19L19,20.5L14,15.5V14.71L13.73,14.44C12.59,15.41 11.11,16 9.5,16A6.5,6.5 0 0,1 3,9.5A6.5,6.5 0 0,1 9.5,3M9.5,5C7,5 5,7 5,9.5C5,12 7,14 9.5,14C12,14 14,12 14,9.5C14,7 12,5 9.5,5Z", "plus": "M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z", "logo": "M3.33 16H11V13H4L3.33 16M13 16H20.67L20 13H13V16M21.11 18H13V22H22L21.11 18M2 22H11V18H2.89L2 22M11 8H13V11H11V8M15.76 7.21L17.18 5.79L19.3 7.91L17.89 9.33L15.76 7.21M4.71 7.91L6.83 5.79L8.24 7.21L6.12 9.33L4.71 7.91M3 2H6V4H3V2M18 2H21V4H18V2M12 7C14.76 7 17 4.76 17 2H7C7 4.76 9.24 7 12 7Z"};
Object.assign(UI2, {"cash": "M5,6H23V18H5V6M14,9A3,3 0 0,1 17,12A3,3 0 0,1 14,15A3,3 0 0,1 11,12A3,3 0 0,1 14,9M9,8A2,2 0 0,1 7,10V14A2,2 0 0,1 9,16H19A2,2 0 0,1 21,14V10A2,2 0 0,1 19,8H9M1,10H3V20H19V22H1V10Z", "beach": "M15,18.54C17.13,18.21 19.5,18 22,18V22H5C5,21.35 8.2,19.86 13,18.9V12.4C12.16,12.65 11.45,13.21 11,13.95C10.39,12.93 9.27,12.25 8,12.25C6.73,12.25 5.61,12.93 5,13.95C5.03,10.37 8.5,7.43 13,7.04V7A1,1 0 0,1 14,6A1,1 0 0,1 15,7V7.04C19.5,7.43 22.96,10.37 23,13.95C22.39,12.93 21.27,12.25 20,12.25C18.73,12.25 17.61,12.93 17,13.95C16.55,13.21 15.84,12.65 15,12.39V18.54M7,2A5,5 0 0,1 2,7V2H7Z", "translate": "M12.87,15.07L10.33,12.56L10.36,12.53C12.1,10.59 13.34,8.36 14.07,6H17V4H10V2H8V4H1V6H12.17C11.5,7.92 10.44,9.75 9,11.35C8.07,10.32 7.3,9.19 6.69,8H4.69C5.42,9.63 6.42,11.17 7.67,12.56L2.58,17.58L4,19L9,14L12.11,17.11L12.87,15.07M18.5,10H16.5L12,22H14L15.12,19H19.87L21,22H23L18.5,10M15.88,17L17.5,12.67L19.12,17H15.88Z"});
Object.assign(UI2, {"clock": "M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z", "leaf": "M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,8 17,8 17,8Z", "cal": "M7,10H12V15H7M19,19H5V8H19M19,3H18V1H16V3H8V1H6V3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V5A2,2 0 0,0 19,3Z"});
Object.assign(UI2, {"flask": "M5,19A1,1 0 0,0 6,20H18A1,1 0 0,0 19,19C19,18.79 18.93,18.59 18.82,18.43L13,8.35V4H11V8.35L5.18,18.43C5.07,18.59 5,18.79 5,19M6,22A3,3 0 0,1 3,19C3,18.4 3.18,17.84 3.5,17.37L9,7.81V6A1,1 0 0,1 8,5V4A2,2 0 0,1 10,2H14A2,2 0 0,1 16,4V5A1,1 0 0,1 15,6V7.81L20.5,17.37C20.82,17.84 21,18.4 21,19A3,3 0 0,1 18,22H6M13,16L14.34,14.66L16.27,18H7.73L10.39,13.39L13,16M12.5,12A0.5,0.5 0 0,1 13,12.5A0.5,0.5 0 0,1 12.5,13A0.5,0.5 0 0,1 12,12.5A0.5,0.5 0 0,1 12.5,12Z", "chevron": "M7.41,8.58L12,13.17L16.59,8.58L18,10L12,16L6,10L7.41,8.58Z", "rocket": "M13.13 22.19L11.5 18.36C13.07 17.78 14.54 17 15.9 16.09L13.13 22.19M5.64 12.5L1.81 10.87L7.91 8.1C7 9.46 6.22 10.93 5.64 12.5M19.22 4C19.5 4 19.75 4 19.96 4.05C20.13 5.44 19.94 8.3 16.66 11.58C14.96 13.29 12.93 14.6 10.65 15.47L8.5 13.37C9.42 11.06 10.73 9.03 12.42 7.34C15.18 4.58 17.64 4 19.22 4M19.22 2C17.24 2 14.24 2.69 11 5.93C8.81 8.12 7.5 10.53 6.65 12.64C6.37 13.39 6.56 14.21 7.11 14.77L9.24 16.89C9.62 17.27 10.13 17.5 10.66 17.5C10.89 17.5 11.13 17.44 11.36 17.35C13.5 16.53 15.88 15.19 18.07 13C23.73 7.34 21.61 2.39 21.61 2.39S20.7 2 19.22 2M14.54 9.46C13.76 8.68 13.76 7.41 14.54 6.63S16.59 5.85 17.37 6.63C18.14 7.41 18.15 8.68 17.37 9.46C16.59 10.24 15.32 10.24 14.54 9.46M8.88 16.53L7.47 15.12L8.88 16.53M6.24 22L9.88 18.36C9.54 18.27 9.21 18.12 8.91 17.91L4.83 22H6.24M2 22H3.41L8.18 17.24L6.76 15.83L2 20.59V22M2 19.17L6.09 15.09C5.88 14.79 5.73 14.47 5.64 14.12L2 17.76V19.17Z", "send": "M4 6.03L11.5 9.25L4 8.25L4 6.03M11.5 14.75L4 17.97V15.75L11.5 14.75M2 3L2 10L17 12L2 14L2 21L23 12L2 3Z", "step": "M10,7H14V17H12V9H10V7M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "checkc": "M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M10 17L5 12L6.41 10.59L10 14.17L17.59 6.58L19 8L10 17Z", "circleo": "M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"});
// Material Design Icons: coffee.
UI2.coffee = "M2,21H20V19H2M20,8H18V5H20M20,3H4V13A4,4 0 0,0 8,17H14A4,4 0 0,0 18,13V10H20A2,2 0 0,0 22,8V5C22,3.89 21.1,3 20,3Z";
Object.assign(UI2, {"phone": "M17,19H7V5H17M17,1H7C5.89,1 5,1.89 5,3V21A2,2 0 0,0 7,23H17A2,2 0 0,0 19,21V3C19,1.89 18.1,1 17,1Z", "check": "M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z"});
Object.assign(UI2, {"eye": "M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9M12,17A5,5 0 0,1 7,12A5,5 0 0,1 12,7A5,5 0 0,1 17,12A5,5 0 0,1 12,17M12,4.5C7,4.5 2.73,7.61 1,12C2.73,16.39 7,19.5 12,19.5C17,19.5 21.27,16.39 23,12C21.27,7.61 17,4.5 12,4.5Z", "eyeOff": "M11.83,9L15,12.16C15,12.11 15,12.05 15,12A3,3 0 0,0 12,9C11.94,9 11.89,9 11.83,9M7.53,9.8L9.08,11.35C9.03,11.56 9,11.77 9,12A3,3 0 0,0 12,15C12.22,15 12.44,14.97 12.65,14.92L14.2,16.47C13.53,16.8 12.79,17 12,17A5,5 0 0,1 7,12C7,11.21 7.2,10.47 7.53,9.8M2,4.27L4.28,6.55L4.73,7C3.08,8.3 1.78,10 1,12C2.73,16.39 7,19.5 12,19.5C13.55,19.5 15.03,19.2 16.38,18.66L16.81,19.08L19.73,22L21,20.73L3.27,3M12,7A5,5 0 0,1 17,12C17,12.64 16.87,13.26 16.64,13.82L19.57,16.75C21.07,15.5 22.27,13.86 23,12C21.27,7.61 17,4.5 12,4.5C10.6,4.5 9.26,4.75 8,5.2L10.17,7.35C10.74,7.13 11.35,7 12,7Z", "drag": "M21 11H3V9H21V11M21 13H3V15H21V13Z", "cog": "M12,8A4,4 0 0,1 16,12A4,4 0 0,1 12,16A4,4 0 0,1 8,12A4,4 0 0,1 12,8M12,10A2,2 0 0,0 10,12A2,2 0 0,0 12,14A2,2 0 0,0 14,12A2,2 0 0,0 12,10M10,22C9.75,22 9.54,21.82 9.5,21.58L9.13,18.93C8.5,18.68 7.96,18.34 7.44,17.94L4.95,18.95C4.73,19.03 4.46,18.95 4.34,18.73L2.34,15.27C2.21,15.05 2.27,14.78 2.46,14.63L4.57,12.97L4.5,12L4.57,11L2.46,9.37C2.27,9.22 2.21,8.95 2.34,8.73L4.34,5.27C4.46,5.05 4.73,4.96 4.95,5.05L7.44,6.05C7.96,5.66 8.5,5.32 9.13,5.07L9.5,2.42C9.54,2.18 9.75,2 10,2H14C14.25,2 14.46,2.18 14.5,2.42L14.87,5.07C15.5,5.32 16.04,5.66 16.56,6.05L19.05,5.05C19.27,4.96 19.54,5.05 19.66,5.27L21.66,8.73C21.79,8.95 21.73,9.22 21.54,9.37L19.43,11L19.5,12L19.43,13L21.54,14.63C21.73,14.78 21.79,15.05 21.66,15.27L19.66,18.73C19.54,18.95 19.27,19.04 19.05,18.95L16.56,17.95C16.04,18.34 15.5,18.68 14.87,18.93L14.5,21.58C14.46,21.82 14.25,22 14,22H10M11.25,4L10.88,6.61C9.68,6.86 8.62,7.5 7.85,8.39L5.44,7.35L4.69,8.65L6.8,10.2C6.4,11.37 6.4,12.64 6.8,13.8L4.68,15.36L5.43,16.66L7.86,15.62C8.63,16.5 9.68,17.14 10.87,17.38L11.24,20H12.76L13.13,17.39C14.32,17.14 15.37,16.5 16.14,15.62L18.57,16.66L19.32,15.36L17.2,13.81C17.6,12.64 17.6,11.37 17.2,10.2L19.31,8.65L18.56,7.35L16.15,8.39C15.38,7.5 14.32,6.86 13.12,6.62L12.75,4H11.25Z", "open": "M14,3V5H17.59L7.76,14.83L9.17,16.24L19,6.41V10H21V3M19,19H5V5H12V3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V12H19V19Z"});
const svgIcon = (name, cls = "") => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${UI2[name] || ""}"/></svg>`;
const TAB_ICONS = { dashboard: "dashboard", appliances: "appliances", plan: "plan", settings: "settings", logbook: "logbook" };

// Today's use as a ring or as a bar.
const LOOK_ICONS = {
  ring: '<circle cx="12" cy="12" r="7" class="o"/>',
  bar: '<rect x="3" y="7" width="18" height="4" rx="1.6"/><rect x="3" y="13.5" width="11" height="4" rx="1.6"/>',
};
const LOOKS = Object.keys(LOOK_ICONS);
const COLOR_OF = { "s-sun": "var(--hs-sun)", "s-battin": "var(--hs-batt-in)", "s-battout": "var(--hs-batt-out)", "s-grid": "var(--hs-grid)", "s-export": "var(--hs-export)" };
const VIEW_ICONS = { flows: "M22 5H4V2H2V22H22V20H4V9C8.09 9 10.13 11 12.29 13.21S17.09 18 22 18V16C17.91 16 15.87 14 13.71 11.79S8.91 7 4 7H22Z", circles: "M15,4A8,8 0 0,1 23,12A8,8 0 0,1 15,20A8,8 0 0,1 7,12A8,8 0 0,1 15,4M15,18A6,6 0 0,0 21,12A6,6 0 0,0 15,6A6,6 0 0,0 9,12A6,6 0 0,0 15,18M3,12C3,14.61 4.67,16.83 7,17.65V19.74C3.55,18.85 1,15.73 1,12C1,8.27 3.55,5.15 7,4.26V6.35C4.67,7.17 3,9.39 3,12Z" };

// The colours of Home Assistant's energy dashboard (a theme can change them there), one meaning each:
// sun, power from the grid, power back to the grid, the battery charging and the battery delivering.
const COLORS = { sun: "var(--hs-sun)", grid: "var(--hs-grid)", export: "var(--hs-export)", battIn: "var(--hs-batt-in)",
  battOut: "var(--hs-batt-out)", on: "var(--hs-on)" };

// Mode icons as inline SVG (Material Design Icons), drawn at once without waiting for Home Assistant's icon loader.
const MODE_PATHS = {"auto": "M11,7H13A2,2 0 0,1 15,9V17H13V13H11V17H9V9A2,2 0 0,1 11,7M11,9V11H13V9H11M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2Z", "on": "M16.56,5.44L15.11,6.89C16.84,7.94 18,9.83 18,12A6,6 0 0,1 12,18A6,6 0 0,1 6,12C6,9.83 7.16,7.94 8.88,6.88L7.44,5.44C5.36,6.88 4,9.28 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12C20,9.28 18.64,6.88 16.56,5.44M13,3H11V13H13", "off": "M12,3A9,9 0 0,0 3,12A9,9 0 0,0 12,21A9,9 0 0,0 21,12A9,9 0 0,0 12,3M12,19A7,7 0 0,1 5,12A7,7 0 0,1 12,5A7,7 0 0,1 19,12A7,7 0 0,1 12,19Z", "leave": "M13,16V8H15V16H13M9,16V8H11V16H9M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "full": "M11 15H6L13 1V9H18L11 23V15Z", "solar": "M3.55 19.09L4.96 20.5L6.76 18.71L5.34 17.29M12 6C8.69 6 6 8.69 6 12S8.69 18 12 18 18 15.31 18 12C18 8.68 15.31 6 12 6M20 13H23V11H20M17.24 18.71L19.04 20.5L20.45 19.09L18.66 17.29M20.45 5L19.04 3.6L17.24 5.39L18.66 6.81M13 1H11V4H13M6.76 5.39L4.96 3.6L3.55 5L5.34 6.81L6.76 5.39M1 13H4V11H1M13 20H11V23H13", "none": "M12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4A8,8 0 0,1 20,12A8,8 0 0,1 12,20M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2Z"};
const modeIcon = (mode) => `<svg class="ic mi" viewBox="0 0 24 24" aria-hidden="true"><path d="${MODE_PATHS[mode] || MODE_PATHS.none}"/></svg>`;

const LEVEL_RULES = ["min_level", "sunny_night_level", "grey_night_level", "solar_max"];

const NOTIFY_DEFAULTS = {
  window_start: "09:00:00", window_end: "17:00:00", nominal_power_kw: 2, morning: true, morning_time: "08:30:00", run_hours: 2,
  notify_services: [],
};

// A car whose begin and end time are the same may charge from the grid at any time.
const wholeDay = (d) => !!d?.window_start && String(d.window_start).slice(0, 5) === String(d.window_end).slice(0, 5);
const EV_DEFAULTS = {
  window_start: "23:00:00", window_end: "07:00:00", revert: "unplug", nominal_power_kw: 11, level_unit: "%", level_max: 100,
};

const APPLIANCE_DEFAULTS = {
  window_start: "08:00:00", window_end: "20:00:00", min_on_minutes: 5, min_off_minutes: 5,
  nominal_power_kw: 0.4, revert: "midnight", hvac_mode: "cool", power_sensors: [],
};

// Who feeds whom right now, in kW. The sun feeds the house first, then the battery, then the grid.
// The ring, the flows and the opening sentence all use this one split, so their numbers agree.
const splitFlows = (hub) => {
  const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : 0);
  const S = Math.max(0, num(hub.solar_kw)), G = num(hub.grid_kw), B = hub.has_battery ? num(hub.battery_kw) : 0;
  const known = (hub.solar_kw !== null && hub.solar_kw !== undefined) || (hub.grid_kw !== null && hub.grid_kw !== undefined);
  const H = Math.max(0, known ? S + G - B : num(hub.house_kw));
  const bc = Math.max(0, B), bd = Math.max(0, -B);
  const sH = Math.min(S, H), sB = Math.min(S - sH, bc), sG = Math.max(0, S - sH - sB);
  const bH = Math.min(bd, Math.max(0, H - sH)), bG = Math.max(0, bd - bH);
  const gH = Math.max(0, H - sH - bH), gB = Math.max(0, bc - sB);
  return { S, G, B, H, sH, sB, sG, bH, bG, gH, gB, gi: Math.max(0, G), ge: Math.max(0, -G), bc, bd };
};

// A value in the tenths of a kW (or kWh) that the panel shows: rounded the same way as _fmt.
const tenths = (v) => Math.round(Number(Math.max(0, v || 0).toFixed(1)) * 10);

// Split a whole number of tenths over parts in proportion to their values (largest remainder),
// so the parts shown always add up to the total shown. With nothing to go by, the rest goes to the last part.
const shareTenths = (total, values) => {
  const sum = values.reduce((a, v) => a + Math.max(0, v), 0);
  if (total <= 0) return values.map(() => 0);
  if (sum <= 0) return values.map((_, i) => (i === values.length - 1 ? total : 0));
  const raw = values.map((v) => (Math.max(0, v) * total) / sum);
  const out = raw.map((v) => Math.floor(v));
  let left = total - out.reduce((a, v) => a + v, 0);
  raw.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => {
    if (left > 0) { out[i] += 1; left -= 1; }
  });
  return out;
};

// The split as the panel shows it, in tenths of a kW: the parts add up to the totals shown, sun to the house
// is one number everywhere, and the battery's share with the grid is what is left of its own number.
const shownSplit = (split) => {
  const hT = tenths(split.H), sT = tenths(split.S);
  const shT = Math.min(tenths(split.sH), hT, sT);
  const [bhT, ghT] = shareTenths(hT - shT, [split.bH, split.gH]);
  const [sbT, sgT] = shareTenths(sT - shT, [split.sB, split.sG]);
  const bcT = tenths(split.bc), bdT = tenths(split.bd);
  return { hT, sT, shT, bhT, ghT, sbT, sgT, bcT, bdT, gbT: Math.max(0, bcT - sbT), bgT: Math.max(0, bdT - bhT) };
};

const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

class HomeSaldoPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "dashboard";
    this._import = null;
    this._data = null;
    this._error = null;
    this._form = null;
    this._notice = null;
    this._view = "flows";
    this._look = "ring";
    try {
      this._view = window.localStorage.getItem("homesaldo.view") || "flows";
      this._look = String(window.localStorage.getItem("homesaldo.look") || "").startsWith("bar") ? "bar" : "ring";
    } catch {
      // No storage available: just use the defaults.
    }
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    // A light theme gets darker text colours, so yellow and green stay readable on white.
    this.toggleAttribute("light", hass.themes?.darkMode === false);
    if (first) {
      this._load();
      this._startPolling();
      this._loadPicker();
      this._loadPrefs();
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
    if (!this._onKey) {
      this._onKey = (ev) => {
        if (ev.key !== "Escape") return;
        if (this._modeMenu) {
          this._modeMenu = null;
          this._modeStep = null;
          this._render();
        } else if (this._form?.kind === "appliance" || this._dialog) this._closeDialog();
      };
      window.addEventListener("keydown", this._onKey);
      // A click anywhere else closes an open mode menu.
      if (!this._onClick) this.addEventListener("click", this._onClick = (ev) => {
        if (!this._modeMenu || ev.composedPath().some((n) => n.classList?.contains("modepick"))) return;
        this._modeMenu = null;
        this._modeStep = null;
        this._render();
      });
    }
    if (!this._resize && window.ResizeObserver) {
      // The flow diagram is drawn at the real width, so text stays readable on a phone.
      this._resize = new ResizeObserver(() => {
        const width = this.clientWidth;
        if (Math.abs(width - (this._width || 0)) < 40) return;
        this._width = width;
        if (this._data && !this._form && !this._busy()) this._render();
      });
      this._resize.observe(this);
    }
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = null;
    this._resize?.disconnect();
    this._resize = null;
    if (this._onKey) window.removeEventListener("keydown", this._onKey);
    this._onKey = null;
  }

  get _t() {
    // The server answers in HomeSaldo's chosen language, or on Automatic in this viewer's.
    const lang = this._data?.hub?.lang || this._hass?.language || "en";
    return lang.toLowerCase().startsWith("nl") ? TEXTS.nl : TEXTS.en;
  }
  /** An error from Home Assistant in the panel's own language; the technical detail only where it helps. */
  _errText(err) {
    const text = this._t.errors?.[err?.code];
    if (!text) return err?.message || String(err);
    return ["invalid", "invalid_data"].includes(err.code) && err.message ? `${text}: ${err.message}` : text;
  }


  /** Something did not work: say so at the top for a while. The page itself stays. */
  _warn(err) {
    const text = `⚠ ${this._errText(err)}`;
    this._notice = text;
    this._render();
    setTimeout(() => {
      if (this._notice !== text) return;
      this._notice = null;
      if (!this._form && !this._busy()) this._render();
    }, 10000);
  }

  get _isAdmin() {
    return !!this._hass?.user?.is_admin;
  }

  // Home Assistant's own entity picker (search by name, area or device), when the frontend has it.
  async _loadPicker() {
    try {
      if (!customElements.get("ha-entity-picker")) {
        const helpers = await window.loadCardHelpers?.();
        const card = helpers && (await helpers.createCardElement({ type: "entities", entities: [] }));
        await card?.constructor?.getConfigElement?.();
      }
      await Promise.race([customElements.whenDefined("ha-entity-picker"), new Promise((r) => setTimeout(r, 4000))]);
    } catch {
      // No picker: the plain field with suggestions keeps working.
    }
    if (customElements.get("ha-entity-picker")) {
      this._pickerReady = true;
      if (this._data) this._render();
    }
  }

  // Someone is typing or picking: leave the page alone.
  _busy() {
    const active = this.shadowRoot.activeElement;
    return !!active && (["INPUT", "SELECT", "HA-ENTITY-PICKER"].includes(active.tagName));
  }

  _startPolling() {
    if (!this._timer) this._timer = setInterval(() => this._load(), 5000);
  }

  async _load() {
    try {
      // On Automatic, HomeSaldo writes its sentences in the language of whoever looks.
      this._data = await this._hass.callWS({ type: "homesaldo/state", language: this._hass.language || "en" });
      this._error = null;
    } catch (err) {
      this._error = this._errText(err);
    }
    // Leave the page alone while someone is typing or filling in a form.
    if (this._form || this._dragging || this._busy()) return;
    this._render(true);
  }

  // What the house used without the appliances that measure themselves (a charging car, a heat pump).
  _restKw(p) {
    if (typeof p.h !== "number" || !Number.isFinite(p.h)) return null;
    const own = Object.values(p.a || {}).reduce((sum, kw) => sum + (Number(kw) || 0), 0);
    return Math.max(0, p.h - own);
  }

  _fmt(value, digits = 1) {
    if (value === null || value === undefined) return "–";
    const text = Number(value).toFixed(digits);
    return this._t === TEXTS.nl ? text.replace(".", ",") : text;
  }

  async _call(domain, service, data) {
    try {
      await this._hass.callService(domain, service, data);
    } catch (err) {
      this._warn(err);
    }
    setTimeout(() => this._load(), 400);
  }

  async _ws(message) {
    try {
      await this._hass.callWS(message);
      if (this._form?.kind === "appliance") this._endApplianceForm();
      else this._form = null;
      this._notice = this._t.saved;
      this._render();
      setTimeout(() => {
        this._notice = null;
        this._load();
      }, 2500);
    } catch (err) {
      this._notice = `⚠ ${this._errText(err)}`;
      this._render();
    }
  }

  // ---------- rendering ----------

  // fromPoll: a refresh every few seconds; then parts that did not change are left alone.
  _render(fromPoll = false) {
    const t = this._t;
    const tabs = Object.entries(t.tabs)
      .map(([key, label]) => `<button class="tab ${this._tab === key ? "active" : ""}" data-tab="${key}">${svgIcon(TAB_ICONS[key])}<span>${label}</span></button>`)
      .join("");
    let body;
    if (this._error) body = `<div class="card error">${esc(this._error)}</div>`;
    else if (!this._data) body = `<div class="card">…</div>`;
    else if (!this._data.configured) body = `<div class="card">${t.notConfigured}</div>`;
    else body = this[`_render_${this._tab}`]();
    const notice = this._notice ? `<div class="notice">${esc(this._notice)}</div>` : "";

    // The frame (styles, menu button) is made once; after that only the parts whose HTML
    // changed are replaced, so an open window or the menu button does not flicker every refresh.
    if (!this._frame) {
      this.shadowRoot.innerHTML = `<style>${STYLE}</style>
        <div class="toolbar"><ha-menu-button></ha-menu-button><div class="brandbox"></div>
          <a class="coffee" href="https://ko-fi.com/sanderlv" target="_blank" rel="noopener noreferrer"></a><nav class="tabs"></nav></div>
        <div class="content"></div><div class="overlaybox"></div>`;
      const q = (selector) => this.shadowRoot.querySelector(selector);
      this._frame = { brand: q(".brandbox"), coffee: q(".coffee"), tabs: q(".tabs"), content: q(".content"), overlay: q(".overlaybox") };
    }
    const put = (el, html) => {
      if (fromPoll && el._html === html) return false;
      el.innerHTML = html;
      el._html = html;
      return true;
    };
    const dlgScroll = this.shadowRoot.querySelector(".dlg-body")?.scrollTop || 0;
    const dlgKey = this._dlgKey;
    this._dlgShown = dlgKey;
    put(this._frame.brand, `<div class="brand"><div class="logo">${svgIcon("logo")}</div>
      <div><div class="title">HomeSaldo</div><div class="subtitle">${t.subtitle}</div></div></div>`);
    put(this._frame.tabs, tabs);
    put(this._frame.coffee, svgIcon("coffee"));
    this._frame.coffee.title = t.coffee;
    this._frame.coffee.setAttribute("aria-label", t.coffee);
    put(this._frame.content, `${notice}${body}`);
    if (put(this._frame.overlay, this._data && this._data.configured ? this._overlay() : "")) {
      const dlgBody = this.shadowRoot.querySelector(".dlg-body");
      if (dlgBody && dlgKey === this._dlgKey) dlgBody.scrollTop = dlgScroll;
    }
    if (!this._dlgKey) this._dlgShown = null;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    this._bind();
    this._hydratePickers();
  }

  // The fields drawn as placeholders get Home Assistant's picker; the same picker is kept between redraws.
  _hydratePickers() {
    if (!this._pickerReady) return;
    this._pickEls = this._pickEls || new Map();
    this.shadowRoot.querySelectorAll("[data-pick]").forEach((host) => {
      const field = host.dataset.pick;
      const key = `${host.closest(".overlaybox") ? "dlg" : "page"}:${field}`;
      let picker = this._pickEls.get(key);
      if (!picker) {
        picker = document.createElement("ha-entity-picker");
        picker.addEventListener("value-changed", (ev) => this._picked(field, ev.detail?.value || "", picker));
        this._pickEls.set(key, picker);
      }
      const filter = this._pickFilters?.[field];
      picker._multiple = host.dataset.multiple === "1";
      picker.hass = this._hass;
      picker.entityFilter = filter ? (st) => filter(st.entity_id, st) : undefined;
      picker.placeholder = this._t.pick;
      picker.value = picker._multiple ? "" : host.dataset.value || "";
      if (picker.parentNode !== host) host.replaceChildren(picker);
    });
  }

  _picked(field, value, picker) {
    if (picker._multiple) {
      if (!value) return;
      const data = this._formData();
      data[field] = [...(data[field] || []).filter((v) => v !== value), value];
      if (field === "target_entities" && this._form?.kind === "appliance" && !this._form.title) this._form.title = this._label(value);
      picker.value = "";
    } else {
      const current = (this._form ? this._form.data : this._sourcesDraft)?.[field] || "";
      if (value === current) return;
      this._setField(field, value);
    }
    this._render();
  }

  // An amount in the currency of Home Assistant, two decimals.
  _money(value) {
    const currency = this._data?.sources?.currency || this._hass?.config?.currency || "EUR";
    try {
      return new Intl.NumberFormat(this._t === TEXTS.nl ? "nl-NL" : "en-GB", { style: "currency", currency, minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(value);
    } catch {
      return `${currency} ${this._fmt(value, 2)}`;
    }
  }

  // How people know an entity: its name in Home Assistant; the entity id stays in the tooltip.
  _label(entityId) {
    return this._hass?.states?.[entityId]?.attributes?.friendly_name || entityId;
  }

  _stateText(entityId) {
    const st = this._hass?.states?.[entityId];
    if (!st || st.state === undefined) return "";
    const unit = st.attributes?.unit_of_measurement || "";
    const n = Number(st.state);
    // A price per kWh needs its cents; watts and percentages need no decimals.
    const digits = /\/\s*kWh$/i.test(unit) ? 2 : Math.abs(n) >= 100 || ["W", "Wh", "%"].includes(unit) ? 0 : 1;
    if (st.state !== "" && Number.isFinite(n)) return `${this._fmt(n, digits)}${unit ? ` ${unit}` : ""}`;
    if (st.state === "on" || st.state === "off") return this._t[st.state].toLowerCase();
    return this._hass.formatEntityState ? this._hass.formatEntityState(st) : String(st.state);
  }

  // An "i" that shows or hides the explanation of a card.
  _info(key) {
    const open = !!this._helpOpen?.has(key);
    return `<button class="infobtn ${open ? "on" : ""}" data-help="${esc(key)}" title="${esc(this._t.helpBtn)}" aria-label="${esc(this._t.helpBtn)}" aria-expanded="${open}">${svgIcon("info")}</button>`;
  }

  _helpText(key, html) {
    return this._helpOpen?.has(key) ? `<div class="help helpbox">${html}</div>` : "";
  }

  // The inner width of a card, so diagrams are drawn at their real size.
  _innerW() {
    const host = this.clientWidth || 900;
    const narrow = host < 700;
    return Math.min(host, 1760) - (narrow ? 20 : 32) - (narrow ? 28 : 36);
  }

  // The entity the appliance is about: what HomeSaldo switches, or what tells it the appliance runs.
  // The sensor behind a source in the flow views, to open in Home Assistant.
  _sourceEntity(kind) {
    const src = this._data.sources || {};
    if (kind === "sun") return (src.solar || [])[0] || "";
    if (kind === "grid") return src.grid || "";
    if (kind === "battery") return src.battery_soc || src.battery_power || "";
    return "";
  }

  _mainEntity(c) {
    const d = c.data || {};
    if (c.type === "ev_load") return d.charge_switch || d.mode_select || "";
    if (c.type === "notify_load") return d.busy_sensor || (d.power_sensors || [])[0] || "";
    return (c.config?.targets || []).filter(Boolean)[0] || "";
  }

  _moreInfo(entityId) {
    if (!entityId) return;
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }

  _ent(entityId) {
    return entityId ? `<button class="ent" data-more="${esc(entityId)}" title="${esc(entityId)}">${esc(this._label(entityId))}</button>` : "";
  }

  // Changing an appliance happens in a window on top of the page, so the page stays in view.
  _overlay() {
    const t = this._t;
    if (this._form?.kind === "appliance") {
      this._dlgKey = `form:${this._form.subentry_id || "new"}`;
      const title = this._form.subentry_id ? esc(this._form.title) : t.add;
      return this._dialogHtml(title, this._applianceForm(), "form");
    }
    const c = this._dialog && this._data.components.find((x) => x.id === this._dialog);
    if (!c) {
      this._dialog = null;
      this._dlgKey = null;
      return "";
    }
    this._dlgKey = `card:${c.id}`;
    return this._dialogHtml(`${esc(c.name)}${c.name.toLowerCase() === this._typeName(c).toLowerCase() ? "" : ` <span class="type">${esc(this._typeName(c))}</span>`}`, this._configCard(c), "card", this._manageFoot(c));
  }

  // Change and Remove sit at the bottom, away from the close button and the name; Remove asks first.
  _manageFoot(c) {
    const t = this._t;
    if (!this._isAdmin) return "";
    if (this._confirmRemove === c.id) return this._removeAsk(c);
    return `<button class="link danger" data-remove="${esc(c.id)}">${t.remove}</button><span class="grow"></span>
      <button class="primary" data-edit="${esc(c.id)}">${t.edit}</button>`;
  }

  _dialogHtml(title, body, kind, foot = "") {
    const enter = this._dlgKey !== this._dlgShown ? "enter" : "";
    return `<div class="backdrop ${enter}" data-backdrop="${kind}"><div class="dlg" role="dialog" aria-modal="true" aria-labelledby="hs-dlg-title">
      <div class="dlg-head"><div class="dlg-title" id="hs-dlg-title">${title}</div><span class="grow"></span>
        <button class="dlg-x" data-close aria-label="${esc(this._t.close)}" title="${esc(this._t.close)}">${svgIcon("close")}</button></div>
      <div class="dlg-body">${body}</div>${foot ? `<div class="dlg-foot">${foot}</div>` : ""}</div></div>`;
  }

  // "Remove Electric car? ..." with Cancel and Remove, instead of a browser pop-up.
  _removeAsk(c) {
    const t = this._t;
    return `<div class="removeask"><span>${esc(t.confirmRemove(c.name))}</span><span class="grow"></span>
      <button class="secondary" data-remove-cancel>${t.cancel}</button>
      <button class="dangerbtn" data-remove-yes="${esc(c.id)}">${t.remove}</button></div>`;
  }

  _closeDialog() {
    this._testMsg = null;
    this._confirmRemove = null;
    if (this._form?.kind === "appliance") this._endApplianceForm();
    else this._dialog = null;
    this._render();
  }

  // Back to what was there before the appliance form: the settings being edited, or nothing.
  _endApplianceForm() {
    this._form = this._pendingSources || null;
    this._pendingSources = null;
  }

  // What this Home Assistant user chose (rings or bars, flows or circles), kept by Home Assistant per user.
  async _loadPrefs() {
    try {
      const { value } = await this._hass.callWS({ type: "frontend/get_user_data", key: "homesaldo" });
      if (value && typeof value === "object") {
        if (value.look) this._look = String(value.look).startsWith("bar") ? "bar" : "ring";
        if (["flows", "circles"].includes(value.view)) this._view = value.view;
        this._render();
      }
    } catch {
      // Older Home Assistant or no user data: this browser's choice stays.
    }
  }

  _savePrefs() {
    try {
      window.localStorage.setItem("homesaldo.view", this._view);
      window.localStorage.setItem("homesaldo.look", this._look);
    } catch {
      // Not remembered in this browser.
    }
    this._hass?.callWS({ type: "frontend/set_user_data", key: "homesaldo", value: { look: this._look, view: this._view } })
      .catch(() => {});
  }

  _lookSwitch() {
    const t = this._t;
    return `<span class="segs">${LOOKS.map((look) => `<button class="seg icon ${this._look === look ? "active" : ""}" data-look="${look}"
      title="${esc(t.looks[look])}" aria-label="${esc(t.looks[look])}"><svg viewBox="0 0 24 24">${LOOK_ICONS[look]}</svg></button>`).join("")}</span>`;
  }

  // Icons with their numbers: only parts above zero, each in its colour. With words, each says what it is.
  _legendOf(g, unit, words = null) {
    const val = (n) => this._fmt(n / 10);
    const shown = g.parts.filter(([, v]) => v > 0);
    return `<div class="elg${words ? " words" : ""}">${shown.map(([key, v, label, cls, icon]) => `<span class="ei" style="--c:${COLOR_OF[cls]}" data-l="${esc(label)}"
      title="${esc(`${label} ${val(v)} ${unit}`)}" data-c="${g.prefix}-${key}=${val(v)}"><svg viewBox="0 0 24 24" aria-label="${esc(label)}"><path d="${FLOW_ICONS[icon]}"/></svg>${val(v)}${words ? `<small>${esc(words[key])}</small>` : ""}</span>`).join("")}</div>`;
  }

  _sect(icon, title, right = "") {
    return `<div class="sect">${svgIcon(icon)}<span>${esc(title)}</span><span class="grow"></span>${right}</div>`;
  }

  // "Room for the sun: from 03:42 ..." next to the label "Room for the sun" says it twice.
  _short(text) {
    const rest = String(text || "").replace(/^(night remainder|nachtrest|room for the sun|ruimte voor de zon)[:,]?\s*/i, "").replace(/\.$/, "");
    return rest ? rest[0].toUpperCase() + rest.slice(1) : "";
  }

  _signalTexts() {
    const t = this._t;
    const signal = this._data.hub.control_signal === "grid_export" ? "grid_export" : "solar_power";
    return { above: t.above[signal], aboveFor: t.aboveFor[signal], below: t.below[signal] };
  }

  // The rule of an appliance as short lines: a word on the left, then the line with its numbers.
  // A row is [key, html] or { key, v, note, icon, live }; { head } is a line across.
  _ruleList(rows) {
    const t = this._t;
    return `<div class="sentence rulelist">${rows.filter(Boolean).map((r) => {
      if (r.head) return `<div class="rl-head">${r.head}</div>`;
      const { key, v, note, icon, live, tag } = Array.isArray(r) ? { key: r[0], v: r[1] } : r;
      return `<div class="rl-k">${icon ? `<i class="knob-i ${icon}"></i>` : ""}${esc(t.rl[key] || key)}${tag ? `<span class="rl-tag" data-evtag="${tag.kind}"${tag.on ? "" : " hidden"}>${esc(tag.text)}</span>` : ""}</div>
        <div class="rl-v${note === undefined ? " wide" : ""}">${v}</div>${note === undefined ? ""
        : `<div class="rl-n"${live ? " data-evnote" : ""}>${note}</div>`}`;
    }).join("")}</div>`;
  }

  _modeRow(c) {
    const t = this._t;
    const names = this._modeNames(c);
    const row = `<div class="modes">${c.modes
      .map((mode) => {
        const active = c.mode === mode;
        const cls = active ? (mode === "auto" ? "mode active" : "mode active manual") : "mode";
        const long = (c.type === "ev_load" && t.evModesLong[mode]) || names[mode] || mode;
        return `<button class="${cls}" title="${esc(long)}" data-mode="${mode}" data-appliance="${esc(c.id)}">
          ${modeIcon(mode)}<span>${esc(names[mode] || mode)}</span></button>`;
      })
      .join("")}</div>`;
    const help = `<p class="help modehelp">${esc(this._modeHelp(c, c.mode))}${this._simManual(c) && !["auto", "leave"].includes(c.mode)
      ? ` ${esc(t.simManualNote)}` : ""}</p>`;
    if (c.mode === "auto") return row + help;
    // A manual mode: how long it stays, and a quick way to make it a while.
    const until = this._untilText(c);
    const line = until ? t.untilLine(names[c.mode] || c.mode, until) : t.untilNever(names[c.mode] || c.mode);
    return `${row}${help}<div class="untilrow"><span class="help">${esc(line)}</span>
      ${this._durations(c, c.mode).map(([label, minutes]) => `<button type="button" class="pchip" data-modefor="${esc(c.mode)}" data-appliance="${esc(c.id)}"
        data-minutes="${minutes || ""}">${esc(label)}</button>`).join("")}</div>`;
  }

  // "until 14:30", "until midnight", "until unplugged", or nothing (until you change it).
  _untilText(c) {
    const t = this._t;
    if (c.mode === "auto") return "";
    if (c.mode_until) {
      const until = new Date(c.mode_until);
      const hm = until.toLocaleTimeString(this._t === TEXTS.nl ? "nl-NL" : "en-GB", { hour: "2-digit", minute: "2-digit" });
      return until.toDateString() === new Date().toDateString() ? t.untilTime(hm) : t.untilTomorrow(hm);
    }
    const rule = c.revert || (c.type === "ev_load" ? "unplug" : "midnight");
    return rule === "midnight" ? t.untilMidnight : rule === "unplug" ? t.untilUnplug : "";
  }

  // The choices for how long a manual mode lasts: an hour, three hours, or the appliance's own rule.
  _durations(c) {
    const t = this._t;
    const rule = c.revert || (c.type === "ev_load" ? "unplug" : "midnight");
    return [[t.oneHour, 60], [t.threeHours, 180], [rule === "midnight" ? t.keepMidnight : rule === "unplug" ? t.keepUnplug : t.keepNever, 0]];
  }

  async _setMode(id, mode, minutes) {
    const c = this._data.components.find((x) => x.id === id);
    if (c) {
      // Show it at once; the next refresh brings the real state.
      c.mode = mode;
      c.mode_until = minutes && mode !== "auto" ? new Date(Date.now() + minutes * 60000).toISOString() : null;
    }
    this._modeMenu = null;
    this._modeStep = null;
    this._render();
    try {
      await this._hass.callWS({ type: "homesaldo/appliance/mode", subentry_id: id, mode, ...(minutes ? { minutes } : {}) });
    } catch (err) {
      this._warn(err);
    }
    await this._load();
  }

  // No notifications for this appliance now: HomeSaldo is off, it is left alone on holiday, or set to no notifications.
  _quiet(c) {
    const hub = this._data.hub;
    return !!hub.paused || (!!hub.holiday && !c.data.holiday_keep) || c.mode === "off";
  }

  // In simulation a manual mode switches nothing either: say so where it is chosen.
  _simManual(c) {
    return !!c.simulation && c.modes.some((mode) => !["auto", "leave"].includes(mode)) && c.type !== "notify_load";
  }

  _modeHelp(c, mode) {
    const t = this._t;
    const help = c.type === "ev_load" ? (wholeDay(c.config) ? { ...t.evModeHelp, ...t.evAnyHelp } : t.evModeHelp) : c.notify?.remote ? t.remoteModeHelp : c.type === "notify_load" ? t.notifyModeHelp : t.modeHelp;
    return help[mode] || "";
  }

  // One word for a washer or dryer: running, ready to start, ran today, waiting for sun.
  _notifyWord(c, idleOnly = false) {
    const t = this._t;
    const n = c.notify;
    const quiet = this._quiet(c);
    if (n.busy && !idleOnly) return t.notifyState.running;
    if (n.remote) {
      if (quiet) return t.remoteModes.off;
      if (n.ready) return t.remoteState.ready;
      return n.ran_today ? t.notifyState.ranToday : n.ready === false ? t.remoteState.notReady : t.notifyState.waiting;
    }
    return n.ran_today ? t.notifyState.ranToday : quiet ? t.notifyModes.off : n.sent_live ? t.notifyState.sent : t.notifyState.waiting;
  }

  // The type as shown: a notification appliance with a start button is "Remote start".
  _typeName(c) {
    const t = this._t;
    return c.type === "notify_load" && (c.notify?.remote || c.data?.start_entity) ? t.remoteType : t.types[c.type] || c.type;
  }

  _modeNames(c) {
    const t = this._t;
    return c.type === "ev_load" ? t.evModes : c.notify?.remote ? t.remoteModes : c.type === "notify_load" ? t.notifyModes : t.modes;
  }

  // The real state of a device: in simulation the panel gets what HomeSaldo pretends as "on", and the real one apart.
  // An air conditioner can also run without HomeSaldo.
  _realOn(c) {
    return c.on_real !== null && c.on_real !== undefined ? c.on_real : c.on_simulated ? null : c.on;
  }

  // What it really does, in a word, and what HomeSaldo says about it when that differs.
  _stateNow(c) {
    const t = this._t;
    const real = this._realOn(c);
    const hp = c.type === "heatpump_load";
    const word = real === null ? t.unavailable : hp ? t.hpState[real ? "on" : "off"] : real ? t.on : t.off;
    const says = c.on === null || real === c.on ? ""
      : c.on_simulated ? t.simSays[!c.on ? "off" : hp ? "up" : "on"] : real ? t.notByUs : "";
    return { real, word, says };
  }

  _applianceCard(c) {
    const t = this._t;
    const hub = this._data.hub;
    // Always what it really does, also in simulation; under it what HomeSaldo would do when that differs.
    const plain = !c.ev && !c.notify;
    const { real, word, says } = this._stateNow(c);
    let state = plain ? word : "";
    const quiet = this._quiet(c);
    if (c.notify) state = this._notifyWord(c);
    if (c.ev) {
      state = c.ev.plugged === false ? t.ev.unplugged
        : c.on ? t.ev.charging(c.power_kw ? `${this._fmt(c.power_kw)} kW` : "") : t.ev.notCharging;
    }
    const main = this._mainEntity(c);
    const reason = this._tileReason(c, state) || (hub.warming_up && !c.reason ? t.warmup : "");
    // The tile stays calm: the state, a short reason and one mode button. The rest is in the window.
    return `<div class="card comp tile ${c.simulation ? "simulated" : ""} ${c.mode !== "auto" ? "override" : ""}" data-card="${esc(c.id)}" data-goto="${esc(c.id)}">
      <div class="comp-head">${this._typeIcon(c)}<span class="name">${esc(c.name)}</span>
        ${c.simulation ? this._simPill() : ""}
        <button class="cfg" data-goto="${esc(c.id)}" title="${esc(t.configure)}" aria-label="${esc(t.configure)}">${svgIcon("cog")}</button></div>
      <div class="state ${(plain ? real : c.on) ? "on" : ""} ${main ? "more" : ""}" ${main ? `data-more="${esc(main)}" title="${esc(t.openEntity)}"` : ""}>${esc(state)}</div>
      ${plain && says ? `<div class="says">${esc(says)}</div>` : ""}
      ${reason ? `<div class="reason clamp" title="${esc(c.reason || "")}">${esc(reason)}</div>` : ""}
      ${c.notify?.window && !quiet ? `<div class="help">${esc(t.windowToday(c.notify.window))}</div>` : ""}
      ${c.ev ? this._evBar(c, true, this._evDay(c, Number(c.ev.min_kw) || 1.4)?.kind) : ""}
      ${this._modePick(c)}
    </div>`;
  }

  // The kind of appliance as a small icon; its word is in the tooltip.
  _typeIcon(c) {
    return `<svg class="ic type" viewBox="0 0 24 24" role="img" aria-label="${esc(this._typeName(c))}"><title>${esc(this._typeName(c))}</title><path d="${FLOW_ICONS[c.type] || FLOW_ICONS.switch_load}"/></svg>`;
  }

  // The reason without who goes first: next to it the checklist or the order already says so.
  _reason(c) {
    return c.note ? String(c.reason || "").replace(c.note, "") : c.reason || "";
  }

  // On a tile only what is not on it yet: "Off" with "Off: sun at 0.8 kW, ..." says off twice, and so does
  // "Simulation, would turn on." next to the label Simulation.
  _tileReason(c, state) {
    const plain = (x) => x.toLowerCase().replace(/[.\s]+$/, "");
    const text = this._reason(c).replace(/^(Simulation, would|Simulatie, zou) [^.]+\.\s*/, "").replace(/^(On|Off|Aan|Uit): /, "");
    return plain(text) === plain(state) ? "" : text ? text[0].toUpperCase() + text.slice(1) : "";
  }

  // "Simulation" as a label with the flask, instead of a dashed border.
  _simPill() {
    const t = this._t;
    return `<span class="simpill" title="${esc(t.simTitle)}">${svgIcon("flask")}${esc(t.simulation)}</span>`;
  }

  // One button with the current mode; it opens a short list of the others.
  _modePick(c) {
    const t = this._t;
    if (!c.entities.mode) return "";
    const names = this._modeNames(c);
    const name = (mode) => (c.type === "ev_load" && t.evModesLong[mode]) || names[mode] || mode;
    const open = this._modeMenu === c.id;
    const step = open ? this._modeStep : null;
    // Step 1: the modes. Step 2 (after a manual mode): for how long.
    const items = step
      ? `<div class="mhead">${modeIcon(step)}<span>${esc(name(step))}: ${esc(t.howLong)}</span></div>${this._durations(c)
        .map(([label, minutes]) => `<button class="mitem" data-modefor="${esc(step)}" data-appliance="${esc(c.id)}" data-minutes="${minutes || ""}">
          ${svgIcon("clock")}<span>${esc(label)}</span></button>`).join("")}`
      : c.modes.map((mode) => `<button class="mitem ${c.mode === mode ? "active" : ""}" data-mode="${mode}" data-appliance="${esc(c.id)}" ${c.notify?.remote ? "" : `data-step="1"`}>
        ${modeIcon(mode)}<span class="mtext"><span>${esc(name(mode))}</span><span class="mdesc">${esc(this._modeHelp(c, mode))}</span></span></button>`).join("")
        + (this._simManual(c) ? `<div class="mnote">${svgIcon("flask")}<span>${esc(t.simManualNote)}</span></div>` : "");
    const until = this._untilText(c);
    return `<div class="modepick">
      <button class="mode active ${c.mode !== "auto" ? "manual" : ""}" data-modemenu="${esc(c.id)}" aria-expanded="${open}" title="${esc(t.changeMode)}">
        ${modeIcon(c.mode)}<span>${esc(names[c.mode] || c.mode)}${until ? ` · ${esc(until)}` : ""}</span>${svgIcon("chevron")}</button>
      ${open ? `<div class="menu" role="menu">${items}</div>` : ""}</div>`;
  }

  // The coming day for the car at a given "charges on sun from": how many green hours, and which day it is.
  // The same test as HomeSaldo itself makes (ev_sun_day in runtime.py), so the slider can show it live.
  _evDay(c, start) {
    const sd = c.ev?.sun_day;
    if (!sd || !(sd.hours || []).length) return null;
    const green = sd.hours.filter(([, kw, batt]) => kw - sd.base - batt >= start).length;
    const r = c.rules;
    const f = c.ev.forecast_kwh;
    const sunny = f !== null && f !== undefined && Number(f) >= Number(r.sunny_kwh) && green > 0;
    const grey = !sunny && green === 0 && !!c.entities.rules.grey_night_level && Number(r.grey_night_level) > Number(r.min_level);
    return { green, kind: sunny ? "sunny" : grey ? "grey" : "normal" };
  }

  _evLevelKey(kind) {
    return kind === "sunny" ? "sunny_night_level" : kind === "grey" ? "grey_night_level" : "min_level";
  }

  // The coming day as a picture: per hour the sun, stacked as house, home battery first, and what is left.
  _evSunSvg(sd, start) {
    const hours = sd.hours;
    let a = hours.findIndex(([, kw]) => kw > 0.05);
    let b = hours.length - 1 - [...hours].reverse().findIndex(([, kw]) => kw > 0.05);
    if (a < 0) { a = 0; b = hours.length - 1; }
    const rows = hours.slice(Math.max(0, a - 1), Math.min(hours.length, b + 2));
    const base = Number(sd.base) || 0;
    const top = Math.max(2, Math.ceil(Math.max(...rows.map(([, kw, batt]) => Math.max(kw, base + batt + start))) + 0.2));
    // A phone gets a narrower drawing, so the letters stay readable.
    const phone = window.matchMedia?.("(max-width: 600px)").matches;
    const W = phone ? 330 : 600, H = phone ? 130 : 150, X0 = 40, Y0 = 8;
    const w = (W - X0) / rows.length;
    const y = (v) => Y0 + H - (Math.max(0, Math.min(top, v)) / top) * H;
    let o = "";
    const step = top > 6 ? 2 : 1;
    for (let v = 0; v <= top; v += step) {
      const label = v + step > top ? `${v} kW` : `${v}`;
      o += `<line class="ev-gl" x1="${X0}" x2="${W}" y1="${y(v)}" y2="${y(v)}"/><text class="ev-ax" x="${X0 - 6}" y="${y(v) + 4}" text-anchor="end">${label}</text>`;
    }
    const line = [];
    rows.forEach(([hm, kw, batt], i) => {
      const x = X0 + i * w + 3, bw = Math.max(2, w - 6);
      const house = Math.min(kw, base), mine = Math.min(kw, base + batt);
      const green = kw - base - batt >= start;
      if (kw > house) o += `<rect class="${green ? "ev-green" : "ev-sun"}" x="${x}" y="${y(kw)}" width="${bw}" height="${y(mine) - y(kw)}" rx="2"/>`;
      if (mine > house) o += `<rect class="ev-batt" x="${x}" y="${y(mine)}" width="${bw}" height="${y(house) - y(mine)}"/>`;
      if (house > 0) o += `<rect class="ev-house" x="${x}" y="${y(house)}" width="${bw}" height="${y(0) - y(house)}"/>`;
      line.push(`${X0 + i * w},${y(base + batt + start)}`, `${X0 + (i + 1) * w},${y(base + batt + start)}`);
      if (i % (phone ? 3 : 2) === 0) o += `<text class="ev-ax" x="${X0 + i * w + w / 2}" y="${Y0 + H + 15}" text-anchor="middle">${esc(hm)}</text>`;
    });
    o += `<polyline class="ev-line" points="${line.join(" ")}"/>`;
    return `<svg class="ev-sun-svg" viewBox="0 0 ${W} ${Y0 + H + 20}" aria-hidden="true">${o}</svg>`;
  }

  // Under the bar: the coming day, the slider for "charges on sun from", and what that means tonight.
  _evSunBox(c, evDay, start = Number(c.ev?.min_kw) || 1.4) {
    const t = this._t;
    const e = t.evp;
    const sd = c.ev?.sun_day;
    if (!sd || !evDay) return c.data.forecast_today || c.data.forecast_tomorrow ? `<p class="help">${esc(e.noHours)}</p>` : "";
    const unit = c.ev.unit || "%";
    const level = Number(c.rules[this._evLevelKey(evDay.kind)]);
    const kwh = this._fmt(c.ev.forecast_kwh ?? sd.sun_kwh);
    const name = t.rl[evDay.kind === "sunny" ? "sunnyDay" : evDay.kind === "grey" ? "greyDay" : "normalDay"];
    const has = c.ev.level !== null && c.ev.level !== undefined && Number(c.ev.level) >= level;
    const bat = sd.battery;
    const admin = this._isAdmin;
    return `<div class="evsun" data-evsun="${esc(c.id)}">
      <div class="evsun-head"><b>${esc(e.day[sd.day])}</b></div>
      <p class="evsun-verdict">${esc(e.verdict(name, e.green(evDay.green), kwh, this._fmt(level, 0), unit, wholeDay(c.config)))}${has ? esc(e.hasEnough(this._fmt(Number(c.ev.level), 0), unit, wholeDay(c.config))) : ""}</p>
      ${this._evSunSvg(sd, start)}
      <div class="evsun-leg">
        <span><i class="sw ev-sun"></i>${esc(e.legSun)}</span><span><i class="sw ev-green"></i>${esc(e.legGreen)}</span>
        ${bat && bat.need_kwh > 0 ? `<span><i class="sw ev-batt"></i>${esc(e.legBatt(bat.first_soc))}</span>` : ""}
        <span><i class="sw ev-house"></i>${esc(e.legHouse)}</span><span><i class="sw ev-line"></i>${esc(e.legLine)}</span>
      </div>
      <div class="evsun-start">
        <label for="evstart-${esc(c.id)}">${esc(e.start)}</label>
        <input type="range" id="evstart-${esc(c.id)}" min="1" max="7.4" step="0.1" value="${start}" data-ev-start="${esc(c.id)}" ${admin ? "" : "disabled"}>
        <b data-ev-startv>${this._fmt(start)} kW</b>${c.ev.min_kw_own ? "" : `<span class="help">(${esc(e.learned)})</span>`}
        ${admin ? `<button class="link" data-ev-preset="1.4" data-ev-id="${esc(c.id)}">${esc(e.phase1)} ${this._fmt(1.4)}</button>
        <button class="link" data-ev-preset="4.2" data-ev-id="${esc(c.id)}">${esc(e.phase3)} ${this._fmt(4.2)}</button>` : ""}
      </div>
      ${bat && Number(bat.need_kwh) > 0 ? `<p class="help">${esc(e.battery(bat.soc, this._fmt(Number(bat.need_kwh)), bat.first_soc, sd.day))}</p>` : ""}
    </div>`;
  }

  _evStartSave(id, value) {
    const c = this._data.components.find((x) => x.id === id);
    if (!c || !c.ev || !Number.isFinite(value)) return;
    const kw = Math.round(value * 10) / 10;
    c.ev = { ...c.ev, min_kw: kw, min_kw_own: true };
    this._patchAppliance(id, { solar_min_kw: kw });
  }

  // The slider moves: redraw the coming day, the tag behind the day and the bar, without saving yet.
  _evStartLive(el) {
    const c = this._data.components.find((x) => x.id === el.dataset.evStart);
    const card = el.closest("[data-card-cfg]");
    if (!c || !card) return;
    const start = Number(el.value);
    const day = this._evDay(c, start);
    if (!day) return;
    const box = card.querySelector("[data-evsun]");
    const fresh = document.createElement("div");
    fresh.innerHTML = this._evSunBox(c, day, start);
    const next = fresh.firstElementChild;
    // Keep the slider itself, so dragging goes on.
    box.querySelector("svg").replaceWith(next.querySelector("svg"));
    box.querySelector(".evsun-verdict").replaceWith(next.querySelector(".evsun-verdict"));
    box.querySelector("[data-ev-startv]").textContent = `${this._fmt(start)} kW`;
    card.querySelectorAll("[data-evtag]").forEach((tag) => (tag.hidden = tag.dataset.evtag !== day.kind));
    const bar = card.querySelector(".evbar");
    if (bar) {
      bar.dataset.active = this._evLevelKey(day.kind);
      const input = bar.querySelector("input[data-level-rule]");
      if (input) this._evDrag(input);
    }
  }

  // One bar from empty to full: night charging up to the level of the coming day, the sun up to its limit.
  _evBar(c, compact = false, kind = null) {
    const t = this._t;
    const ev = c.ev;
    const max = Number(ev.max) || 100;
    const unit = ev.unit || "%";
    const step = max > 150 ? 5 : 1;
    const pct = (v) => Math.max(0, Math.min(100, (Number(v) / max) * 100));
    const r = c.rules;
    const hasForecast = !!(c.data.forecast_today || c.data.forecast_tomorrow);
    const level = ev.level;
    const range = (key, cls) => c.entities.rules[key]
      ? `<input type="range" class="r ${cls}" min="0" max="${max}" step="${step}" value="${Number(r[key])}"
          data-level-rule="${key}" data-entity="${esc(c.entities.rules[key])}" data-card-ev="${esc(c.id)}" aria-label="${esc(key)}">` : "";
    // At night it charges up to the level of the coming day (sunny, normal or without sun).
    const active = this._evLevelKey(kind);
    const night = Number(r[active] ?? r.min_level);
    // Under the bar the name of each dot, in two rows so close dots stay readable.
    const keys = [hasForecast && "sunny_night_level", "min_level", c.entities.rules.grey_night_level && "grey_night_level", "solar_max"]
      .filter((k) => k && c.entities.rules[k]);
    const names = { sunny_night_level: "sunnyDay", min_level: hasForecast || keys.includes("grey_night_level") ? "normalDay" : wholeDay(c.config) ? "always" : "everyNight",
      grey_night_level: "greyDay", solar_max: "sunUpTo" };
    const tags = compact ? "" : `<div class="tags">${[...keys].sort((a, b) => Number(r[a]) - Number(r[b])).map((k, i) =>
      `<span class="tag ${i % 2 ? "r2" : ""} ${k === active ? "on" : ""}" data-evbartag="${k}" data-name="${esc(t.rl[names[k]])}"
        style="left:${pct(r[k])}%;--shift:${pct(r[k]) > 85 ? 85 : pct(r[k]) < 15 ? 15 : 50}%">${esc(t.rl[names[k]])} ${Math.round(Number(r[k]))} ${esc(unit)}</span>`).join("")}</div>`;
    return `<div class="evbar" data-ev="${esc(c.id)}" data-max="${max}" data-unit="${esc(unit)}" data-active="${active}">
      <div class="track">
        <div class="zone night" style="width:${pct(night)}%"></div>
        <div class="zone sun" style="left:${pct(night)}%;width:${Math.max(0, pct(r.solar_max) - pct(night))}%"></div>
        <div class="zone stop" style="left:${pct(r.solar_max)}%;right:0"></div>
        ${level !== null && level !== undefined ? `<div class="car ${ev.plugged === false ? "away" : ""}" style="left:${pct(level)}%;--shift:${pct(level) > 85 ? 85 : pct(level) < 15 ? 15 : 50}%">
          <svg viewBox="0 0 24 24"><path d="${FLOW_ICONS.ev_load}"/></svg><span>${Math.round(level)} ${esc(unit)}</span></div>` : ""}
        ${compact ? "" : `${range("min_level", "min")}${hasForecast ? range("sunny_night_level", "sunny") : ""}${range("grey_night_level", "grey")}${range("solar_max", "max")}`}
      </div>
      ${tags}
      ${compact ? "" : `<p class="help evbar-hint">${esc(t.evp.drag)}</p>`}
    </div>`;
  }

  _render_dashboard() {
    const t = this._t;
    const hub = this._data.hub;
    const comps = this._data.components;
    const manual = comps.filter((c) => c.mode !== "auto");

    // Own power now, from the same split as the flows. Counted in the tenths of a kW that the panel shows,
    // so the parts add up to the totals shown and the middle can be checked by hand.
    const split = splitFlows(hub);
    const { S, B, H } = split;
    const split10 = shownSplit(split);
    const { hT, sT, shT, bhT, ghT, sbT, sgT } = split10;
    const fr = t.flowRing;
    const kw = (n) => this._fmt(n / 10);
    const today = this._data.energy?.today;
    const soc = hub.battery_soc;
    const row = (label, value, cls = "") => `<div class="st-row"><span>${esc(label)}</span><b class="${cls}">${value}</b></div>`;
    const onOff = this._switch(!hub.paused, "data-active", hub.paused ? "on" : "off", hub.paused ? t.resume : t.pause, !hub.active_entity);
    // What the sun gives and who goes next is the sentence at the top; what each one uses is in the flows below.
    const battery = hub.has_battery && soc !== null && soc !== undefined
      ? this._moreWrap(`${this._fmt(soc, 0)}% · ${B > 0.03
        ? `<span data-c="batt-charge=${kw(split10.bcT)}">${t.charging} ${kw(split10.bcT)} kW</span><span data-c="batt-charge-sun=${kw(sbT)}"></span>${split10.gbT > 0 && hub.measured !== false
          ? `<span data-c="batt-charge-grid=${kw(split10.gbT)}">, ${esc(t.st.fromGrid(kw(split10.gbT)))}</span>` : ""}`
        : B < -0.03
          ? `<span data-c="batt-discharge=${kw(split10.bdT)}">${t.discharging} ${kw(split10.bdT)} kW</span><span data-c="batt-discharge-house=${kw(bhT)}"></span>${split10.bgT > 0 && hub.measured !== false
            ? `<span data-c="batt-discharge-grid=${kw(split10.bgT)}">, ${esc(t.st.toGrid(kw(split10.bgT)))}</span>` : ""}`
          : t.idle}`, this._data.sources.battery_soc || this._data.sources.battery_power) : "";
    const rows = [
      row("HomeSaldo", `${hub.paused ? `<span class="swnote">${esc(t.st.touchesNothing)}</span>` : ""}${onOff}`),
      row(t.st.holiday, this._holidayStatus()),
      battery ? row(t.st.battery, battery) : "",
      hub.night?.enabled ? row(t.st.night, esc(this._short(hub.night.text) || t.st.on)) : "",
      hub.price ? row(t.st.price, `${esc(t.st.perKwh(this._money(hub.price.buy)))}${hub.price.cheap ? ` <span class="nextat">· ${esc(t.st.cheap)}</span>` : ""}`) : "",
    ].join("");
    const status = `<div class="card">${this._sect("status", t.sect.status)}<div class="status"><div class="st-list">${rows}</div></div>
      ${manual.length ? `<div class="statusline"><span class="chip manual">${t.overrideActive}: ${manual.map((c) => `${esc(c.name)} ${esc((c.type === "ev_load" && t.evModesLong[c.mode]) || this._modeNames(c)[c.mode] || c.mode)}`).join(", ")}</span>
        <button class="link" data-all-auto>${t.allAuto}</button></div>` : ""}</div>`;

    const views = ["flows", "circles"]
      .map((view) => `<button class="seg ${this._view === view ? "active" : ""}" data-view="${view}">
        <svg viewBox="0 0 24 24"><path d="${VIEW_ICONS[view]}"/></svg>${t.views[view]}</button>`)
      .join("");
    // With a meter away the split is not known; zeros or a half picture would only mislead.
    const diagram = hub.measured === false ? `<p class="help">${esc(t.noFlow)}</p>` : this._view === "circles"
      ? `<div class="flowsvg">${this._flowSvg(hub, comps)}</div>`
      : `<div class="sankey">${this._sankey(hub, comps)}</div>`;
    const flow = `<div class="card">${this._sect("flows", t.sect.flow, `<span class="segs">${views}</span>`)}${diagram}</div>`;

    const shown = comps.filter((c) => !c.hidden);
    const hiddenCount = comps.length - shown.length;
    const cards = comps.length ? shown.map((c) => this._applianceCard(c)).join("") : `<div class="card">${t.noAppliances}</div>`;
    const welcome = this._welcomeCard();
    return `${welcome}${welcome ? "" : this._hero(S)}${this._tipsCard("warn")}<div class="grid2">${this._saldo(today)}${status}</div>${flow}<div class="cards">${cards}</div>
      ${hiddenCount ? `<p class="help hidden-note">${esc(t.hiddenNote(hiddenCount))}</p>` : ""}${this._tipsCard("info")}`;
  }

  // In simulation, over the last 7 days: own sun it would have used, and what would have come from elsewhere.
  _simWeek(c, since = "") {
    const energy = this._data.energy || { today: null, days: [] };
    // With a trial: only its own days, so the window and the dashboard count the same days.
    const days = [energy.today, ...(energy.days || [])].filter(Boolean).slice(0, 7).filter((d) => !since || d.day >= since);
    let sun = 0;
    let other = 0;
    for (const d of days) {
      sun += d.simulated?.[c.id]?.sun || 0;
      other += d.simulated?.[c.id]?.other || 0;
    }
    return { sun, other };
  }

  // In the window: what simulation found, and the step to go live right there.
  // Simulation as a trial period: which day, what it decided, what live would have brought, and your thumbs.
  // The trial in one sentence, the same in the window and on Now & next: its day, its decisions,
  // and the sun it would have used over its own days (at most the last 7).
  _trialHead(c) {
    const t = this._t;
    const trial = c.trial || { days: 1, decisions: 0 };
    const { sun } = this._simWeek(c, c.trial?.since || this._data.energy?.today?.day || "");
    return { text: `${t.trial.line(trial.days, trial.decisions)}${sun > 0.01 ? `; ${t.trial.sun(this._fmt(sun), Math.min(7, trial.days))}` : ""}.`,
      sun: this._fmt(sun), days: Math.min(7, trial.days) };
  }

  _simBox(c) {
    const t = this._t;
    if (!c.simulation) return "";
    const trial = c.trial || { days: 1, decisions: 0, up: 0, down: 0 };
    const live = this._isAdmin && c.entities.simulation ? `<button class="${c.live_ready ? "primary" : "secondary"} small" data-go-live="${esc(c.id)}">${t.goLive}</button>` : "";
    const summary = this._trialHead(c);
    const head = summary.text;
    const rated = trial.up || trial.down ? t.trial.thumbs(trial.up, trial.down) : t.trial.ask;
    return `<div class="simbox ${c.live_ready ? "ready" : ""} ${trial.down ? "doubt" : ""}">${svgIcon("flask")}
      <div class="simtext"><b data-c="trial-sun:${esc(c.id)}=${summary.days}|${summary.sun}">${esc(head)}</b>${c.live_ready ? `<span class="rdy">${esc(t.readyLive)}</span>` : ""}<span>${esc(rated)}</span>${trial.down ? `<span>${esc(t.trial.doubt)}</span>` : ""}</div>${live}</div>`;
  }

  // "On · Air conditioners keep going (to 27 °C)", or "Off" with a button to turn it on.
  _holidayStatus() {
    const t = this._t;
    const hub = this._data.hub;
    // Started by your own holiday mode: the switch shows it, but you turn that one off where it lives.
    const own = hub.holiday && hub.holiday !== "switch";
    const toggle = this._switch(!!hub.holiday, "data-holiday", hub.holiday ? "off" : "on", hub.holiday ? t.holidayStop : t.holidayStart,
      !hub.holiday_entity || own, own ? t.holidayBy(hub.holiday) : "");
    if (!hub.holiday) return toggle;
    const keep = this._data.components.filter((c) => c.data.holiday_keep)
      .map((c) => {
        if (c.type !== "climate_load") return c.name;
        const temps = { cool: [c.holiday_temp], heat: [c.holiday_heat_temp], auto: [c.holiday_heat_temp, c.holiday_temp] }[c.config?.hvac_mode || "cool"] || [];
        return temps.some((x) => x !== null && x !== undefined) ? `${c.name} (${temps.map((x) => this._fmt(x, 0)).join("–")} °C)` : c.name;
      });
    return `<span class="swnote">${esc(keep.length ? t.holidayKeeps(keep.join(", ")) : t.holidayAllAlone)}${own ? esc(` · ${t.holidayBy(hub.holiday)}`) : ""}</span>${toggle}`;
  }

  // A switch like Home Assistant's own; read-only for non-admins, or when something else is in charge.
  _switch(on, attr, value, label, disabled = false, title = "") {
    const off = disabled || !this._isAdmin;
    return `<button class="hsw ${on ? "on" : ""}" role="switch" aria-checked="${on}" aria-label="${esc(label)}" title="${esc(title || label)}"
      ${off ? "disabled" : `${attr}="${value}"`}><span class="knob"></span></button>`;
  }

  // Holiday: one place. What starts it, and per appliance one tick: keep going.
  _holidayCard(d, f) {
    const t = this._t;
    const hub = this._data.hub;
    const rows = this._data.components.map((c) => {
      const keep = !!c.data.holiday_keep;
      const mode = c.config?.hvac_mode === "heat" ? "heat" : c.config?.hvac_mode === "auto" ? "auto" : "cool";
      const field = (side, key, value) => `<label class="htemp">${t.holidayTo[side]}<input type="number" step="0.5" min="10" max="35" data-htemp="${esc(c.id)}" data-hkey="${key}"
            value="${esc(String(value ?? ""))}"> °C</label>`;
      const temp = c.type === "climate_load" && keep
        ? (mode !== "heat" ? field("cool", "holiday_temp", c.data.holiday_temp ?? c.holiday_temp) : "")
          + (mode !== "cool" ? field("heat", "holiday_heat_temp", c.data.holiday_heat_temp ?? c.holiday_heat_temp) : "") : "";
      return `<div class="hrow"><label class="hcheck"><input type="checkbox" data-hkeep="${esc(c.id)}" ${keep ? "checked" : ""}>
        <span><b>${esc(c.name)}</b> <span class="help">${esc(keep ? (c.type === "climate_load" ? t.holidayGuard(Number(c.data.buffer_degrees) > 0) : t.holidayGoes) : t.holidayAlone)}</span></span></label>${temp}</div>`;
    }).join("");
    const toggle = hub.holiday_entity
      ? `<div class="row"><button class="toggle ${hub.holiday_switch ? "on" : ""}" data-holiday="${hub.holiday_switch ? "off" : "on"}"><span class="knob"></span>${t.holidayNow}</button>
          ${hub.holiday && hub.holiday !== "switch" ? `<span class="help">${esc(t.holidayBy(hub.holiday))}</span>` : ""}</div>` : "";
    return `${toggle}
      ${this._entityField("pause_entity", f.pause_entity, d.pause_entity,
        (id) => ["input_boolean.", "binary_sensor.", "switch.", "input_select."].some((p) => id.startsWith(p)), false)}
      ${rows ? `<div class="field"><span>${t.holidayList}</span>${rows}</div>` : ""}`;
  }

  async _patchAppliance(id, data) {
    const c = this._data.components.find((x) => x.id === id);
    if (c) c.data = { ...c.data, ...data };
    this._render();
    try {
      await this._hass.callWS({ type: "homesaldo/appliance/patch", subentry_id: id, data });
    } catch (err) {
      this._warn(err);
    }
    setTimeout(() => this._load(), 800);
  }

  // What HomeSaldo brought today: own sun that went into the appliances it decides for.
  _yield(today) {
    const t = this._t;
    const comps = this._data.components;
    const live = comps.filter((c) => !c.simulation).reduce((sum, c) => sum + (today.appliances?.[c.id]?.sun || 0), 0);
    const sim = comps.filter((c) => c.simulation).reduce((sum, c) => sum + (today.simulated?.[c.id]?.sun || 0), 0);
    const kwh = (v) => `${this._fmt(v)} kWh`;
    // With a price set: what that sun was worth, as an indication.
    const money = (list, key) => (this._data.hub?.price ? list.reduce((sum, c) => sum + (today[key]?.[c.id]?.money || 0), 0) : 0);
    const saved = money(comps.filter((c) => !c.simulation), "appliances");
    const would = money(comps.filter((c) => c.simulation), "simulated");
    const isLive = live >= 0.05;
    const [big, text, worth] = isLive ? [kwh(live), t.yieldLive, saved] : sim >= 0.05 ? [kwh(sim), t.yieldSim, would] : ["", t.yieldNone, 0];
    const sub = isLive && sim >= 0.05 ? t.yieldPlusSim(this._fmt(sim), would >= 0.005 ? this._money(would) : "") : "";
    return `<div class="yield" data-c="sim-today=${this._fmt(sim)}">${svgIcon("leaf")}<div><div class="ymain">${big ? `<b>${esc(big)}</b> ` : ""}${esc(text)}${worth >= 0.005 ? esc(t.yieldSaved(this._money(worth), !isLive)) : ""}</div>
      ${sub ? `<div class="ysub">${esc(sub)}</div>` : ""}</div></div>`;
  }

  // Home balance today: where the use came from, where the sun went, and what HomeSaldo brought.
  _saldo(today) {
    const t = this._t;
    const head = this._sect("solar", t.saldo.title, `${this._lookSwitch()}${this._info("saldo")}`);
    if (!today || (today.solar || 0) + (today.house || 0) < 0.05) return `<div class="card">${this._sect("solar", t.saldo.title)}<p class="help">${esc(t.noData)}</p></div>`;
    // Every part in tenths of a kWh, rounded once; every total is the sum of its shown parts.
    // So the bars, their legends and the sentence below always add up to the same numbers.
    const n = (v) => Math.max(0, Math.round((Number(v) || 0) * 10));
    const solar = Number(today.solar) || 0;
    const sunHouse = today.sun_house ?? Math.max(0, (today.used || 0) - (today.battery_in || 0));
    const sunBatt = today.sun_battery ?? Math.max(0, (today.used || 0) - sunHouse);
    const sunGrid = today.sun_grid ?? Math.max(0, solar - sunHouse - sunBatt);
    const p = { sH: n(sunHouse), sB: n(sunBatt), sG: n(sunGrid), bH: n(today.battery_house ?? today.battery_out),
      gH: n(today.grid_house ?? today.imported) };
    const kwh = (tenths) => this._fmt(tenths / 10);
    const fr = t.flowRing;
    const own = p.sH + p.sB;
    const use = { prefix: "saldo-use", total: p.sH + p.bH + p.gH,
      parts: [["sun", p.sH, fr.from.sun, "s-sun", "sun"], ["battery", p.bH, fr.from.battery, "s-battout", "battery"], ["grid", p.gH, fr.from.grid, "s-grid", "grid"]] };
    const sun = { prefix: "saldo-sun", total: p.sH + p.sB + p.sG,
      parts: [["house", p.sH, fr.to.house, "s-sun", "home"], ["battery", p.sB, fr.to.battery, "s-battin", "battery"], ["export", p.sG, fr.to.grid, "s-export", "grid"]] };
    const shown = use.total > 0 ? use.parts.filter(([, v]) => v > 0) : [];
    let picture;
    if (this._look === "bar") {
      picture = `<div class="today bar"><div class="eh" data-c="saldo-use=${kwh(use.total)}">${esc(t.saldo.usedHead(kwh(use.total)))}</div>
        <div class="sb-bar" role="img" aria-label="${esc(t.saldo.aria)}">${shown.map(([, v, label, cls]) =>
          `<i class="${cls}" style="width:${((100 * v) / use.total).toFixed(1)}%" title="${esc(`${label} ${kwh(v)} kWh`)}"></i>`).join("")}</div>
        ${this._legendOf(use, "kWh", fr.fromLong)}</div>`;
    } else {
      const C = 2 * Math.PI * 50;
      let at = 0;
      const segs = shown.map(([, v, , cls]) => {
        const len = (C * v) / use.total;
        const gap = shown.length > 1 ? Math.min(3, len / 3) : 0;
        const seg = `<circle cx="60" cy="60" r="50" class="ring-seg ${cls}" stroke-dasharray="${Math.max(0.1, len - gap)} ${C}"
          stroke-dashoffset="${-at}" transform="rotate(-90 60 60)"/>`;
        at += len;
        return seg;
      }).join("");
      picture = `<div class="today ring"><svg class="ring" viewBox="0 0 120 120" role="img" aria-label="${esc(t.saldo.aria)}"><title>${esc(t.saldo.aria)}</title>
          <circle cx="60" cy="60" r="50" class="ring-bg"/>${segs}
          <text x="60" y="63" class="er-v" data-c="saldo-use=${kwh(use.total)}">${kwh(use.total)}<tspan class="er-u"> kWh</tspan></text>
          <text x="60" y="81" class="er-l">${esc(t.saldo.used)}</text></svg>
        ${this._legendOf(use, "kWh", fr.fromLong)}</div>`;
    }
    const pct = sun.total > 0 ? Math.round((100 * own) / sun.total) : 0;
    const sunLine = sun.total > 0 ? `<div class="sunline"><span data-c="saldo-sun=${kwh(sun.total)}" data-p="${pct}|${kwh(own)}|${kwh(sun.total)}">${esc(t.saldo.sunWent(kwh(sun.total), pct))}</span>
      ${this._legendOf(sun, "kWh", fr.toLong)}</div>` : "";
    return `<div class="card day">${head}${this._helpText("saldo", esc(t.saldo.help))}
      ${picture}${sunLine}${this._yield(today)}</div>`;
  }

  // Three steps for a new installation; gone once all are done, or when hidden.
  _welcomeCard() {
    const t = this._t;
    const d = this._data;
    if (d.welcome !== true || !this._isAdmin) return "";
    const comps = d.components;
    const steps = [
      ["sources", !!((d.sources.solar || []).length && d.sources.grid), "settings"],
      ["appliances", comps.length > 0, "discover"],
      ["live", comps.some((c) => !c.simulation), "plan"],
    ];
    if (steps.every(([, done]) => done)) return "";
    const next = steps.findIndex(([, done]) => !done);
    const items = steps.map(([key, done, action], i) => {
      const [title, text, button] = t.welcome.steps[key];
      return `<li class="wstep ${done ? "done" : ""} ${i === next ? "next" : ""}">${svgIcon(done ? "checkc" : "circleo")}
        <div class="wtext"><b>${esc(title)}</b><span>${esc(text)}</span></div>
        ${i === next ? `<button class="primary small" data-welcome="${action}">${esc(button)}</button>` : ""}</li>`;
    }).join("");
    return `<div class="card welcome">${this._sect("rocket", t.welcome.title, `<button class="link" data-tip-hide="welcome">${t.hide}</button>`)}
      <p class="help">${esc(t.welcome.intro)}</p><ol class="wsteps">${items}</ol></div>`;
  }

  // One sentence on what happens now, and one label on how things are: all good, or what to look at.
  _hero(sun) {
    const t = this._t;
    const hub = this._data.hub;
    const plan = this._data.plan;
    const comps = this._data.components;
    const link = (id, name) => `<b class="openable" data-open="${esc(id)}">${esc(name)}</b>`;
    // Really on, by HomeSaldo: not in simulation, not a message, not a manual mode.
    const running = comps.filter((c) => c.on && !c.simulation && c.mode === "auto" && c.type !== "notify_load").map((c) => link(c.id, c.name));
    const list = running.length > 1 ? `${running.slice(0, -1).join(", ")} ${t.hero.and} ${running[running.length - 1]}` : running[0];
    const kw = this._fmt(sun);
    let next = "";
    if (hub.next) {
      // Who goes next, from how much sun and probably at what time.
      const start = (plan?.appliances?.[hub.next.id]?.expected || []).find(([, end]) => end > (plan?.now || "00:00"))?.[0];
      const later = start && start > (plan?.now || "") ? `<span data-c="expect-start:${esc(hub.next.id)}=${esc(start)}">${esc(start)}</span>` : "";
      next = t.hero.next(link(hub.next.id, hub.next.name),
        `<span data-c="next-limit=${this._fmt(hub.next.limit)}">${this._fmt(hub.next.limit)}</span>`, this._left(hub.next)?.left, later, hub.next.simulation);
    }
    const sentence = hub.paused ? t.st.paused
      : hub.measured === false ? t.hero.noMeasure
      : sun < 0.05 && !running.length ? t.hero.dark
      : t.hero.sun(kw) + (running.length ? t.hero.running(list) : "") + next;
    const tips = (this._data.tips || []).filter((tip) => tip.level === "warn").length;
    const sim = comps.filter((c) => c.simulation).length;
    const ready = comps.filter((c) => c.live_ready).length;
    const health = hub.measured === false && !tips ? `<span class="health warn">${svgIcon("warn")}${esc(t.health.noMeasure)}</span>`
      : tips ? `<span class="health warn">${svgIcon("warn")}${esc(t.health.warn(tips))}</span>`
      : `<span class="health ok">${svgIcon("ok")}${esc(t.health.ok)}</span>`;
    const trial = sim ? `<button class="health sim" data-tab="plan" title="${esc(t.simBar(sim, comps.length, ready))}">${svgIcon("flask")}${esc(t.health.trial(sim))}</button>` : "";
    return `<div class="hero"><p${hub.measured === false ? "" : ` data-c="sun-now=${kw}"`}>${sentence}</p><div class="health-row">${health}${trial}</div></div>`;
  }

  // What is left for the next appliance, when the ones above it take part of the sun; else null.
  _left(next) {
    const total = this._data.hub.signal_kw;
    if (next.signal === null || next.signal === undefined || total === null || total === undefined) return null;
    return Math.abs(Number(total) - Number(next.signal)) >= 0.05 ? { left: this._fmt(next.signal), total: this._fmt(total) } : null;
  }

  // Numbers in the reader's own notation (1,2 in Dutch).
  _batteryToday(x) {
    return this._t.batteryToday({ ...x, need: this._fmt(x.need), left: this._fmt(x.left, 0) });
  }

  _moreWrap(html, entityId) {
    return entityId ? `<span class="more" data-more="${esc(entityId)}" title="${esc(this._t.openEntity)}">${html}</span>` : html;
  }

  // "warn": something is wrong, at the top and counted in the label there. "info": only a tip, at the bottom.
  _tipsCard(level) {
    const t = this._t;
    const tips = (this._data.tips || []).filter((tip) => tip.level === level);
    if (!tips.length) return "";
    const items = tips.map((tip) => `<div class="tip ${tip.level}">${svgIcon(tip.level === "warn" ? "warn" : "info")}
        <div class="tip-t">${esc(tip.text)}</div>
        <div class="tip-a">${tip.action && this._isAdmin ? `<button class="primary small" data-tip="${esc(tip.id)}">${esc(tip.action_label)}</button>` : ""}
          ${this._isAdmin ? `<button class="link" data-tip-hide="${esc(tip.id)}">${t.hide}</button>` : ""}</div></div>`).join("");
    return `<div class="card ${level === "warn" ? "attention" : "tips"}">${level === "warn"
      ? this._sect("warn", t.sect.attention, `<span class="count">${tips.length}</span>`) : this._sect("info", t.sect.tips)}${items}</div>`;
  }

  // The round view: sun, grid, house and battery as circles, appliances below.
  _flowSvg(hub, comps) {
    const t = this._t;
    const now = performance.now() / 1000;
    const R = 40;
    const nodes = { sun: [220, 70], grid: [64, 204], home: [220, 204], batt: [376, 204] };
    const speed = (kw) => Math.min(6, Math.max(0.9, 5 / (Math.abs(kw) + 0.35)));
    const dots = (id, d, kw, color, reverse) => {
      if (kw === null || Math.abs(kw) < 0.03) return "";
      const dur = speed(kw);
      return [0, 0.5]
        .map((shift) => {
          const begin = -((now + shift * dur) % dur);
          const order = reverse ? `keyPoints="1;0" keyTimes="0;1" calcMode="linear"` : "";
          return `<circle r="4.2" style="fill:${color}"><animateMotion dur="${dur.toFixed(2)}s" begin="${begin.toFixed(2)}s" repeatCount="indefinite" path="${d}" ${order}/></circle>`;
        })
        .join("");
    };
    const line = (d, kw, color, reverse) => {
      const active = kw !== null && Math.abs(kw) >= 0.03;
      return `<path d="${d}" class="${active ? "ln" : "ln idle"}" style="stroke:${active ? color : ""}"/>${dots("", d, kw, color, reverse)}`;
    };
    const icon = (name, color, size, y) => {
      const sc = size / 24;
      return `<path d="${FLOW_ICONS[name]}" style="fill:${color}" transform="translate(${-12 * sc},${y}) scale(${sc})"/>`;
    };
    // labelAt: "below", "above" or "" (no outside label).
    const node = (key, label, color, value, sub, extra = "", labelAt = "below") => {
      const [x, y] = nodes[key];
      const labelY = labelAt === "above" ? -R - 10 : R + 16;
      const more = this._sourceEntity(key === "batt" ? "battery" : key);
      const dc = { sun: `sun-now=${value.replace(" kW", "")}`, home: `ring-house=${value.replace(" kW", "")}` }[key];
      return `<g transform="translate(${x},${y})"${more ? ` class="src" data-more="${esc(more)}"` : ""}${dc ? ` data-c="${esc(dc)}"` : ""}>
        <circle r="${R}" class="nd" style="stroke:${color}"/>${extra}
        ${icon(key === "batt" ? "battery" : key, color, 22, -30)}
        <text y="6" class="val">${esc(value)}</text>
        ${sub ? `<text y="21" class="sub2">${esc(sub)}</text>` : ""}
        ${labelAt ? `<text y="${labelY}" class="lbl">${esc(label)}</text>` : ""}</g>`;
    };

    const solar = hub.solar_kw;
    const grid = hub.grid_kw;
    const batt = hub.battery_kw;
    let svg = "";
    svg += line("M220,110 L220,164", solar, COLORS.sun, false);
    const gridColor = grid !== null && grid < -0.03 ? COLORS.export : COLORS.grid;
    svg += line("M104,204 L180,204", grid, gridColor, grid !== null && grid < 0);
    const battColor = batt !== null && batt > 0.03 ? COLORS.battIn : COLORS.battOut;
    if (hub.has_battery) svg += line("M260,204 L336,204", batt, battColor, batt !== null && batt < 0);

    // Appliances in a row under the house.
    const n = comps.length;
    const r = n > 5 ? 23 : 28;
    const span = Math.min(n > 5 ? 380 : 340, (n - 1) * 120);
    const xs = comps.map((_, i) => (n === 1 ? 220 : 220 - span / 2 + (i * span) / (n - 1)));
    // When the names do not fit side by side, every other appliance sits lower (a zigzag),
    // so each name has room under its own circle.
    const gap = n > 1 ? xs[1] - xs[0] : 440;
    const charW = 6.3;
    const singleMax = Math.floor((gap - 12) / charW);
    const stagger = n > 1 && comps.some((c) => c.name.length > singleMax);
    const drop = 62;
    const ys = comps.map((_, i) => 350 + (stagger && i % 2 ? drop : 0));
    comps.forEach((c, i) => {
      const x = xs[i];
      const d = `M220,244 C220,295 ${x},290 ${x},${ys[i] - r}`;
      const color = COLORS.on;
      const kw = c.power_kw > 0.01 ? c.power_kw : 0;
      svg += line(d, kw, color, false);
    });

    const soc = hub.battery_soc;
    const circ = 2 * Math.PI * (R + 5);
    const socRing = hub.has_battery && soc !== null
      ? `<circle r="${R + 5}" class="ring-bg"/><circle r="${R + 5}" class="ring" style="stroke:${battColor}"
          stroke-dasharray="${(circ * Math.max(0, Math.min(100, soc))) / 100} ${circ}" transform="rotate(-90)"/>`
      : "";
    svg += node("sun", t.sun, COLORS.sun, `${this._fmt(solar)} kW`, "", "", "above");
    svg += node("grid", t.grid, gridColor, grid === null ? "–" : `${this._fmt(Math.abs(grid))} kW`,
      grid !== null && grid > 0.03 ? t.importing : grid !== null && grid < -0.03 ? t.exporting : "");
    svg += node("home", t.house, "var(--primary-text-color)", `${this._fmt(splitFlows(hub).H)} kW`, t.house, "", "");
    if (hub.has_battery) {
      svg += node("batt", t.battery, battColor, soc !== null ? `${this._fmt(soc, 0)}%` : "–",
        batt !== null && batt > 0.03 ? `${t.charging} ${this._fmt(batt)} kW` : batt !== null && batt < -0.03 ? `${t.discharging} ${this._fmt(-batt)} kW` : t.idle,
        socRing);
    }

    const maxChars = Math.max(6, stagger ? Math.floor((2 * gap - 12) / charW) : singleMax);
    comps.forEach((c, i) => {
      const x = xs[i];
      const y = ys[i];
      // The circles show real power, so an appliance in simulation shows its real state; the flask says it is simulated.
      const real = this._realOn(c);
      const color = real || c.power_kw > 0.05 ? COLORS.on : "var(--secondary-text-color)";
      const name = c.name.length > maxChars ? `${c.name.slice(0, maxChars - 1)}…` : c.name;
      const labelY = r + 14;
      // Keep the name inside the picture: a long name on the outer circles leans inwards instead of being cut off.
      const half = (name.length * charW) / 2;
      const lx = x + half > 434 ? 434 - x - half : x - half < 6 ? 6 - x + half : 0;
      svg += `<g transform="translate(${x},${y})" class="app" data-jump="${esc(c.id)}">
        <circle r="${r}" class="nd ${c.simulation ? "sim" : ""}" style="stroke:${color}"/>
        ${icon(c.type, color, r > 24 ? 20 : 15, r > 24 ? -18 : -17)}
        <text y="${r > 24 ? 15 : 13}" class="val small">${c.power_kw > 0.01 ? `${this._fmt(c.power_kw)} kW` : real === null ? "–" : real ? t.on : t.off}</text>
        <text x="${lx.toFixed(1)}" y="${labelY}" class="lbl"><title>${esc(c.name)}</title>${esc(name)}</text>
        ${c.simulation ? `<svg x="${(r * 0.6).toFixed(1)}" y="${(-r * 0.95).toFixed(1)}" width="13" height="13" viewBox="0 0 24 24" class="simtag-i"><title>${esc(t.st.sim)}</title><path d="${UI2.flask}"/></svg>` : ""}</g>`;
    });

    const height = n ? 410 + (stagger ? drop : 0) : 280;
    return `<svg viewBox="0 0 440 ${height}" role="img" aria-label="${esc(t.sun)}, ${esc(t.grid)}, ${esc(t.home)}">${svg}</svg>`;
  }

  // Where the power comes from (left), the house (middle) and where it goes (right).
  // Band width is kW. The house mixes its sources, so each appliance band shows
  // how much of it comes from the sun, the battery and the grid.
  _sankey(hub, comps) {
    const t = this._t;
    const now = performance.now() / 1000;
    const W = Math.round(Math.max(340, Math.min(1700, this._innerW())));
    const narrow = W < 600;
    const nodeW = 10;
    const x0 = 0;
    const x2 = W - (narrow ? 122 : 200) - nodeW;
    const x1 = Math.round((x0 + x2) / 2);
    const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : 0);
    const EPS = 0.01;
    // House use and who feeds whom follow from the same three numbers, so everything adds up.
    const flowSplit = splitFlows(hub);
    const { S, H, sH, sB, sG, bH, bG, gH, gB, gi, ge, bc, bd } = flowSplit;
    const shown = shownSplit(flowSplit);
    const sunPct = shown.hT > 0 ? Math.round((100 * shown.shT) / shown.hT) : 0;
    const mix = H > 0 ? [[COLORS.sun, sH / H], [COLORS.battOut, bH / H], [COLORS.grid, gH / H]] : [];

    let used = comps.map((c) => Math.max(0, num(c.power_kw)));
    const usedSum = used.reduce((a, v) => a + v, 0);
    if (usedSum > H && usedSum > 0) used = used.map((v) => (v * H) / usedSum);
    const restH = Math.max(0, H - used.reduce((a, v) => a + v, 0));

    const soc = hub.battery_soc;
    // On a narrow screen the battery icon says "battery", so the label is just its charge.
    const battLabel = soc !== null && soc !== undefined ? `${narrow ? "" : `${t.battery} `}${this._fmt(soc, 0)}%` : t.battery;
    const kw = (v) => `${this._fmt(v)} kW`;
    const nodes = [];
    nodes.push({ id: "sun", col: 0, value: S, color: COLORS.sun, icon: "sun", label: t.sun, sub: kw(S), dc: `sun-now=${this._fmt(S)}` });
    if (hub.has_battery && bd > EPS)
      nodes.push({ id: "bout", col: 0, value: bd, color: COLORS.battOut, icon: "battery", label: battLabel, sub: `${t.discharging} ${kw(bd)}` });
    const gridIdle = gi <= EPS && ge <= EPS;
    if (gi > EPS || gridIdle)
      nodes.push({ id: "gin", col: 0, value: gi, color: COLORS.grid, icon: "grid", label: t.grid, sub: gridIdle ? t.balanced : `${t.importing} ${kw(gi)}` });
    nodes.push({ id: "house", col: 1, value: H, color: "var(--primary-text-color)", icon: "home", label: t.house, sub: kw(H), dc: `ring-house=${this._fmt(H)}` });
    if (hub.has_battery && (bc > EPS || bd <= EPS))
      nodes.push({ id: "bin", col: 1, value: bc, color: COLORS.battIn, icon: "battery", label: battLabel, sub: bc > EPS ? `${t.charging} ${kw(bc)}` : t.idle });
    if (sG + bG > EPS) nodes.push({ id: "gout", col: 1, value: sG + bG, color: COLORS.export, icon: "grid", label: narrow ? t.exportShort : t.export, sub: kw(sG + bG) });
    comps.forEach((c, i) => {
      const value = used[i];
      // The flows show real power, so an appliance in simulation shows its real state; the flask says it is simulated.
      const real = this._realOn(c);
      const color = value > EPS || real ? COLORS.on : "var(--secondary-text-color)";
      const idle = c.notify ? this._notifyWord(c, true) : real === null ? t.unavailable : real ? t.on : t.off;
      const sub = value > EPS ? `${kw(value)} · ${sunPct}% ${t.sunWord}` : idle;
      nodes.push({ id: `c${i}`, col: 2, value, color, icon: c.type, label: c.name, sub, jump: c.id, sim: c.simulation,
        p: value > EPS ? `${sunPct}|${this._fmt(shown.shT / 10)}|${this._fmt(shown.hT / 10)}` : "" });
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
    link("bout", "house", bH, COLORS.battOut);
    link("bout", "gout", bG, COLORS.battOut);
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

    // The bars first and all labels on top, so a label in the middle never disappears behind a bar on the right.
    // A label in the middle is shortened to the room before the right-hand bars (narrow screens).
    const cut = (text, room, charW) => {
      const max = Math.max(4, Math.floor(room / charW));
      return text.length > max ? `${text.slice(0, max - 1)}…` : text;
    };
    let rects = "";
    let labels = "";
    for (const n of nodes) {
      const lx = n.x + nodeW + 6;
      const icon = n.icon && FLOW_ICONS[n.icon]
        ? `<path d="${FLOW_ICONS[n.icon]}" transform="translate(${f(lx)},${f(n.cy - 16)}) scale(0.6)" style="fill:${n.col === 0 ? "var(--primary-text-color)" : n.color}"/>` : "";
      const room = n.col === 1 ? x2 - lx - 4 : Math.min(24 * 7.2, W - lx - 2);
      const name = cut(n.label, room - (icon ? 18 : 0), 7.2);
      const sub = cut(n.sub, room, 6.2);
      const more = !n.jump && n.icon ? this._sourceEntity(n.icon) : "";
      const attrs = n.jump ? ` class="node app" data-jump="${esc(n.jump)}"` : more ? ` class="node src" data-more="${esc(more)}"` : ` class="node"`;
      rects += `<g${attrs}><rect x="${n.x}" y="${f(n.y)}" width="${nodeW}" height="${f(n.h)}" rx="3" class="${n.sim ? "sim" : ""}" style="fill:${n.color}"/></g>`;
      labels += `<g${attrs}${n.dc ? ` data-c="${esc(n.dc)}"` : ""}${n.p ? ` data-p="${esc(n.p)}"` : ""}>${icon}<text class="nl" x="${f(lx + (icon ? 18 : 0))}" y="${f(n.cy - 3)}"><title>${esc(n.label)}</title>${esc(name)}</text>
        ${n.sim ? `<svg x="${f(lx)}" y="${f(n.cy + 2)}" width="12" height="12" viewBox="0 0 24 24" class="simtag-i"><title>${esc(t.st.sim)}</title><path d="${UI2.flask}"/></svg>` : ""}
        <text class="nv${n.col < 2 ? " on" : ""}" x="${f(lx + (n.sim ? 15 : 0))}" y="${f(n.cy + 12)}">${esc(sub)}</text></g>`;
    }
    labels = rects + labels;
    const defs = [...grads]
      .map(([color, id]) => `<linearGradient id="${id}" x1="0" x2="1" y1="0" y2="0">
        <stop offset="0" style="stop-color:${color};stop-opacity:0.62"/><stop offset="1" style="stop-color:${color};stop-opacity:0.3"/></linearGradient>`)
      .join("");
    const height = Math.ceil(maxH + top * 2);
    return `<svg viewBox="0 0 ${W} ${height}" role="img" aria-label="${esc(t.flowAria)}"><defs>${defs}</defs>${bands}${flows}${labels}</svg>`;
  }

  // An appliance with its rule as a sentence, its numbers, simulation and modes.
  _configCard(c) {
    const t = this._t;
    const signal = this._signalTexts();

    const digits = (key) => (["off_delay", "steady_minutes"].includes(key) || LEVEL_RULES.includes(key) ? 0 : 1);
    const input = (key) =>
      `<input data-rule="${key}" data-entity="${esc(c.entities.rules[key])}" aria-label="${esc(this._hass?.states?.[c.entities.rules[key]]?.attributes?.friendly_name || `${c.name} ${key.replace(/_/g, " ")}`)}" value="${this._fmt(c.rules[key], digits(key))}" inputmode="decimal">`;
    const evDay = c.type === "ev_load" ? this._evDay(c, Number(c.ev?.min_kw) || 1.4) : null;
    const ctx = {
      name: esc(c.name),
      start: esc((c.config.window_start || "08:00").slice(0, 5)),
      end: esc((c.config.window_end || "20:00").slice(0, 5)),
      outside: !!c.config.outside_sensor,
      anyTime: wholeDay(c.config),
      // The room temperature the unit measures itself: no extra sensor needed.
      inside: c.type === "climate_load" && !!c.entities.rules.inside_limit,
      heat: c.config.hvac_mode === "heat",
      auto: c.config.hvac_mode === "auto",
      units: (c.data.target_entities || []).length,
      unit: esc(c.ev?.unit || "%"),
      // An admin sees the phones as buttons under the lines, so the line is left out.
      who: this._isAdmin && c.type === "notify_load" ? "" : esc(((c.data.notify_services || []).length ? c.data.notify_services : this._data.sources.notify_default || [])
        .map((x) => this._phoneName(x)).join(", ") || "–"),
      morning: c.data.morning === false ? "" : esc((c.data.morning_time || "08:30").slice(0, 5)),
      remote: !!c.notify?.remote,
      ready: !!c.data.ready_sensor,
      latest: c.data.latest_start ? esc(String(c.data.latest_start).slice(0, 5)) : "",
      forecast: !!(c.data.forecast_today || c.data.forecast_tomorrow),
      grey: c.type === "ev_load" && !!c.entities.rules.grey_night_level,
      minKw: this._fmt(Number(c.ev?.min_kw) || 1.4),
      maxNote: Number(c.rules.solar_max) >= Number(c.ev?.max || 100) ? t.ev.fullNote : t.ev.stopNote,
      // Which of the days the coming day is: a small tag behind that day.
      tag: (kind) => (evDay ? { kind, on: evDay.kind === kind, text: t.evp.tag[c.ev.sun_day.day] } : null),
      hpMeasured: (c.data.power_sensors || []).length > 0,
      night: !!c.data.use_night_remainder && ["switch_load", "climate_load"].includes(c.type),
      buffer: c.type === "climate_load" && Number(c.data.buffer_degrees) > 0 && c.entities.rules.buffer_above
        ? this._fmt(Number(c.data.buffer_degrees)) : "",
    };
    const rule = this._ruleList((t.rules[c.type] || t.rules.switch_load)(ctx, input, signal));
    // Always the same five boxes in the same order: what happens now, how you steer it, its rules,
    // what it uses and what it is linked to. Green is a result, amber asks for attention.
    const expected = this._expected(c);
    // In simulation, or when someone else has it running: first what it really does, then what HomeSaldo says.
    const differs = !c.ev && !c.notify ? this._stateNow(c) : { says: "" };
    const now = `${differs.says ? `<p class="box-lead"><b>${esc(differs.word)}</b> · ${esc(differs.says)}</p>${c.reason ? `<p class="box-when"><span>${esc(this._tileReason(c, ""))}</span></p>` : ""}` : c.reason ? `<p class="box-lead">${esc((c.checks || []).length ? this._reason(c) : c.reason)}</p>` : ""}
      ${expected ? `<p class="box-when">${svgIcon("clock")}<span>${esc(expected)}</span></p>` : ""}
      ${this._expectStart(c)}
      ${this._checkList(c)}
      ${c.notify?.explain ? `<div class="explain">${svgIcon("info")}<span>${esc(c.notify.explain)}</span></div>` : ""}`;
    const nowKind = c.on === null ? "warn" : c.on ? "ok" : "";
    const control = `${this._modeRow(c)}
      ${c.type === "notify_load" && this._isAdmin ? this._notifyPhones(c) : ""}
      <div class="row">
        <button class="toggle ${c.simulation ? "on" : ""}" data-sim="${c.simulation ? "on" : "off"}" data-entity="${esc(c.entities.simulation)}">
          <span class="knob"></span>${t.simulation}</button>
        <span class="help">${t.simulationHelp[c.simulation ? "on" : "off"]}</span>
      </div>
      ${this._simBox(c)}`;
    const flipped = !c.ev && !c.notify && Number(c.rules.off_below) > Number(c.rules.on_above);
    const rules = `${rule}
      ${flipped ? `<p class="help warn">${esc(t.offAboveOn(this._fmt(c.rules.on_above)))}</p>` : ""}
      ${c.ev ? `${this._evBar(c, false, evDay?.kind)}${this._evSunBox(c, evDay)}` : ""}
      ${c.entities.rules.on_above && ["switch_load", "climate_load", "heatpump_load"].includes(c.type)
        ? `<p class="preview" data-preview="${esc(c.id)}" ${this._previews?.[c.id] ? "" : "hidden"}>${svgIcon("solar")}<span>${esc(this._previews?.[c.id] || "")}</span></p>` : ""}`;
    const usage = `<div class="power">${esc(c.power_measured ? this._powerLine(c) : t.usageFixed)}
      ${c.suggestion && c.entities.rules.on_above && c.type !== "ev_load" ? `<button class="link" data-suggest="${esc(c.id)}">${t.suggest}</button>` : ""}</div>`;
    return `<div class="dlg-card" data-card-cfg="${esc(c.id)}">
      ${this._box(t.box.now, now, nowKind, c.simulation ? this._simPill() : "")}
      ${this._box(t.box.control, control)}
      ${this._box(t.box.rules, rules)}
      ${this._box(`${t.box.usage} (${this._usageSource(c)})`, usage)}
      ${this._box(t.box.linked, this._roles(c))}
    </div>`;
  }

  // A box with a heading; kind "ok" is a green result, "warn" an amber point of attention.
  _box(title, body, kind = "", right = "") {
    return `<section class="box ${kind}"><h3 class="box-h"><span>${esc(title)}</span>${right}</h3>${body}</section>`;
  }

  // From today's plan: when it will probably go on, or how long it probably stays on.
  _expected(c) {
    const t = this._t;
    const plan = this._data.plan;
    const a = plan?.appliances?.[c.id];
    if (!a || c.mode !== "auto" || c.type === "notify_load" || this._data.hub.paused) return "";
    const now = plan.now || "00:00";
    const left = (a.expected || []).filter(([, end]) => end > now);
    if (c.on) {
      const current = left.find(([start]) => start <= now);
      return current ? t.expect.stays(current[1]) : "";
    }
    const next = left[0];
    if (!next) return (a.expected || []).length || this._ranToday(c) ? t.expect.noneLeft : t.expect.none;
    return next[0] > now ? t.expect.on(next[0], next[1]) : t.expect.window(next[1]);
  }

  // Did it run today, for real or in simulation?
  _ranToday(c) {
    const today = this._data.energy?.today;
    const sim = today?.simulated?.[c.id];
    return (today?.appliances?.[c.id]?.kwh || 0) > 0.01 || ((sim?.sun || 0) + (sim?.other || 0)) > 0.01;
  }

  // The start time the window promises, for the check that the dashboard says the same.
  _expectStart(c) {
    const plan = this._data.plan;
    const a = plan?.appliances?.[c.id];
    if (!a || c.on || c.mode !== "auto") return "";
    const next = (a.expected || []).find(([, end]) => end > (plan.now || "00:00"));
    return next && next[0] > (plan.now || "") ? `<i hidden data-c="expect-start:${esc(c.id)}=${esc(next[0])}"></i>` : "";
  }

  // The rules as a checklist with the values of now: what is met, and what it still waits for.
  _checkList(c) {
    const checks = c.checks || [];
    if (!checks.length) return "";
    return `<ul class="checks">${checks.map((k) => `<li class="${k.ok ? "ok" : "no"}"><i aria-hidden="true">${k.ok ? "✓" : "✗"}</i><span>${esc(k.text)}</span></li>`).join("")}</ul>`;
  }

  // Where the usage comes from: the power sensor and its period, or the fixed power it counts with.
  _usageSource(c) {
    const t = this._t;
    const sensors = (c.data.power_sensors || []).map((e) => this._label(e)).join(", ");
    if (!c.power_measured || !sensors) return t.usageSrc.fixed(this._fmt(c.data.nominal_power_kw ?? 0.4));
    return c.profile ? t.usageSrc.measured(sensors, 14) : t.usageSrc.learning(sensors);
  }

  // What each linked entity does for HomeSaldo: it controls it, measures its power with it, or reads it.
  _roles(c) {
    const t = this._t;
    const d = c.data || {};
    const controls = [...(c.config.targets || []), d.charge_switch, d.mode_select, d.start_entity];
    const power = [...(d.power_sensors || [])];
    const reads = [d.outside_sensor, d.level_sensor, d.plug_sensor, d.busy_sensor, d.ready_sensor];
    const seen = new Set();
    const line = (label, list) => {
      const ids = list.filter((e) => e && !seen.has(e) && seen.add(e));
      return ids.length ? `<div class="role"><span>${esc(label)}</span><div class="targets">${ids.map((e) => this._ent(e)).join("")}</div></div>` : "";
    };
    return line(t.roles.controls, controls) + line(t.roles.power, power) + line(t.roles.reads, reads);
  }

  async _preview(el) {
    const t = this._t;
    const id = el.closest("[data-card-cfg]")?.dataset.cardCfg;
    const box = id && this.shadowRoot.querySelector(`[data-preview="${CSS.escape(id)}"]`);
    const value = parseFloat(String(el.value).replace(",", "."));
    if (!box || !Number.isFinite(value)) return;
    let result = null;
    try {
      result = await this._hass.callWS({ type: "homesaldo/preview", subentry_id: id, changes: { on_above: value } });
    } catch {
      return;
    }
    if (!result) return;
    const day = t.preview[result.day] || t.preview.today;
    const h = (v) => this._fmt(v, v % 1 ? 1 : 0);
    const spans = result.windows.map(([a, b]) => `${a}–${b}`).join(", ");
    const text = !result.hours ? t.preview.none(day, h(result.hours_now))
      : Math.abs(result.hours - result.hours_now) < 0.05 ? t.preview.same(day, h(result.hours))
      : t.preview.line(day, h(result.hours), spans, h(result.hours_now));
    this._previews = { ...(this._previews || {}), [id]: text };
    box.hidden = false;
    box.querySelector("span").textContent = text;
  }

  async _feedback(id, time, value) {
    const c = this._data.components.find((x) => x.id === id);
    const row = c?.history.find((h) => h.time === time);
    if (!row) return;
    const next = row.feedback === value ? null : value;
    row.feedback = next || undefined;
    this._render();
    try {
      await this._hass.callWS({ type: "homesaldo/feedback", subentry_id: id, time, value: next });
    } catch (err) {
      this._warn(err);
    }
    this._load();
  }

  _render_appliances() {
    const t = this._t;
    const add = this._isAdmin
      ? `<div class="actions"><button class="primary" data-add>${svgIcon("plus")}${t.add}</button>
          <button class="secondary" data-discover>${svgIcon("magnify")}${t.discover}</button></div>`
      : "";
    const discover = this._discover && this._isAdmin ? this._discoverCard() : "";
    return `${add}${discover}${this._data.components.length ? this._sunChart() + this._orderCard() : `<div class="card">${t.noAppliances}</div>`}`;
  }

  // Where the sun goes now: everything on one kW scale. Each appliance starts where the ones above it end
  // (what they take now) and needs its own block to start; past the sun line is what it is short.
  _sunChart() {
    const t = this._t;
    const st = t.sunChart;
    const hub = this._data.hub;
    const comps = this._data.components;
    const signal = hub.signal_kw === null || hub.signal_kw === undefined ? null : Math.max(0, Number(hub.signal_kw));
    const head = this._sect("solar", t.sect.sunNow, this._info("sunchart"));
    if (signal === null) return `<div class="card">${head}${this._helpText("sunchart", esc(st.help))}<p class="help">${esc(st.noSignal)}</p></div>`;
    const need = (c) => (c.type === "ev_load" ? Number(c.ev?.min_kw) || 0 : Number(c.rules?.on_above) || 0);
    const rows = comps.map((c) => {
      const off = Math.max(0, Number(c.claimed_before_kw) || 0);
      const take = Math.max(0, Number(c.claim_kw) || 0);
      return { c, off, take, need: need(c), runs: take > 0.01 };
    });
    const used = rows.reduce((sum, r) => sum + r.take, 0);
    const top = Math.max(signal, used, ...rows.map((r) => r.off + (r.runs ? r.take : r.need)), 1) * 1.04;
    const step = [0.5, 1, 2, 5, 10, 20].find((x) => top / x <= 5) || 50;
    const max = Math.ceil(top / step) * step;
    const pct = (v) => Math.min(100, Math.max(0, (v / max) * 100)).toFixed(2);
    const line = `<span class="sc-line" style="left:${pct(signal)}%"></span>`;
    const kw = (v) => this._fmt(v);
    const label = hub.control_signal === "grid_export" ? st.signalExport : st.signalSun;
    // Numbered like the list below: with Battery first, the home battery is number 1 and the appliances wait for it.
    const firstSoc = Number(hub.battery_first_soc) || 0;
    const batteryFirst = hub.has_battery && (firstSoc > 0 || hub.control_signal === "grid_export");
    const full = firstSoc > 0 && Number(hub.battery_soc) >= firstSoc;
    const battery = batteryFirst ? `<div class="sc-row fixed"><span class="sc-name"><b>1 ${esc(t.sect.battery)}</b>
        <small>${esc(firstSoc > 0 && !full ? st.battFirst(this._fmt(firstSoc, 0)) : st.battFull)}</small></span><span class="sc-track">${line}</span></div>` : "";
    const body = rows.map(({ c, off, take, need: n, runs }, i) => {
      let bars = "";
      let status;
      let cls = "";
      if (runs) {
        const wide = (take / max) * 100 > 14;
        bars = `<span class="sc-bar on" style="left:${pct(off)}%;width:${pct(take)}%">${wide ? kw(take) : ""}</span>`;
        // In simulation the sun is set aside for it, but it does not really run.
        status = c.on_simulated && !this._realOn(c) && !(c.power_kw > 0.01) ? st.would : c.type === "ev_load" ? st.charging : st.on;
        cls = "is-on";
      } else if (c.type === "notify_load" && c.notify?.sent_live) {
        status = st.sent;
        cls = "is-on";
      } else if (c.type === "ev_load" && c.ev?.plugged === false) {
        // No car, so it does not wait for sun and needs no room.
        status = st.away;
      } else if (n > 0) {
        const room = Math.max(0, signal - off);
        const short = off + n - signal;
        bars = `<span class="sc-bar avail" style="left:${pct(off)}%;width:${pct(Math.min(n, room))}%"></span>
          <span class="sc-need" style="left:${pct(off)}%;width:${pct(n)}%"></span>`;
        if (short > 0.05) {
          const from = Math.max(off, signal);
          bars += `<span class="sc-short" style="left:${pct(from)}%;width:${pct(off + n - from)}%"></span>`;
          status = st.short(kw(short));
          cls = "is-short";
        } else {
          status = st.waits;
        }
      } else {
        status = st.waits;
      }
      if (c.simulation) cls += " sim";
      if (c.mode !== "auto") status = this._modeNames(c)[c.mode] || c.mode;
      return `<button class="sc-row" data-open="${esc(c.id)}" title="${esc(c.reason || "")}">
        <span class="sc-name"><b>${i + 1 + (batteryFirst ? 1 : 0)} ${esc(c.name)}</b><small class="${cls.trim()}">${esc(status)}${c.simulation ? `<span class="simicon" title="${esc(t.simTitle)}">${svgIcon("flask")}</span>` : ""}</small></span>
        <span class="sc-track">${bars}${line}</span></button>`;
    }).join("");
    // What the rest of the house takes, and what is then left for the battery or the grid. With "What goes to the
    // grid" the house is already out of the number.
    const house = hub.control_signal === "grid_export" || hub.measured === false ? 0
      : Math.max(0, splitFlows(hub).H - comps.reduce((sum, c) => sum + Math.max(0, Number(c.power_kw) || 0), 0));
    const rest = Math.min(house, Math.max(0, signal - used));
    const free = Math.max(0, signal - used - rest);
    const ticks = [];
    for (let v = 0; v <= max + 1e-9; v += step) ticks.push(`<span style="left:${pct(v)}%">${this._fmt(v, step < 1 ? 1 : 0)}</span>`);
    return `<div class="card">${head}${this._helpText("sunchart", esc(st.help))}
      <div class="sc">
        <div class="sc-row fixed"><span class="sc-name"><b>${esc(label)}</b></span>
          <span class="sc-track"><span class="sc-bar sun" style="left:0;width:${pct(signal)}%">${kw(signal)} kW</span>${line}</span></div>
        ${battery}${body}
        ${house > 0.05 ? `<div class="sc-row fixed"><span class="sc-name"><b>${esc(st.rest)}</b><small>${kw(house)} kW</small></span>
          <span class="sc-track"><span class="sc-bar rest" style="left:${pct(Math.min(used, signal))}%;width:${pct(rest)}%"></span>${line}</span></div>` : ""}
        ${free > 0.05 ? `<div class="sc-row fixed"><span class="sc-name"><b>${esc(st.free)}</b><small>${kw(free)} kW ${esc(st.freeTo)}</small></span>
          <span class="sc-track"><span class="sc-bar free" style="left:${pct(used + rest)}%;width:${pct(free)}%"></span>${line}</span></div>` : ""}
        <div class="sc-row fixed sc-axis"><span class="sc-name"></span><span class="sc-ticks">${ticks.join("")}</span></div>
      </div>
      <div class="sc-legend"><span><i class="sw on"></i>${esc(st.legOn)}</span><span><i class="sw avail"></i>${esc(st.legAvail)}</span>
        <span><i class="sw short"></i>${esc(st.legShort)}</span></div></div>`;
  }

  // Who gets the sun first: drag the handle to change the order; the eye shows or hides a tile on the dashboard.
  // The order when the sun is short: (perhaps) the home battery, then the appliances. The chart above shows
  // what each gets now. A row opens the appliance's window.
  _orderCard() {
    const t = this._t;
    const hub = this._data.hub;
    const comps = this._data.components;
    const first = Number(hub.battery_first_soc) || 0;
    // With "Battery first", or when the rules look at export, the battery comes before the appliances.
    const batteryFirst = hub.has_battery && (first > 0 || hub.control_signal === "grid_export");
    // The battery takes surplus too, so it gets a number in the row: first, or after the appliances.
    const offset = batteryFirst ? 1 : 0;
    const batterySum = batteryFirst
      ? (first > 0 ? t.chain.batteryFirst((this._data.sources.battery_full_today ? t.st.upToToday : t.st.upTo)(this._fmt(first, 0)))
        : t.chain.batteryBefore)
      : t.chain.batteryAfter;
    const battery = hub.has_battery ? `<div class="chain-row fixed"><span class="cnode num">${batteryFirst ? 1 : comps.length + 1}</span>
      <div class="ctext"><span class="cname"><svg class="ic type" viewBox="0 0 24 24"><path d="${FLOW_ICONS.battery}"/></svg>
        <span class="name">${esc(t.sect.battery)}</span></span><span class="csum">${esc(batterySum)}</span></div></div>` : "";
    const rows = comps.map((c, i) => `<div class="order-row chain-row ${c.hidden ? "is-hidden" : ""}" data-order-id="${esc(c.id)}">
        <span class="cnode num">${i + 1 + offset}</span>
        <button class="ctext copen" data-open="${esc(c.id)}">
          <span class="cname"><svg class="ic type" viewBox="0 0 24 24"><path d="${FLOW_ICONS[c.type] || FLOW_ICONS.switch_load}"/></svg>
            <span class="name">${esc(c.name)}</span>
            ${c.simulation ? this._simPill() : ""}
            ${c.mode !== "auto" ? `<span class="chip manual">${esc(this._modeNames(c)[c.mode] || c.mode)}</span>` : ""}</span>
          <span class="csum">${esc(this._summary(c))}</span></button>
        ${this._isAdmin ? `<button class="eye" data-eye="${esc(c.id)}" data-visible="${c.hidden ? "0" : "1"}" title="${esc(c.hidden ? t.hiddenOnDash : t.showOnDash)}"
            aria-label="${esc(c.hidden ? t.hiddenOnDash : t.showOnDash)}" aria-pressed="${c.hidden ? "false" : "true"}">${svgIcon(c.hidden ? "eyeOff" : "eye")}</button>
          ${comps.length > 1 ? `<span class="handle" data-handle="${esc(c.id)}" tabindex="0" role="button" title="${esc(t.dragHint)}" aria-label="${esc(t.dragHint)}">${svgIcon("drag")}</span>` : ""}` : ""}
      </div>`).join("");
    return `<div class="card">${this._sect("order", t.sect.order)}<p class="help">${this._isAdmin ? t.orderHelp : t.orderHelpView}</p>
      <div class="chain">
        ${batteryFirst ? battery : ""}
        <div class="order-list">${rows}</div>
        ${batteryFirst ? "" : battery}
      </div></div>`;
  }

  // One line with the main numbers of an appliance, for the list.
  _summary(c) {
    const t = this._t;
    const r = c.rules || {};
    const kw = (key) => this._fmt(Number(r[key]));
    // Whole degrees without ",0".
    const deg = (key) => this._fmt(Number(r[key]), Number.isInteger(Number(r[key])) ? 0 : 1);
    const hours = `${(c.config.window_start || "08:00").slice(0, 5)}–${(c.config.window_end || "20:00").slice(0, 5)}`;
    if (c.type === "ev_load") {
      const unit = c.ev?.unit || "%";
      const full = Number(r.solar_max) >= Number(c.ev?.max || 100);
      return t.chain.ev(`${Math.round(Number(r.min_level))} ${unit}`, full ? t.chain.full : `${Math.round(Number(r.solar_max))} ${unit}`, wholeDay(c.config));
    }
    if (c.type === "climate_load") return c.config.hvac_mode === "auto"
      ? t.chain.climateAuto(deg("heat_setpoint"), deg("cool_setpoint"), kw("on_above"), hours)
      : t.chain.climate(c.config.hvac_mode === "heat", deg("setpoint"), kw("on_above"), hours);
    if (c.type === "heatpump_load") return t.chain.heatpump(deg("boost"), kw("on_above"), hours);
    if (c.type === "notify_load") return (c.notify?.remote ? t.chain.remote : t.chain.notify)(kw("on_above"), hours);
    return t.chain.switch(kw("on_above"), hours);
  }

  _saveOrder(ids) {
    // Show the new order at once; the next refresh confirms it.
    const byId = Object.fromEntries(this._data.components.map((x) => [x.id, x]));
    this._data.components = ids.map((id, i) => ({ ...byId[id], priority: i + 1 }));
    this._render();
    this._hass.callWS({ type: "homesaldo/order", ids }).catch((err) => this._warn(err)).then(() => setTimeout(() => this._load(), 300));
  }

  // Drag a row by its handle. Works with a mouse and on a touch screen.
  _orderDrag(handle, ev) {
    const row = handle.closest(".order-row");
    const rows = [...row.parentElement.querySelectorAll(".order-row")];
    const index = rows.indexOf(row);
    const step = row.offsetHeight;
    const startY = ev.clientY;
    let target = index;
    ev.preventDefault();
    handle.setPointerCapture?.(ev.pointerId);
    this._dragging = true;
    row.classList.add("dragging");
    const move = (e) => {
      const dy = Math.max(-index * step, Math.min((rows.length - 1 - index) * step, e.clientY - startY));
      row.style.transform = `translateY(${dy}px)`;
      target = index + Math.round(dy / step);
      rows.forEach((r, i) => {
        if (r === row) return;
        const shift = index < target && i > index && i <= target ? -step : index > target && i < index && i >= target ? step : 0;
        r.style.transform = shift ? `translateY(${shift}px)` : "";
      });
    };
    const up = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", up);
      handle.removeEventListener("pointercancel", up);
      this._dragging = false;
      const ids = rows.map((r) => r.dataset.orderId);
      if (target === index) return this._render();
      ids.splice(target, 0, ids.splice(index, 1)[0]);
      this._saveOrder(ids);
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", up);
    handle.addEventListener("pointercancel", up);
  }

  _discoverCard() {
    const t = this._t;
    const d = this._discover;
    const head = `<div class="comp-head"><span class="name">${t.discoverTitle}</span>
      <button class="link close" data-discover-close aria-label="${esc(t.close)}" title="${esc(t.close)}">×</button></div>`;
    if (d.loading) {
      return `<div class="card discover">${head}<p class="help">${t.discovering}</p>
        <div class="progress" role="progressbar" aria-label="${esc(t.discovering)}"><div></div></div></div>`;
    }
    if (d.error) return `<div class="card discover">${head}<p class="help">⚠ ${esc(d.error)}</p></div>`;
    const items = d.candidates
      .map((c, i) => {
        const p = c.profile;
        const line = c.type === "ev_load" ? t.evFound(c.data.solar_option)
          : p ? t.discoverLine(this._fmt(p.typical_kw), this._fmt(p.on_share * 100, 0), this._fmt(p.kwh_per_day)) : "";
        return `<div class="sug"><svg class="sug-i" viewBox="0 0 24 24"><path d="${FLOW_ICONS[c.type] || FLOW_ICONS.switch_load}"/></svg>
          <div class="sug-t"><b>${esc(c.name)}</b> <span class="type">${esc(this._typeName(c))}</span>
            <div class="help">${esc(line)}</div>${c.shared_unit ? `<div class="help">${t.sharedUnit}</div>` : ""}</div>
          <div class="sug-a"><button class="primary small" data-sug-add="${i}">${t.addThis}</button>
            <button class="link" data-sug-never="${i}">${t.never}</button></div></div>`;
      })
      .join("");
    return `<div class="card discover">${head}<p class="help">${t.discoverHelp}</p>${items || `<p>${t.discoverNone}</p>`}
      ${d.ignored ? `<button class="link" data-discover-reset>${t.discoverShowIgnored(d.ignored)}</button>` : ""}</div>`;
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

  _render_plan() {
    const t = this._t;
    // Today, or tomorrow from tomorrow's forecast.
    const isTomorrow = this._planDay === "tomorrow" && !!this._data.plan_tomorrow;
    const plan = isTomorrow ? this._data.plan_tomorrow : this._data.plan;
    this._tlPlan = plan;
    const comps = this._data.components;
    if (!plan) return `<div class="card">${t.noData}</div>`;
    const W = Math.round(Math.max(320, Math.min(1700, this._innerW())));
    const left = W < 500 ? 112 : 150, right = 14, top = 24, chartH = W < 500 ? 110 : 170, rowH = W < 500 ? 26 : 30;
    const minutes = (hm) => { if (!hm) return null; const [h, m] = hm.split(":").map(Number); return h * 60 + m; };
    const x = (min) => left + ((W - left - right) * Math.max(0, Math.min(1440, min))) / 1440;
    const f = (v) => v.toFixed(1);
    // The scale follows the sun and, by day, the house use, so sun and house compare on one scale.
    // Only at night (a car charging, say) the house line may be cut off at the top.
    // The grey line is the rest of the house: without what the appliances below use themselves,
    // so a car charging at 11 kW does not flatten the sun or swallow the surplus.
    const S = plan.samples.map((p) => ({ ...p, r: this._restKw(p) }));
    const dayHouse = S.filter((p) => (p.s || 0) > 0.02).map((p) => p.r || 0);
    const peak = Math.max(1, ...plan.forecast.map((p) => p[1]), ...S.map((p) => p.s || 0), ...dayHouse) * 1.1;
    const y = (kw) => top + chartH - (chartH * kw) / peak;
    // One line per row: the home battery first (it gets the sun first), then the appliances in order.
    const lines = [
      ...(plan.battery ? [{ name: t.st.battery, allowed: [], expected: plan.battery.expected, ran: (p) => (p.b || 0) > 0.05, sim: () => false, cls: "tl-batt",
        more: this._data.sources.battery_soc || this._data.sources.battery_power }] : []),
      ...comps.map((c) => {
        const a = plan.appliances[c.id] || { allowed: [], expected: [] };
        return { id: c.id, name: c.name, allowed: a.allowed, expected: a.expected, ran: (p) => !!(p.a && p.a[c.id] > 0.05),
          sim: (p) => (p.sim || []).includes(c.id), cls: "tl-ran" };
      }),
    ];

    // Hour grid and labels.
    let grid = "";
    for (let h = 0; h <= 24; h += W < 500 ? 6 : 3) {
      grid += `<line x1="${f(x(h * 60))}" x2="${f(x(h * 60))}" y1="${top}" y2="${top + chartH + 8 + lines.length * rowH}" class="tl-grid"/>
        <text x="${f(x(h * 60))}" y="${top + chartH + 4 + lines.length * rowH + 16}" class="tl-hour">${String(h).padStart(2, "0")}</text>`;
    }
    // The room-for-the-sun band, sunrise and sunset.
    let marks = "";
    if (plan.night && plan.night[0]) {
      marks += `<rect x="${f(x(minutes(plan.night[0])))}" y="${top}" width="${f(x(minutes(plan.night[1])) - x(minutes(plan.night[0])))}" height="${chartH}" class="tl-night"><title>${t.leg.night}</title></rect>`;
    }
    // The sun that came: a filled area; the forecast: a dashed line; the house: a grey line.
    // Where the sun is above the house, that is solar surplus: green.
    const fc = plan.forecast.map(([hm, kw]) => [minutes(hm) + 30, kw]);
    const area = fc.length
      ? `<path class="tl-fc" d="M${f(x(fc[0][0] - 30))},${f(y(0))} ${fc.map(([m, kw]) => `L${f(x(m))},${f(y(kw))}`).join(" ")} L${f(x(fc[fc.length - 1][0] + 30))},${f(y(0))}"/>` : "";
    const val = (p, key) => Math.min(Math.max(0, p[key] || 0), peak);
    const line = (key, cls) => S.length ? `<path class="${cls}" d="${S.map((p, i) => `${i ? "L" : "M"}${f(x(p.m))},${f(y(val(p, key)))}`).join(" ")}"/>` : "";
    const sunArea = S.length
      ? `<path class="tl-sunarea" d="M${f(x(S[0].m))},${f(y(0))} ${S.map((p) => `L${f(x(p.m))},${f(y(val(p, "s")))}`).join(" ")} L${f(x(S[S.length - 1].m))},${f(y(0))} Z"/>` : "";
    const surplus = S.length
      ? `<path class="tl-surplus" d="M${S.map((p) => `${f(x(p.m))},${f(y(Math.max(val(p, "s"), val(p, "r"))))}`).join(" L")} L${[...S].reverse().map((p) => `${f(x(p.m))},${f(y(val(p, "r")))}`).join(" L")} Z"/>` : "";
    const now = minutes(plan.now);
    let rows = "";
    lines.forEach((l, i) => {
      const yy = top + chartH + 10 + i * rowH;
      const name = l.name.length > (W < 500 ? 16 : 20) ? `${l.name.slice(0, W < 500 ? 15 : 19)}…` : l.name;
      // A tap on a row opens that appliance (or the battery in Home Assistant).
      const open = l.id ? `data-open="${esc(l.id)}"` : l.more ? `data-more="${esc(l.more)}"` : "";
      rows += `<g class="tl-row ${open ? "tap" : ""}" ${open}><rect x="0" y="${yy}" width="${W}" height="${rowH}" class="tl-rowbg"/>
        <text x="${left - 8}" y="${yy + 15}" class="tl-name">${esc(name)}</text>`;
      for (const [s0, e0] of l.allowed) rows += `<rect x="${f(x(minutes(s0)))}" y="${yy + 4}" width="${f(Math.max(1, x(minutes(e0)) - x(minutes(s0))))}" height="16" rx="4" class="tl-allowed"/>`;
      for (const [s0, e0] of l.expected) rows += `<rect x="${f(x(minutes(s0)))}" y="${yy + 4}" width="${f(Math.max(1, x(minutes(e0)) - x(minutes(s0))))}" height="16" rx="4" class="tl-expected${l.cls === "tl-batt" ? " batt" : ""}"/>`;
      // What it really used (or would have used, in simulation), per 5 minutes.
      let run = null;
      const flush = (endMin) => { if (run) { rows += `<rect x="${f(x(run.start))}" y="${yy + 7}" width="${f(Math.max(2, x(endMin) - x(run.start)))}" height="10" rx="3" class="${run.sim ? "tl-sim" : l.cls}"/>`; run = null; } };
      for (const p of plan.samples) {
        const ran = l.ran(p) ? "ran" : l.sim(p) ? "sim" : null;
        if (ran && (!run || run.sim !== (ran === "sim"))) { flush(p.m); run = { start: p.m, sim: ran === "sim" }; }
        if (!ran) flush(p.m);
      }
      flush(now);
      rows += "</g>";
    });
    const nowLine = now !== null ? `<line x1="${f(x(now))}" x2="${f(x(now))}" y1="${top - 6}" y2="${top + chartH + 8 + lines.length * rowH}" class="tl-now"/>
      <text x="${f(x(now))}" y="${top - 8}" class="tl-nowl">${t.leg.now} ${esc(plan.now)}</text>` : "";
    const kwLabel = `<text x="${left - 8}" y="${top + 10}" class="tl-name">${this._fmt(peak)} kW</text><text x="${left - 8}" y="${top + chartH}" class="tl-name">0</text>`;
    const H = top + chartH + 10 + lines.length * rowH + 26;
    this._tlGeo = { W, H, left, right, top };
    const hover = `<line class="tl-hover" x1="0" x2="0" y1="${top}" y2="${top + chartH + 8 + lines.length * rowH}" visibility="hidden"/>`;
    const svg = `<div class="tlwrap"><svg class="timeline" viewBox="0 0 ${W} ${H}" style="max-width:${W}px">${grid}${marks}${sunArea}${surplus}${area}${line("r", "tl-house")}${rows}${nowLine}${kwLabel}${hover}</svg>
      <div class="tltip" hidden></div></div>`;
    // A swatch and its word stay together when the legend wraps (on a phone).
    const lg = (cls, label) => `<span class="lgi"><span class="sw ${cls}"></span>${label}</span>`;
    // The main swatches only; the rest is in the explanation behind the (i).
    const measured = isTomorrow ? "" : lg("sun", t.leg.sun) + lg("surplus", t.leg.surplus) + lg("house", t.leg.house);
    // The grey block in the graph and the dashed bars are only explained when they are there.
    const room = plan.night && plan.night[0] ? lg("night", t.leg.night) : "";
    const probably = lines.some((l) => l.expected.length) ? lg("expected", t.leg.expected) : "";
    const legend = `<div class="legend3">${lg("fc", t.leg.forecast)}${measured}${room}${probably}${isTomorrow ? "" : lg("ran", t.leg.ran)}</div>`;
    const source = t.forecastSource[plan.forecast_source || "none"];
    const bat = plan.battery;
    const batteryText = bat ? `${bat.expected.length && bat.left_kwh > 0.05
      ? (isTomorrow ? t.batteryTomorrow : t.batteryNext)(bat.expected.map(([s0, e0]) => `${s0}–${e0}`).join(", "), this._fmt(bat.left_kwh), bat.first_soc ? this._fmt(bat.first_soc, 0) : "")
      : isTomorrow ? t.batteryNoneTomorrow : t.batteryNone}${bat.today ? this._batteryToday(bat.today) : ""}` : "";
    const batteryRow = bat ? `<tr><th>${esc(t.st.battery)}</th><td>${esc(bat.expected.length && bat.left_kwh > 0.05
      ? bat.expected.map(([s0, e0]) => `${s0}–${e0}`).join(", ") : "–")}</td><td class="nn-i">${this._info("planbattery")}</td></tr>
      ${this._helpOpen?.has("planbattery") ? `<tr class="nn-help"><td colspan="3"><p class="help">${esc(batteryText)}</p></td></tr>` : ""}` : "";
    // One line per appliance; the ones with the same "no sun" line share it.
    const planRows = [];
    for (const c of comps) {
      const a = plan.appliances[c.id] || { expected: [] };
      const w = a.expected.map(([s0, e0]) => `${s0}–${e0}`).join(", ");
      // One that already ran today did get sun: then there is none left, not none at all.
      const kind = w ? "" : isTomorrow ? "tomorrow" : this._ranToday(c) ? "more" : "today";
      const text = w ? "" : { tomorrow: t.nothingTomorrow, more: t.nothingMore, today: t.nothingToday }[kind];
      const same = kind && planRows.find((r) => r.kind === kind);
      if (same) same.comps.push(c);
      else planRows.push({ comps: [c], text, none: !w, kind });
    }
    // A tidy table: who, and when it probably gets sun.
    // A shared "no sun" line lists many names: names and text then go under each other, so nothing
    // runs off a phone screen.
    const names = (r) => r.comps.map((c) => `<b class="openable" data-open="${esc(c.id)}">${esc(c.name)}</b>`).join(", ");
    const next = `<h4 class="tblh">${esc(t.planTable)}</h4><table class="nexttbl">${batteryRow}${planRows.map((r) => r.none
      ? `<tr><td colspan="3">${names(r)}<div class="help">${esc(r.text)}</div></td></tr>`
      : `<tr><th>${names(r)}</th><td colspan="2">${esc((plan.appliances[r.comps[0].id]?.expected || []).map(([s0, e0]) => `${s0}–${e0}`).join(", "))}</td></tr>`).join("")}</table>`;
    const daySeg = this._data.plan_tomorrow ? `<span class="segs">${["today", "tomorrow"].map((d) => `<button class="seg ${(isTomorrow ? "tomorrow" : "today") === d ? "active" : ""}" data-planday="${d}">
      ${svgIcon(d === "today" ? "cal" : "clock")}${d === "today" ? t.sect.today : t.sect.tomorrow}</button>`).join("")}</span>` : "";
    const help = isTomorrow ? (plan.forecast.length ? t.planHelpTomorrow : t.planNoTomorrow) : t.planHelp;
    const today = `<div class="card">${this._sect("plan", isTomorrow ? t.sect.tomorrow : t.sect.today, this._info("plan") + daySeg)}
      ${this._helpText("plan", `${help} ${esc(source)} ${t.legMore}`)}${svg}${legend}${next}</div>`;

    // Simulation report and own sun per appliance stay: they are about HomeSaldo itself.
    const energy = this._data.energy || { today: null, days: [] };
    const simRows = comps
      .filter((c) => c.simulation)
      .map((c) => {
        const summary = this._trialHead(c);
        const live = this._isAdmin && c.entities.simulation ? `<button class="${c.live_ready ? "primary small" : "link"}" data-go-live="${esc(c.id)}">${t.goLive}</button>` : "";
        return `<div class="simrow"><b>${esc(c.name)}</b>${c.live_ready ? `<span class="rdy">${esc(t.readyLive)}</span>` : ""}<span class="help" data-c="trial-sun:${esc(c.id)}=${summary.days}|${summary.sun}">${esc(summary.text)}</span>${live}</div>`;
      }).join("");
    const simCard = simRows ? `<div class="card">${this._sect("sim", t.sect.report)}${simRows}</div>` : "";
    const d = energy.today;
    const fr = t.flowRing;
    const ownRows = comps.map((c) => {
      const a = d?.appliances?.[c.id];
      if (!a || a.kwh < 0.01) return "";
      const total = tenths(a.kwh);
      const split = shareTenths(total, [a.sun || 0, a.battery || 0, Math.max(0, a.kwh - (a.sun || 0) - (a.battery || 0))]);
      const parts = [["sun", split[0], fr.from.sun, "s-sun", "sun"], ["battery", split[1], fr.from.battery, "s-battout", "battery"], ["grid", split[2], fr.from.grid, "s-grid", "grid"]];
      const val = (n) => this._fmt(n / 10);
      return `<tr><td><b>${esc(c.name)}</b>${c.simulation ? this._simPill() : ""}</td><td class="num" data-c="own-${esc(c.id)}=${val(total)}">${val(total)} kWh</td>
        <td class="barcell"><div class="sb-bar">${parts.map(([, v, , cls]) => (v > 0 && total
          ? `<i class="${cls}" style="width:${((100 * v) / total).toFixed(1)}%"></i>` : "")).join("")}</div></td>
        <td>${this._legendOf({ prefix: `own-${c.id}`, parts }, "kWh")}</td></tr>`;
    }).join("");
    const ownCard = ownRows ? `<div class="card">${this._sect("solar", t.sect.ownSun)}<table>${ownRows}</table></div>` : "";
    return `${today}${simCard}${ownCard}`;
  }

  // Pointer over the timeline: a line and a small card with what happened at that minute.
  _tlPoint(clientX) {
    const svg = this.shadowRoot.querySelector("svg.timeline");
    const g = this._tlGeo;
    if (!svg || !g || clientX === null) {
      this._tlMin = null;
    } else {
      const r = svg.getBoundingClientRect();
      const min = ((((clientX - r.left) * g.W) / r.width - g.left) / (g.W - g.left - g.right)) * 1440;
      this._tlMin = min < 0 || min > 1440 ? null : Math.min(1439, Math.round(min));
    }
    this._tlShow();
  }

  _tlShow() {
    const root = this.shadowRoot;
    const svg = root.querySelector("svg.timeline");
    const line = root.querySelector(".tl-hover");
    const tip = root.querySelector(".tltip");
    const plan = this._tlPlan || this._data?.plan;
    const g = this._tlGeo;
    if (!svg || !line || !tip || !plan || !g) return;
    const min = this._tlMin;
    if (min === null || min === undefined) {
      line.setAttribute("visibility", "hidden");
      tip.hidden = true;
      return;
    }
    const t = this._t;
    const xx = g.left + ((g.W - g.left - g.right) * min) / 1440;
    line.setAttribute("x1", xx.toFixed(1));
    line.setAttribute("x2", xx.toFixed(1));
    line.setAttribute("visibility", "visible");
    let p = null;
    let best = 8;
    for (const sample of plan.samples) {
      const d = Math.abs(sample.m - min);
      if (d < best) [best, p] = [d, sample];
    }
    const hour = Math.floor(min / 60);
    const fc = plan.forecast.find(([hm]) => Number(hm.split(":")[0]) === hour);
    const num = (v) => typeof v === "number" && Number.isFinite(v);
    // The same swatches as in the legend, so each number points at its line.
    const rows = [];
    if (p && num(p.s)) rows.push([t.tl.sun, `${this._fmt(p.s)} kW`, "sun"]);
    if (fc) rows.push([t.tl.forecast, `${this._fmt(fc[1])} kW`, "fc"]);
    const rest = p ? this._restKw(p) : null;
    if (num(rest)) rows.push([t.tl.house, `${this._fmt(rest)} kW`, "house"]);
    if (p && num(p.s) && num(rest)) rows.push([t.tl.surplus, `${this._fmt(Math.max(0, p.s - rest))} kW`, "surplus"]);
    if (p && num(p.b) && Math.abs(p.b) > 0.05) rows.push([t.st.battery, `${p.b > 0 ? t.charging : t.discharging} ${this._fmt(Math.abs(p.b))} kW`, "batt"]);
    const comps = this._data.components;
    const on = p ? comps.filter((c) => p.a && p.a[c.id] > 0.05) : [];
    const sim = p ? comps.filter((c) => (p.sim || []).includes(c.id) && !on.includes(c)) : [];
    // Each appliance that ran, with what it used: together with the rest of the house that is the whole house.
    for (const c of on) rows.push([c.name, `${this._fmt(p.a[c.id])} kW`, "ran"]);
    if (sim.length) rows.push([t.tl.sim, sim.map((c) => c.name).join(", "), "sim"]);
    const time = `${String(hour).padStart(2, "0")}:${String(min % 60).padStart(2, "0")}`;
    tip.innerHTML = `<b class="tt">${time}</b>${rows.map(([k, v, cls]) => `<div><span><i class="sw ${cls}"></i>${esc(k)}</span><b>${esc(v)}</b></div>`).join("")}
      ${rows.length ? "" : `<span class="help">${esc(t.tl.nothing)}</span>`}`;
    tip.hidden = false;
    const wrap = tip.parentElement.getBoundingClientRect();
    const r = svg.getBoundingClientRect();
    const px = r.left - wrap.left + (xx * r.width) / g.W;
    const tw = tip.offsetWidth;
    tip.style.left = `${px + 14 + tw > wrap.width ? Math.max(0, px - 14 - tw) : px + 14}px`;
    tip.style.top = `${(g.top * r.height) / g.H}px`;
  }

  _render_settings() {
    if (this._form?.kind !== "sources") {
      const s = this._data.sources;
      this._sourcesDraft = {
        solar_sensors: [...s.solar], grid_sensor: s.grid, grid_import_positive: s.import_positive,
        control_signal: s.control_signal || "solar_power", battery_soc_sensor: s.battery_soc || "",
        battery_power_sensor: s.battery_power || "", battery_charge_positive: s.battery_charge_positive,
        battery_first_soc: s.battery_first_soc ?? 0, battery_full_today: !!s.battery_full_today,
        battery_capacity_kwh: s.battery_capacity_kwh ?? 0, battery_max_kw: s.battery_max_kw ?? "", battery_full_margin: s.battery_full_margin ?? 70, pause_entity: s.pause_entity || "", notify_default: [...(s.notify_default || [])], night_remainder: !!s.night_remainder, night_keep_soc: s.night_keep_soc ?? 30,
        night_forecast_sensor: s.night_forecast_sensor || "", night_refill_kwh: s.night_refill_kwh ?? 10, night_minutes: s.night_minutes ?? 120,
        language: s.language || "auto",
        price_sensor: s.price_sensor || "", price_buy: s.price_buy ?? "", price_sell_sensor: s.price_sell_sensor || "",
        price_sell: s.price_sell ?? "", cheap_below: s.cheap_below ?? "",
      };
      return this._sourcesForm(this._sourcesDraft);
    }
    return this._sourcesForm(this._form.data);
  }

  // Per day, newest first; the chips show one appliance at a time.
  _render_logbook() {
    const t = this._t;
    const comps = this._data.components.filter((c) => c.history.length);
    if (!comps.length) return `<div class="card">${t.logEmpty}</div>`;
    if (this._logFilter && !comps.some((c) => c.id === this._logFilter)) this._logFilter = null;
    const filter = this._logFilter;
    const rows = [];
    for (const c of comps) if (!filter || c.id === filter) for (const h of c.history) rows.push({ ...h, id: c.id, name: c.name });
    rows.sort((a, b) => (a.time < b.time ? 1 : -1));
    const lang = this._t === TEXTS.nl ? "nl-NL" : "en-GB";
    const chips = comps.length > 1
      ? `<div class="chips logf">${[["", t.log.all], ...comps.map((c) => [c.id, c.name])]
        .map(([id, name]) => `<button type="button" class="pchip ${(filter || "") === id ? "on" : ""}" data-logf="${esc(id)}" aria-pressed="${(filter || "") === id}">${esc(name)}</button>`)
        .join("")}</div>` : "";
    const today = new Date();
    const yesterday = new Date(today);
    yesterday.setDate(today.getDate() - 1);
    let html = "";
    let day = "";
    for (const r of rows) {
      const when = new Date(r.time);
      if (when.toDateString() !== day) {
        if (day) html += "</table>";
        day = when.toDateString();
        const label = day === today.toDateString() ? t.log.today : day === yesterday.toDateString() ? t.log.yesterday
          : when.toLocaleDateString(lang, { weekday: "long", day: "numeric", month: "long" });
        html += `<h3 class="dayh">${esc(label)}</h3><table class="logt">`;
      }
      const time = when.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
      html += `<tr><td class="when">${esc(time)}</td>
        ${filter ? "" : `<td class="who"><b class="openable" data-open="${esc(r.id)}">${esc(r.name)}</b></td>`}
        <td><span class="ldot ${r.on ? "on" : ""}"></span>${r.simulated ? `<span class="simicon" title="${esc(t.simTitle)}">${svgIcon("flask")}</span>` : ""}${esc(r.reason)}</td>
        <td class="fbcell">${r.simulated ? this._thumbs(r) : ""}</td></tr>`;
    }
    return `<div class="card">${chips}${html}</table></div>`;
  }

  // Would you have wanted this? Two thumbs on a simulated decision; only an admin can give them.
  _thumbs(r) {
    const t = this._t;
    const thumb = (value, icon) => (this._isAdmin || r.feedback === value
      ? `<button class="thumb ${r.feedback === value ? "on" : ""}" data-fb="${value}" data-fbid="${esc(r.id)}" data-fbtime="${esc(r.time)}"
          title="${esc(t.fb[value])}" aria-label="${esc(t.fb[value])}" aria-pressed="${r.feedback === value}" ${this._isAdmin ? "" : "disabled"}>${icon}</button>` : "");
    return `<span class="thumbs">${thumb("up", "👍")}${thumb("down", "👎")}</span>`;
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
    this._pickFilters = this._pickFilters || {};
    this._pickFilters[field] = filter;
    const states = this._hass.states;
    const chip = (v, i) => `<span class="chip-e ${states[v] ? "" : "gone"}" title="${esc(v)}">
      <button class="chip-name" data-more="${esc(v)}">${esc(this._label(v))}</button>
      <span class="chip-v">${esc(states[v] ? this._stateText(v) : this._t.gone)}</span>
      <button class="x" ${multiple ? `data-chip-remove="${field}" data-index="${i}"` : `data-chip-clear="${field}"`} aria-label="×">×</button></span>`;
    if (this._pickerReady) {
      if (!multiple) {
        return `<div class="field"><span>${label}</span><div class="pick" data-pick="${field}" data-value="${esc(value || "")}"></div></div>`;
      }
      return `<div class="field"><span>${label}</span><div class="chips">${(value || []).map(chip).join("")}</div>
        <div class="pick" data-pick="${field}" data-multiple="1"></div></div>`;
    }
    // Without Home Assistant's picker: a field with suggestions by name.
    const list = `dl-${field}`;
    const datalist = `<datalist id="${list}">${this._entities(filter)}</datalist>`;
    if (!multiple) {
      return value
        ? `<div class="field"><span>${label}</span><div class="chips">${chip(value, 0)}</div></div>`
        : `<label class="field"><span>${label}</span>
        <input list="${list}" data-field="${field}" value="" placeholder="${esc(this._t.pick)}">${datalist}</label>`;
    }
    return `<div class="field"><span>${label}</span><div class="chips">${(value || []).map(chip).join("")}</div>
      <div class="addrow"><input list="${list}" data-chip-input="${field}" placeholder="${esc(this._t.pick)}">${datalist}
      <button class="link" data-chip-add="${field}">${this._t.f.addEntity}</button></div></div>`;
  }

  _listField(field, label, value, options) {
    const list = `dl-${field}`;
    const chips = (value || [])
      .map((v, i) => `<span class="chip-e"><code class="more" data-more="${esc(v)}" title="${esc(this._t.openEntity)}">${esc(v)}</code><button class="x" data-chip-remove="${field}" data-index="${i}">×</button></span>`)
      .join("");
    return `<div class="field"><span>${label}</span><div class="chips">${chips}</div>
      <div class="addrow"><input list="${list}" data-chip-input="${field}" placeholder="notify.…">
      <datalist id="${list}">${options.map((o) => `<option value="${esc(o)}"></option>`).join("")}</datalist>
      <button class="link" data-chip-add="${field}">${this._t.f.addEntity}</button></div></div>`;
  }

  // The phones with the Home Assistant app, by the name of their device.
  _phones() {
    const slug = (x) => String(x || "").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
    const devices = Object.values(this._hass.devices || {});
    return Object.keys(this._hass.services?.notify || {})
      .filter((n) => n.startsWith("mobile_app_"))
      .sort()
      .map((n) => {
        const suffix = n.slice("mobile_app_".length);
        const device = devices.find((d) => slug(d.name_by_user) === suffix || slug(d.name) === suffix);
        return { id: `notify.${n}`, name: device ? device.name_by_user || device.name : suffix.replace(/_/g, " ") };
      });
  }

  _phoneName(id) {
    return this._phones().find((p) => p.id === id)?.name || String(id).replace(/^notify\.(mobile_app_)?/, "").replace(/_/g, " ");
  }

  // Who gets the notifications of this appliance, right in the appliance: one tap per phone.
  _notifyPhones(c) {
    const t = this._t;
    const own = c.data.notify_services || [];
    const active = new Set(own.length ? own : this._data.sources.notify_default || []);
    const chips = this._phones().map((p) => `<button type="button" class="pchip ${active.has(p.id) ? "on" : ""}" data-nphone="${esc(c.id)}"
        data-value="${esc(p.id)}" title="${esc(p.id)}" aria-pressed="${active.has(p.id)}">${svgIcon(active.has(p.id) ? "check" : "phone")}${esc(p.name)}</button>`).join("");
    const note = own.length ? `<button class="link" data-nphone-reset="${esc(c.id)}">${t.backToStandard}</button>`
      : `<span class="help">${t.usingStandard}</span>`;
    return `<div class="nphones"><span class="help">${t.notifyTo}</span><div class="chips">${chips || `<span class="help">${t.noPhones}</span>`}</div>${note}</div>
      ${this._testButton(c.id)}`;
  }

  // A test notification to the phones shown, so you know they are right before the sun is there.
  _testButton(key) {
    const t = this._t;
    const msg = this._testMsg?.key === key ? this._testMsg.text : "";
    return `<div class="ntest"><button type="button" class="secondary small" data-ntest="${esc(key)}">${svgIcon("send")}${t.testSend}</button>
      ${msg ? `<span class="help">${esc(msg)}</span>` : ""}</div>`;
  }

  async _sendTest(key) {
    const t = this._t;
    let services;
    if (key === "default") services = this._sourcesDraft?.notify_default || this._data.sources.notify_default || [];
    else {
      const c = this._data.components.find((x) => x.id === key);
      const own = c?.data.notify_services || [];
      services = own.length ? own : this._data.sources.notify_default || [];
    }
    const show = (text) => {
      this._testMsg = { key, text };
      this._render();
    };
    if (!services.length) return show(t.testNone);
    show(t.testSending);
    try {
      const result = await this._hass.callWS({ type: "homesaldo/notify/test", services });
      const names = (list) => list.map((id) => this._phoneName(id)).join(", ");
      show([result.sent.length ? t.testSent(names(result.sent)) : "", result.failed.length ? t.testFailed(names(result.failed)) : ""]
        .filter(Boolean).join(" "));
    } catch (err) {
      show(`⚠ ${this._errText(err)}`);
    }
  }

  async _patchPhones(id, list) {
    const c = this._data.components.find((x) => x.id === id);
    if (c) c.data = { ...c.data, notify_services: list };
    this._render();
    try {
      await this._hass.callWS({ type: "homesaldo/appliance/patch", subentry_id: id, data: { notify_services: list } });
    } catch (err) {
      this._warn(err);
    }
    setTimeout(() => this._load(), 800);
  }

  _phoneField(field, label, value, help = "") {
    const chosen = new Set(value || []);
    const phones = this._phones();
    const extra = [...chosen].filter((v) => !phones.some((p) => p.id === v)).map((v) => ({ id: v, name: this._phoneName(v) }));
    const chips = [...phones, ...extra].map((p) => `<button type="button" class="pchip ${chosen.has(p.id) ? "on" : ""}" data-phone="${field}"
        data-value="${esc(p.id)}" title="${esc(p.id)}" aria-pressed="${chosen.has(p.id)}">${svgIcon(chosen.has(p.id) ? "check" : "phone")}${esc(p.name)}</button>`).join("");
    return `<div class="field"><span>${label}</span><div class="chips">${chips || `<span class="help">${this._t.noPhones}</span>`}</div>
      ${help ? `<span class="help">${help}</span>` : ""}</div>`;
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
    const isEv = d.component_type === "ev_load";
    const levelOk = (id, st) => id.startsWith("sensor.") && ["%", "km", "mi"].includes(st.attributes.unit_of_measurement);
    const kwh = (id, st) => id.startsWith("sensor.") && ["kWh", "Wh"].includes(st.attributes.unit_of_measurement);
    const options = this._hass.states[d.mode_select]?.attributes?.options || [];
    const optionField = (field, label) =>
      options.length ? this._selectField(field, label, d[field], options.map((o) => [o, o])) : this._textField(field, label, d[field]);
    const evFields = () =>
      this._entityField("level_sensor", f.level_sensor, d.level_sensor, levelOk, false) +
      this._entityField("mode_select", f.mode_select, d.mode_select, (id) => id.startsWith("select."), false) +
      (d.mode_select ? `<div class="two">${optionField("solar_option", f.solar_option)}${optionField("full_option", f.full_option)}</div>` : "") +
      this._entityField("charge_switch", f.charge_switch, d.charge_switch, (id) => id.startsWith("switch."), false);
    const evNow = this._data.components.find((x) => x.id === this._form?.subentry_id)?.ev?.min_kw;
    const evAdvanced = () =>
      this._textField("level_max", f.level_max, d.level_max, "number", "1") +
      this._textField("solar_min_kw", f.solar_min_kw, d.solar_min_kw, "number", "0.1") +
      `<p class="help">${esc(t.solarMinHelp(this._fmt(Number(evNow) || Number(d.solar_min_kw) || 1.4)))}</p>` +
      this._entityField("plug_sensor", f.plug_sensor, d.plug_sensor, (id) => id.startsWith("binary_sensor.") || id.startsWith("sensor."), false) +
      `<div class="two">${this._entityField("forecast_today", f.forecast_today, d.forecast_today, kwh, false)}
        ${this._entityField("forecast_tomorrow", f.forecast_tomorrow, d.forecast_tomorrow, kwh, false)}</div>`;
    const isNotify = d.component_type === "notify_load";
    const notifyFields = () =>
      this._entityField("busy_sensor", f.busy_sensor, d.busy_sensor,
        // On/off, a power, or a sensor without a unit: the program state of the machine.
        (id, st) => id.startsWith("binary_sensor.") || (id.startsWith("sensor.") && ["W", "kW", "", undefined, null].includes(st.attributes.unit_of_measurement)), false) +
      this._textField("run_hours", f.run_hours, d.run_hours, "number", "0.5") +
      this._entityField("start_entity", f.start_entity, d.start_entity,
        (id) => ["button.", "input_button.", "script.", "switch."].some((p) => id.startsWith(p)), false) +
      // Only with a start button: when it may start, and the latest time.
      (d.start_entity ? this._entityField("ready_sensor", f.ready_sensor, d.ready_sensor, (id) => id.startsWith("binary_sensor."), false) +
      `<div class="two">${this._textField("latest_start", f.latest_start, (d.latest_start || "").slice(0, 5), "time")}<div></div></div>` +
      `<p class="help">${esc(t.remoteHelp)}</p>` : "");
    const notifyAdvanced = () =>
      this._phoneField("notify_services", f.notify_services_own.split(" (")[0], d.notify_services || [], t.phonesOwnHelp) +
      this._entityField("forecast_today", f.forecast_today, d.forecast_today, kwh, false) +
      `<div class="two">${this._textField("morning_time", f.morning_time, (d.morning_time || "").slice(0, 5), "time")}<div></div></div>` +
      this._checkField("morning", f.morning, d.morning !== false);
    const typeFields = isNotify
      ? notifyFields()
      : isEv
      ? evFields()
      : d.component_type === "heatpump_load"
        ? this._entityField("target_entities", f.thermostat, d.target_entities, (id) => id.startsWith("climate."), true) +
          `<p class="help">${t.heatpumpHelp}</p>`
      : d.component_type === "climate_load"
        ? this._entityField("target_entities", f.target_entities, d.target_entities, (id) => id.startsWith("climate."), true) +
          this._selectField("hvac_mode", f.hvac_mode, d.hvac_mode, [["auto", f.auto], ["cool", f.cool], ["heat", f.heat]])
        : this._entityField("target_entity", f.target_entity, d.target_entity,
            (id) => ["switch.", "input_boolean.", "light."].some((p) => id.startsWith(p)), false);
    // Everything else is under Advanced, closed unless you open it; the summary says what is in it.
    const h = t.advancedHint;
    const type = d.component_type;
    const hint = [
      type === "climate_load" ? h.outside : "", isEv ? h.plug : isNotify ? "" : h.delays,
      ["switch_load", "climate_load"].includes(type) ? h.night : "", isNotify ? h.phones : "", isNotify ? h.morning : "",
      isEv || isNotify ? h.forecast : "", h.revert,
    ].filter(Boolean).join(", ");
    const advanced = `${isNotify ? notifyAdvanced() : isEv ? evAdvanced() : ""}
      ${d.component_type === "climate_load" ? this._entityField("outside_sensor", f.outside_sensor, d.outside_sensor, temp, false) +
        this._textField("buffer_degrees", f.buffer_degrees, d.buffer_degrees ?? 0, "number", "0.5") : ""}
      ${["switch_load", "climate_load"].includes(d.component_type) ? this._checkField("use_night_remainder", f.use_night_remainder, d.use_night_remainder) : ""}
      ${isEv || isNotify ? "" : `<div class="two">${this._textField("min_on_minutes", f.min_on_minutes, d.min_on_minutes, "number", "1")}
        ${this._textField("min_off_minutes", f.min_off_minutes, d.min_off_minutes, "number", "1")}</div>`}
      ${this._selectField("revert", f.revert, d.revert,
        [...(isEv ? [["unplug", f.unplug]] : []), ["midnight", f.midnight], ["never", f.never]])}`;
    // How much it uses: measured, or filled in when there is no meter.
    const power = `${this._entityField("power_sensors", type === "climate_load" ? f.power_sensors_climate
      : type === "heatpump_load" ? f.power_sensors_hp : f.power_sensors, d.power_sensors || [],
      (id, st) => id.startsWith("sensor.") && ["W", "kW"].includes(st.attributes.unit_of_measurement), true)}
      ${(d.power_sensors || []).length ? "" : `<div class="two">${this._textField("nominal_power_kw", f.nominal_power_kw, d.nominal_power_kw, "number", "0.1")}<div></div></div>`}`;
    const name = this._textField("title", f.name, this._form.title);
    // New: first what it is and which device; its name then fills itself in.
    return `<div class="form">
      ${this._form.subentry_id ? name : `${this._selectField("component_type", f.type, d.component_type, Object.entries(t.typePick))}
        ${t.typeHelp[type] ? `<p class="help typehelp">${esc(t.typeHelp[type])}</p>` : ""}`}
      ${typeFields}
      ${this._form.subentry_id ? "" : name}
      ${power}
      ${isEv ? this._selectField("ev_when", f.ev_when, wholeDay(d) ? "day" : "night", [["night", f.ev_when_night], ["day", f.ev_when_day]]) : ""}
      ${isEv && wholeDay(d) ? "" : `<div class="two">${this._textField("window_start", isEv ? f.night_start : f.window_start, (d.window_start || "").slice(0, 5), "time")}
        ${this._textField("window_end", isEv ? f.night_end : f.window_end, (d.window_end || "").slice(0, 5), "time")}</div>`}
      <details class="adv" ${this._form.adv ? "open" : ""}><summary>${t.advanced}<span class="help">${esc(hint)}</span></summary>
        <div class="advbody">${advanced}</div></details>
      <div class="actions"><button class="primary" data-save-appliance>${t.save}</button><button class="link" data-cancel>${t.cancel}</button></div>
    </div>`;
  }

  _sourcesForm(d) {
    const t = this._t;
    const f = t.f;
    // Everyone may look; only an administrator can change anything (the server checks that too).
    const viewOnly = !this._isAdmin;
    const power = (id, s) => id.startsWith("sensor.") && ["W", "kW", "MW"].includes(s.attributes.unit_of_measurement);
    const pct = (id, s) => id.startsWith("sensor.") && s.attributes.unit_of_measurement === "%";
    const kwh = (id, st) => id.startsWith("sensor.") && ["kWh", "Wh"].includes(st.attributes.unit_of_measurement);
    // A price per kWh (or MWh), as the price integrations give it.
    const priceFilter = (id, st) => id.startsWith("sensor.") && /\/\s*(k|M)Wh$/i.test(st.attributes.unit_of_measurement || "");
    // On a phone the cards fold, so the long page becomes a short list of headings.
    const narrow = (this.clientWidth || 900) < 700;
    this._foldOpen = this._foldOpen || new Set(["solar"]);
    // The explanation of a card sits behind its (i), so the settings themselves stay in view.
    const card = (icon, title, body, help = "") => {
      const info = help ? this._info(icon) : "";
      const content = `${help ? this._helpText(icon, help) : ""}${viewOnly ? `<div class="view-only" inert>${body}</div>` : body}`;
      if (!narrow) return `<div class="card form">${this._sect(icon, title, info)}${content}</div>`;
      const open = this._foldOpen.has(icon);
      return `<div class="card form fold ${open ? "" : "shut"}"><div class="foldhead" role="button" tabindex="0" data-fold="${icon}" aria-expanded="${open}">
        ${this._sect(icon, title, info + svgIcon("chevron"))}</div><div class="foldbody">${content}</div></div>`;
    };
    // Within a card, related settings sit together in a small box with its own heading.
    const sub = (title, body) => `<div class="subbox"><h4>${esc(title)}</h4>${body}</div>`;
    const explain = (this._data.night_explain || []).map((line) => `<li>${esc(line)}</li>`).join("");
    const notifyRows = this._data.components.filter((c) => c.type === "notify_load").map((c) => {
      const own = c.data.notify_services || [];
      const who = own.length ? own.map((x) => this._phoneName(x)).join(", ")
        : `${(d.notify_default || []).map((x) => this._phoneName(x)).join(", ") || "–"} (${t.notifyStandard})`;
      return `<div class="nrow"><b>${esc(c.name)}</b><span class="help">${esc(who)}</span><span class="grow"></span>
        ${this._isAdmin ? `<button class="link" data-edit="${esc(c.id)}">${t.edit}</button>` : ""}</div>`;
    }).join("");
    return `<div class="settings">
      ${viewOnly ? `<div class="card"><div class="explain">${svgIcon("info")}<span>${esc(t.adminOnly)}</span></div></div>` : ""}
      ${card("solar", t.sect.sources, `
        ${sub(t.sub.measure, `${this._entityField("solar_sensors", f.solar_sensors, d.solar_sensors, power, true)}
        ${this._entityField("grid_sensor", f.grid_sensor, d.grid_sensor, power, false)}
        ${this._checkField("grid_import_positive", f.grid_import_positive, d.grid_import_positive)}`)}
        ${sub(t.sub.steer, this._selectField("control_signal", f.control_signal, d.control_signal, [["solar_power", f.solar_power], ["grid_export", f.grid_export]]))}`)}
      ${card("battery", t.sect.battery, `
        ${sub(t.sub.measure, `${this._entityField("battery_soc_sensor", f.battery_soc_sensor, d.battery_soc_sensor, pct, false)}
        ${this._entityField("battery_power_sensor", f.battery_power_sensor, d.battery_power_sensor, power, false)}
        ${this._checkField("battery_charge_positive", f.battery_charge_positive, d.battery_charge_positive)}`)}
        ${sub(t.sub.first, `        ${this._textField("battery_first_soc", f.battery_first_soc, d.battery_first_soc ?? 0, "number", "5")}
        ${Number(d.battery_first_soc) > 0 ? `<div class="two">${this._textField("battery_capacity_kwh", f.battery_capacity_kwh, d.battery_capacity_kwh ?? 0, "number", "0.1")}
          <div></div></div>
          ${this._checkField("battery_full_today", f.battery_full_today, d.battery_full_today)}
          <details class="adv" ${this._battAdv ? "open" : ""} data-battadv><summary>${t.advanced}</summary><div class="advbody"><div class="two">
            ${this._textField("battery_max_kw", f.battery_max_kw, d.battery_max_kw ?? "", "number", "0.1")}
            ${d.battery_full_today ? this._textField("battery_full_margin", f.battery_full_margin, d.battery_full_margin ?? 70, "number", "5") : ""}</div></div></details>
          ${d.battery_full_today ? `${this._data.plan?.battery?.today ? `<p class="help">${esc(this._batteryToday(this._data.plan.battery.today).trim())}</p>` : ""}` : ""}` : ""}`)}`,
        `${esc(t.batteryCapHelp(this._data.sources?.battery_max_learned ? this._fmt(this._data.sources.battery_max_learned) : ""))} ${t.batteryTodayHelp}`)}
      ${card("night", t.sect.night, `
        ${this._checkField("night_remainder", f.night_remainder, d.night_remainder)}
        ${d.night_remainder ? `<div class="two"><div class="stack">${this._textField("night_keep_soc", f.night_keep_soc, d.night_keep_soc ?? 30, "number", "5")}</div>
          ${this._textField("night_minutes", f.night_minutes, d.night_minutes ?? 120, "number", "15")}</div>
          <div class="two">${this._entityField("night_forecast_sensor", f.night_forecast_sensor, d.night_forecast_sensor, kwh, false)}
          ${this._textField("night_refill_kwh", f.night_refill_kwh, d.night_refill_kwh ?? 10, "number", "0.5")}</div>` : ""}
        ${explain && d.night_remainder ? `<div class="explain block">${svgIcon("info")}<ul>${explain}</ul></div>` : ""}`, `${t.nightHelp} ${t.nightKeepHelp}`)}
      ${card("cash", t.sect.price, `
        ${sub(t.sub.buy, `${this._entityField("price_sensor", f.price_sensor, d.price_sensor, priceFilter)}
        ${d.price_sensor ? "" : `<div class="two">${this._textField("price_buy", f.price_buy, d.price_buy, "number", "0.01")}<div></div></div>`}`)}
        ${sub(t.sub.sell, `${this._entityField("price_sell_sensor", f.price_sell_sensor, d.price_sell_sensor, priceFilter)}
        ${d.price_sell_sensor ? "" : `<div class="two">${this._textField("price_sell", f.price_sell, d.price_sell, "number", "0.01")}<div></div></div>`}`)}
        ${sub(t.sub.cheap, `<div class="two">${this._textField("cheap_below", f.cheap_below, d.cheap_below, "number", "0.01")}<div></div></div>
        ${this._data.hub?.price ? `<p class="help">${esc(t.priceNow(this._money(this._data.hub.price.buy), this._data.hub.price.cheap))}</p>` : ""}`)}`, t.priceHelp)}
      ${card("bell", t.sect.notifications, `
        ${sub(t.sub.standard, `${this._phoneField("notify_default", f.notify_default, d.notify_default || [])}
        ${viewOnly ? "" : this._testButton("default")}`)}
        ${notifyRows ? sub(t.sub.per, notifyRows) : ""}`, t.notifyHelp)}
      ${card("beach", t.sect.holiday, this._holidayCard(d, f), t.holidayHelp)}
      ${card("translate", t.sect.behaviour, `
        ${this._selectField("language", f.language, d.language, [["auto", f.langAuto], ["en", "English"], ["nl", "Nederlands"]])}`)}
      ${viewOnly ? "" : card("exportI", t.sect.backup, `
        <div class="actions"><button class="secondary" data-export>${svgIcon("exportI")}${t.exportBtn}</button>
          <label class="secondary filebtn">${svgIcon("importI")}${t.importBtn}<input type="file" accept="application/json,.json" data-import-file hidden></label></div>
        ${this._import ? `<div class="import-ask"><b>${esc(t.importTitle(this._import.appliances.length))}</b>
          <p class="help">${t.importHelp}</p>
          <ul>${this._import.appliances.map((a) => `<li>${esc(a.title)} <span class="type">${esc(t.types[a.type] || a.type)}</span></li>`).join("")}</ul>
          <div class="actions"><button class="primary" data-import-go="add">${t.importAdd}</button>
            <button class="secondary danger-b" data-import-go="replace">${t.importReplace}</button>
            <button class="link" data-import-cancel>${t.cancel}</button></div></div>` : ""}`, t.backupHelp)}
    </div>
    ${viewOnly ? "" : `<div class="savebar ${this._form?.kind === "sources" ? "show" : ""}"><button class="primary" data-save-sources>${t.save}</button></div>`}`;
  }

  _setField(field, value) {
    const data = this._formData();
    if (field === "ev_when") {
      // The whole day is stored as the same begin and end time.
      Object.assign(data, value === "day" ? { window_start: "00:00:00", window_end: "00:00:00" }
        : { window_start: EV_DEFAULTS.window_start, window_end: EV_DEFAULTS.window_end });
      this._render();
      return;
    }
    data[field] = value;
    if (this._form?.kind === "appliance" && !this._form.title && value && ["target_entity", "mode_select", "start_entity"].includes(field)) {
      this._form.title = this._label(value);
    }
    if (["target_entity", "mode_select", "start_entity"].includes(field) && this._form?.kind === "appliance") this._render();  // fields that belong to it come and go
    if (["night_remainder", "battery_full_today", "battery_first_soc", "price_sensor", "price_sell_sensor"].includes(field)) this._render();
    if (field === "component_type") {
      const base = value === "ev_load" ? EV_DEFAULTS : value === "notify_load" ? NOTIFY_DEFAULTS
        : value === "heatpump_load" ? { window_start: "10:00:00", window_end: "16:00:00", revert: "midnight", nominal_power_kw: 1 }
        : { window_start: "08:00:00", window_end: "20:00:00", revert: "midnight", nominal_power_kw: value === "climate_load" ? 1 : 0.4 };
      Object.assign(data, base);
      if (value === "ev_load" && data.mode_select) Object.assign(data, this._guessOptions(data.mode_select));
      this._render();
    }
    if (field === "level_sensor" && value) {
      const unit = this._hass.states[value]?.attributes?.unit_of_measurement || "%";
      data.level_unit = unit;
      if (unit === "%") data.level_max = 100;
      else if (!data.level_max || data.level_max === 100) data.level_max = 450;
      this._render();
    }
    if (field === "mode_select" && value) {
      Object.assign(data, this._guessOptions(value));
      this._render();
    }
  }

  _formData() {
    // The appliance form edits this._form.data; the settings tab starts editing its draft on the first change.
    if (this._form) return this._form.data;
    this._form = { kind: "sources", data: this._sourcesDraft };
    // Something changed: now the Save button shows.
    this.shadowRoot.querySelector(".savebar")?.classList.add("show");
    return this._form.data;
  }

  // ---------- events ----------

  _bind() {
    const root = this.shadowRoot;
    // Elements can stay between renders now, so each gets a listener only once.
    const on = (selector, event, handler) =>
      root.querySelectorAll(selector).forEach((el) => {
        const key = `${selector}|${event}`;
        el._hsOn = el._hsOn || new Set();
        if (el._hsOn.has(key)) return;
        el._hsOn.add(key);
        el.addEventListener(event, (ev) => handler(el, ev));
      });

    on("[data-tab]", "click", (el) => {
      this._tab = el.dataset.tab;
      this._form = null;
      this._testMsg = null;
      this._confirmRemove = null;
      this._render();
    });
    on("[data-mode]", "click", (el, ev) => {
      const mode = el.dataset.mode;
      // In the tile menu a manual mode first asks for how long.
      if (el.dataset.step && mode !== "auto") {
        ev.stopPropagation();
        this._modeStep = mode;
        this._render();
        return;
      }
      this._setMode(el.dataset.appliance, mode);
    });
    on("[data-modefor]", "click", (el, ev) => {
      ev.stopPropagation();
      this._setMode(el.dataset.appliance, el.dataset.modefor, Number(el.dataset.minutes) || undefined);
    });
    on("[data-modemenu]", "click", (el, ev) => {
      ev.stopPropagation();
      this._modeMenu = this._modeMenu === el.dataset.modemenu ? null : el.dataset.modemenu;
      this._modeStep = null;
      this._render();
    });
    on("[data-sim]", "click", (el) =>
      this._call("switch", el.dataset.sim === "on" ? "turn_off" : "turn_on", { entity_id: el.dataset.entity })
    );
    on("input[data-rule]", "change", (el) => {
      const value = parseFloat(String(el.value).replace(",", "."));
      if (!Number.isNaN(value)) this._call("number", "set_value", { entity_id: el.dataset.entity, value });
      const id = el.closest("[data-card-cfg]")?.dataset.cardCfg;
      if (id && this._previews) delete this._previews[id];
    });
    // While you type a number: what it would mean today, from the forecast.
    on("input[data-rule='on_above']", "input", (el) => {
      clearTimeout(this._previewTimer);
      this._previewTimer = setTimeout(() => this._preview(el), 350);
    });
    on("[data-fb]", "click", (el, ev) => {
      ev.stopPropagation();
      this._feedback(el.dataset.fbid, el.dataset.fbtime, el.dataset.fb);
    });
    on("[data-holiday]", "click", (el) => {
      const entity = this._data.hub.holiday_entity;
      if (!entity) return;
      this._data.hub.holiday_switch = el.dataset.holiday === "on";
      this._data.hub.holiday = el.dataset.holiday === "on" ? "switch" : null;
      this._call("switch", el.dataset.holiday === "on" ? "turn_on" : "turn_off", { entity_id: entity });
      this._render();
    });
    on("[data-hkeep]", "change", (el) => this._patchAppliance(el.dataset.hkeep, { holiday_keep: el.checked }));
    on("[data-htemp]", "change", (el) => {
      const value = parseFloat(el.value);
      if (Number.isFinite(value)) this._patchAppliance(el.dataset.htemp, { [el.dataset.hkey]: value });
    });
    on("[data-active]", "click", (el) => {
      const entity = this._data.hub.active_entity;
      if (!entity) return;
      this._data.hub.paused = el.dataset.active === "on" ? null : "switch";
      this._call("switch", el.dataset.active === "on" ? "turn_on" : "turn_off", { entity_id: entity });
      this._render();
    });
    on("[data-tip]", "click", (el) => this._tipAction((this._data.tips || []).find((tip) => tip.id === el.dataset.tip)));
    on("[data-welcome]", "click", (el) => {
      const action = el.dataset.welcome;
      if (action === "discover") {
        this._tipAction({ action: { type: "discover" } });
        return;
      }
      this._tab = action;
      this._form = null;
      this._render();
    });
    on("[data-tip-hide]", "click", async (el) => {
      await this._hass.callWS({ type: "homesaldo/tips/hide", tip: el.dataset.tipHide });
      this._load();
    });
    on("[data-export]", "click", async () => {
      const config = await this._hass.callWS({ type: "homesaldo/config/export" });
      const blob = new Blob([JSON.stringify(config, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `homesaldo-config-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a);
      a.click();
      setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    });
    on("[data-import-file]", "change", async (el) => {
      const file = el.files?.[0];
      if (!file) return;
      try {
        const config = JSON.parse(await file.text());
        if (config.format !== "homesaldo-config") throw new Error("format");
        this._import = { config, appliances: config.appliances || [] };
      } catch {
        this._notice = this._t.importBad;
      }
      this._render();
    });
    on("[data-import-cancel]", "click", () => { this._import = null; this._render(); });
    on("[data-import-go]", "click", async (el) => {
      try {
        const result = await this._hass.callWS({ type: "homesaldo/config/import", config: this._import.config, replace: el.dataset.importGo === "replace" });
        this._notice = this._t.importDone(result.added, result.removed);
      } catch (err) {
        this._notice = `⚠ ${this._errText(err)}`;
      }
      this._import = null;
      this._form = null;
      setTimeout(() => this._load(), 800);
      this._render();
    });
    on("[data-go-live]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.goLive);
      if (c && window.confirm(this._t.goLiveConfirm(c.name))) this._call("switch", "turn_off", { entity_id: c.entities.simulation });
    });
    on("[data-handle]", "pointerdown", (el, ev) => this._orderDrag(el, ev));
    on("[data-handle]", "keydown", (el, ev) => {
      if (!["ArrowUp", "ArrowDown"].includes(ev.key)) return;
      ev.preventDefault();
      const ids = this._data.components.map((x) => x.id);
      const from = ids.indexOf(el.dataset.handle);
      const to = from + (ev.key === "ArrowUp" ? -1 : 1);
      if (from < 0 || to < 0 || to >= ids.length) return;
      [ids[from], ids[to]] = [ids[to], ids[from]];
      this._saveOrder(ids);
      this.shadowRoot.querySelector(`[data-handle="${el.dataset.handle}"]`)?.focus();
    });
    on("[data-eye]", "click", (el) => {
      const visible = el.dataset.visible !== "1";
      const c = this._data.components.find((x) => x.id === el.dataset.eye);
      if (c) c.hidden = !visible;
      this._render();
      this._hass.callWS({ type: "homesaldo/appliance/visible", subentry_id: el.dataset.eye, visible }).then(() => setTimeout(() => this._load(), 300));
    });
    on("[data-more]", "click", (el, ev) => {
      ev.stopPropagation();
      this._moreInfo(el.dataset.more);
    });
    on("[data-goto]", "click", (el, ev) => {
      // The whole tile opens its settings, except its own buttons and sliders.
      if (ev.target.closest("button:not([data-goto]), input, [data-more]")) return;
      ev.stopPropagation();
      this._dialog = el.dataset.goto;
      this._render();
    });
    const timeline = root.querySelector("svg.timeline");
    if (timeline && !timeline._hsOn) {
      timeline._hsOn = true;
      const point = (ev) => this._tlPoint(ev.clientX);
      timeline.addEventListener("pointermove", point);
      timeline.addEventListener("pointerdown", point);
      timeline.addEventListener("pointerleave", () => this._tlPoint(null));
    }
    if (timeline) this._tlShow();
    const fold = (el) => {
      const key = el.dataset.fold;
      if (this._foldOpen.has(key)) this._foldOpen.delete(key);
      else this._foldOpen.add(key);
      this._render();
    };
    on("[data-fold]", "click", (el) => fold(el));
    on("[data-fold]", "keydown", (el, ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        fold(el);
      }
    });
    on("details.adv", "toggle", (el) => {
      if (el.hasAttribute("data-battadv")) this._battAdv = el.open;
      else if (this._form) this._form.adv = el.open;
    });
    on("[data-planday]", "click", (el) => {
      this._planDay = el.dataset.planday;
      this._tlMin = null;
      this._render();
    });
    on("[data-logf]", "click", (el) => {
      this._logFilter = el.dataset.logf || null;
      this._render();
    });
    on("[data-open]", "click", (el) => {
      this._dialog = el.dataset.open;
      this._render();
    });
    on("[data-close]", "click", () => this._closeDialog());
    on("[data-backdrop]", "click", (el, ev) => {
      // A click next to a form does not throw the changes away; next to the card it closes.
      if (ev.target === el && el.dataset.backdrop === "card") this._closeDialog();
    });
    on("[data-view]", "click", (el) => {
      this._view = el.dataset.view;
      this._savePrefs();
      this._render();
    });
    on("[data-look]", "click", (el) => {
      this._look = el.dataset.look;
      this._savePrefs();
      this._render();
    });
    on("[data-discover]", "click", () => this._runDiscover());
    on("[data-discover-close]", "click", () => {
      this._discover = null;
      this._render();
    });
    on("[data-discover-reset]", "click", async () => {
      await this._hass.callWS({ type: "homesaldo/discover/ignore", reset: true });
      this._runDiscover();
    });
    on("[data-sug-never]", "click", async (el) => {
      const c = this._discover.candidates[Number(el.dataset.sugNever)];
      const result = await this._hass.callWS({ type: "homesaldo/discover/ignore", keys: c.keys || [c.key] });
      this._discover = { ...this._discover, candidates: this._discover.candidates.filter((x) => x !== c), ignored: result.ignored };
      this._render();
    });
    on("[data-sug-add]", "click", (el) => {
      const c = this._discover.candidates[Number(el.dataset.sugAdd)];
      const month = new Date().getMonth();
      const defaults = c.type === "ev_load" ? EV_DEFAULTS
        : c.type === "climate_load" ? { nominal_power_kw: 1, hvac_mode: month >= 9 || month <= 3 ? "heat" : "cool" } : {};
      this._form = {
        kind: "appliance", title: c.name, candidate: c.key,
        data: { ...APPLIANCE_DEFAULTS, ...defaults, component_type: c.type, ...c.data, initial_rules: c.suggestion || undefined },
      };
      this._render();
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
      for (const key of ["on_above", "off_below"]) {
        if (c.entities.rules[key] && sug[key] !== undefined) this._call("number", "set_value", { entity_id: c.entities.rules[key], value: sug[key] });
      }
    });
    on("[data-jump]", "click", (el) => {
      this._dialog = el.dataset.jump;
      this._render();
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
      if (this._form?.kind === "sources") this._pendingSources = this._form;
      const c = this._data.components.find((x) => x.id === el.dataset.edit);
      const typeDefaults = c.type === "ev_load" ? EV_DEFAULTS : c.type === "notify_load" ? NOTIFY_DEFAULTS : {};
      this._form = { kind: "appliance", subentry_id: c.id, title: c.name, data: { ...APPLIANCE_DEFAULTS, ...typeDefaults, ...c.data } };
      this._render();
    });
    on("[data-remove]", "click", (el) => {
      this._confirmRemove = el.dataset.remove;
      this._render();
    });
    on("[data-remove-cancel]", "click", () => {
      this._confirmRemove = null;
      this._render();
    });
    on("[data-remove-yes]", "click", (el) => {
      const id = el.dataset.removeYes;
      this._confirmRemove = null;
      if (this._dialog === id) this._dialog = null;
      this._ws({ type: "homesaldo/appliance/remove", subentry_id: id });
    });
    on("[data-cancel]", "click", () => {
      this._endApplianceForm();
      this._render();
    });

    on("[data-field]", "change", (el) => {
      const field = el.dataset.field;
      if (field === "title") {
        this._form.title = el.value;
        return;
      }
      let value = el.type === "checkbox" ? el.checked : el.value;
      if (el.type === "number") {
        // An emptied field is empty (the default, or "learned"), not a broken number.
        const number = parseFloat(String(value).replace(",", "."));
        value = Number.isNaN(number) ? "" : number;
      }
      if (el.type === "time" && value) value = `${value}:00`;
      this._setField(field, value);
      // A chosen entity shows as its name.
      if (el.hasAttribute("list")) this._render();
    });
    on("[data-chip-clear]", "click", (el) => {
      this._setField(el.dataset.chipClear, "");
      this._render();
    });
    on("[data-help]", "click", (el, ev) => {
      ev.stopPropagation();
      this._helpOpen = this._helpOpen || new Set();
      const key = el.dataset.help;
      if (this._helpOpen.has(key)) this._helpOpen.delete(key);
      else this._helpOpen.add(key);
      this._render();
    });
    on("input[data-level-rule]", "input", (el) => this._evDrag(el));
    // Charges on sun from: the picture follows while sliding, saved when let go (HomeSaldo then restarts).
    on("input[data-ev-start]", "input", (el) => this._evStartLive(el));
    on("input[data-ev-start]", "change", (el) => this._evStartSave(el.dataset.evStart, Number(el.value)));
    on("[data-ev-preset]", "click", (el) => this._evStartSave(el.dataset.evId, Number(el.dataset.evPreset)));
    on("input[data-level-rule]", "change", (el) => {
      const bar = el.closest(".evbar");
      const value = (key) => Number(bar.querySelector(`[data-level-rule="${key}"]`)?.value ?? NaN);
      const key = el.dataset.levelRule;
      let v = Number(el.value);
      // Keep the order: sunny night <= always <= sun limit.
      if (key === "min_level" && v > value("solar_max")) v = value("solar_max");
      if (key === "solar_max" && v < value("min_level")) v = value("min_level");
      if (key === "sunny_night_level" && v > value("min_level")) v = value("min_level");
      // A grey day: from the minimum up to the sun limit.
      if (key === "grey_night_level" && v < value("min_level")) v = value("min_level");
      if (key === "grey_night_level" && v > value("solar_max")) v = value("solar_max");
      el.value = v;
      this._evDrag(el);
      el.blur();
      this._call("number", "set_value", { entity_id: el.dataset.entity, value: v });
    });
    on("[data-chip-add]", "click", (el) => {
      const field = el.dataset.chipAdd;
      const input = root.querySelector(`[data-chip-input="${field}"]`);
      const value = (input?.value || "").trim();
      if (!value) return;
      const data = this._formData();
      data[field] = [...(data[field] || []).filter((v) => v !== value), value];
      if (field === "target_entities" && this._form?.kind === "appliance" && !this._form.title) this._form.title = this._label(value);
      this._render();
    });
    on("[data-nphone]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.nphone);
      if (!c) return;
      const own = c.data.notify_services || [];
      const base = own.length ? own : this._data.sources.notify_default || [];
      const list = base.includes(el.dataset.value) ? base.filter((v) => v !== el.dataset.value) : [...base, el.dataset.value];
      const standard = [...(this._data.sources.notify_default || [])].sort().join("|");
      // Back to exactly the standard phones: then it follows the standard again.
      this._patchPhones(c.id, list.slice().sort().join("|") === standard ? [] : list);
    });
    on("[data-nphone-reset]", "click", (el) => this._patchPhones(el.dataset.nphoneReset, []));
    on("[data-ntest]", "click", (el) => this._sendTest(el.dataset.ntest));
    on("[data-phone]", "click", (el) => {
      const data = this._formData();
      const field = el.dataset.phone;
      const list = data[field] || [];
      data[field] = list.includes(el.dataset.value) ? list.filter((v) => v !== el.dataset.value) : [...list, el.dataset.value];
      this._render();
    });
    on("[data-chip-remove]", "click", (el) => {
      const data = this._formData();
      const field = el.dataset.chipRemove;
      data[field] = (data[field] || []).filter((_, i) => i !== Number(el.dataset.index));
      this._render();
    });
    on("[data-save-appliance]", "click", () => {
      const d = this._form.data;
      // No name filled in: the name of the device itself, or else the kind of appliance.
      const device = d.target_entity || (d.target_entities || [])[0] || d.start_entity || d.busy_sensor || d.mode_select;
      const title = root.querySelector('[data-field="title"]')?.value.trim() || (device ? this._label(device) : this._t.types[d.component_type]);
      const need = { switch_load: ["target_entity"], climate_load: ["target_entities"], heatpump_load: ["target_entities"], ev_load: ["level_sensor", "mode_select"] }[d.component_type] || [];
      const missing = need.filter((key) => !(Array.isArray(d[key]) ? d[key].length : d[key]));
      if (missing.length) {
        const label = (key) => (key === "target_entities" && d.component_type === "heatpump_load" ? this._t.f.thermostat : this._t.f[key]);
        this._warn({ message: this._t.pickFirst(missing.map(label).join(", ")) });
        return;
      }
      const message = { type: "homesaldo/appliance/save", title, data: this._cleanAppliance(this._form.data) };
      if (this._form.candidate && this._discover?.candidates) {
        this._discover = { ...this._discover, candidates: this._discover.candidates.filter((x) => x.key !== this._form.candidate) };
      }
      if (this._form.subentry_id) message.subentry_id = this._form.subentry_id;
      this._ws(message);
    });
    on("[data-save-sources]", "click", () => {
      const data = { ...this._formData() };
      for (const key of ["battery_soc_sensor", "battery_power_sensor", "night_forecast_sensor", "pause_entity", "price_sensor", "price_sell_sensor"]) if (!data[key]) delete data[key];
      // Prices are optional: empty (or not a number) means not set.
      for (const key of ["price_buy", "price_sell", "cheap_below"]) if (data[key] === "" || data[key] === null || Number.isNaN(data[key])) delete data[key];
      if (!data.notify_default || !data.notify_default.length) delete data.notify_default;
      this._ws({ type: "homesaldo/sources/save", data });
    });
  }

  async _tipAction(tip) {
    if (!tip?.action) return;
    const a = tip.action;
    if (a.type === "discover") {
      this._tab = "appliances";
      this._runDiscover();
      return;
    }
    if (a.type === "settings") {
      this._tab = "settings";
      this._form = null;
      this._render();
      return;
    }
    if (a.type === "edit") {
      const c = this._data.components.find((x) => x.id === a.id);
      if (!c) return;
      const typeDefaults = c.type === "ev_load" ? EV_DEFAULTS : c.type === "notify_load" ? NOTIFY_DEFAULTS : {};
      this._form = { kind: "appliance", subentry_id: c.id, title: c.name, data: { ...APPLIANCE_DEFAULTS, ...typeDefaults, ...c.data } };
      this._render();
      return;
    }
    const message = a.type === "patch_appliance"
      ? { type: "homesaldo/appliance/patch", subentry_id: a.id, data: a.data }
      : { type: "homesaldo/sources/patch", data: a.data };
    try {
      await this._hass.callWS(message);
    } catch (err) {
      this._warn(err);
    }
    setTimeout(() => this._load(), 800);
  }

  async _runDiscover() {
    this._discover = { loading: true };
    this._render();
    try {
      this._discover = await this._hass.callWS({ type: "homesaldo/discover" });
    } catch (err) {
      this._discover = { error: err?.message || String(err) };
    }
    this._render();
  }

  _guessOptions(entity) {
    const opts = this._hass.states[entity]?.attributes?.options || [];
    const solar = ["custom_solar", "smart_solar", "solar", "pv"].find((o) => opts.includes(o))
      || opts.find((o) => /solar|pv|sun|eco/i.test(o)) || "solar";
    const full = ["default", "fast", "normal", "now"].find((o) => opts.includes(o)) || opts.find((o) => o !== solar) || "default";
    return { solar_option: solar, full_option: full };
  }

  _evDrag(el) {
    const bar = el.closest(".evbar");
    if (!bar) return;
    const max = Number(bar.dataset.max) || 100;
    const pct = (v) => `${Math.max(0, Math.min(100, (v / max) * 100))}%`;
    const values = {};
    bar.querySelectorAll("input[data-level-rule]").forEach((i) => (values[i.dataset.levelRule] = Number(i.value)));
    const min = values[bar.dataset.active] ?? values.min_level ?? 0;
    const top = values.solar_max ?? max;
    bar.querySelectorAll("[data-evbartag]").forEach((tag) => {
      const v = values[tag.dataset.evbartag];
      if (v === undefined) return;
      const p = Math.max(0, Math.min(100, (v / max) * 100));
      tag.style.left = `${p}%`;
      tag.style.setProperty("--shift", `${p > 85 ? 85 : p < 15 ? 15 : 50}%`);
      tag.textContent = `${tag.dataset.name} ${Math.round(v)} ${bar.dataset.unit}`;
      tag.classList.toggle("on", tag.dataset.evbartag === bar.dataset.active);
    });
    bar.querySelector(".zone.night").style.width = pct(min);
    const sun = bar.querySelector(".zone.sun");
    sun.style.left = pct(min);
    sun.style.width = `${Math.max(0, ((top - min) / max) * 100)}%`;
    bar.querySelector(".zone.stop").style.left = pct(top);
    // The numbers in the lines above follow the slider.
    const card = bar.closest("[data-card-cfg]");
    if (!card) return;
    for (const [key, v] of Object.entries(values)) {
      const input = card.querySelector(`input[data-rule="${key}"]`);
      if (input && input !== this.shadowRoot.activeElement) input.value = this._fmt(v, 0);
    }
    const note = card.querySelector("[data-evnote]");
    if (note) note.textContent = top >= max ? this._t.ev.fullNote : this._t.ev.stopNote;
  }

  _cleanAppliance(d) {
    const keep = ["component_type", "window_start", "window_end", "min_on_minutes", "min_off_minutes", "nominal_power_kw", "revert",
      "power_sensors", "initial_rules", "holiday_keep", "holiday_temp", "holiday_heat_temp"];
    if (["switch_load", "climate_load"].includes(d.component_type)) keep.push("use_night_remainder");
    const typeKeys = {
      climate_load: ["target_entities", "hvac_mode", "outside_sensor", "buffer_degrees"],
      heatpump_load: ["target_entities"],
      ev_load: ["level_sensor", "level_unit", "level_max", "mode_select", "solar_option", "full_option",
        "charge_switch", "plug_sensor", "forecast_today", "forecast_tomorrow", "solar_min_kw"],
      notify_load: ["notify_services", "busy_sensor", "forecast_today", "run_hours", "morning", "morning_time",
        "start_entity", "ready_sensor", "latest_start"],
    }[d.component_type] || ["target_entity"];
    const out = {};
    for (const key of [...keep, ...typeKeys]) if (d[key] !== undefined && d[key] !== "" && d[key] !== null) out[key] = d[key];
    if (out.level_max !== undefined) out.level_max = Number(out.level_max);
    if (out.solar_min_kw !== undefined) out.solar_min_kw = Number(String(out.solar_min_kw).replace(",", "."));
    return out;
  }
}

const STYLE = `
  :host { display: block; min-height: 100vh; background: var(--primary-background-color); color: var(--primary-text-color);
    font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); --hs-sun: var(--energy-solar-color, #ff9800); --hs-grid: var(--energy-grid-consumption-color, #488fc2);
    --hs-export: var(--energy-grid-return-color, #8353d1); --hs-batt-in: var(--energy-battery-in-color, #f06292);
    --hs-batt-out: var(--energy-battery-out-color, #4db6ac);
    --hs-on: #4caf50; --hs-manual: var(--primary-text-color); --hs-sun-text: var(--hs-sun); --hs-on-text: var(--hs-on);
    --hs-ok-text: var(--hs-on-text); --hs-ok-line: color-mix(in srgb, var(--hs-on) 45%, transparent); --hs-ok-bg: color-mix(in srgb, var(--hs-on) 8%, transparent);
    --hs-warn-text: #f0a020; --hs-warn-line: rgba(240, 160, 32, 0.5); --hs-warn-bg: rgba(240, 160, 32, 0.08); }
  :host([light]) { --hs-sun-text: #9a6400; --hs-on-text: #2e7d32; --hs-warn-text: #a86400; }
  .content { padding: 16px; max-width: 1760px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }
  .card { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: var(--ha-card-border-radius, 14px);
    padding: 16px 18px; box-shadow: var(--ha-card-box-shadow, none); min-width: 0; }
  .card.error { color: var(--error-color); }
  .help.warn { color: var(--warning-color, #ff9800); }
  .notice { border: 1px solid var(--primary-color); border-radius: 8px; padding: 10px 14px; position: fixed; left: 50%; transform: translateX(-50%);
    bottom: calc(16px + env(safe-area-inset-bottom, 0px)); z-index: 30; width: max-content; max-width: calc(100% - 32px); box-sizing: border-box;
    background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4); }

  .flowsvg { width: 100%; max-width: 580px; margin: 0 auto; }
  .flowsvg svg { width: 100%; height: auto; display: block; overflow: visible; }
  .flowsvg .ln { fill: none; stroke-width: 2.5; stroke-linecap: round; opacity: 0.85; }
  .flowsvg .ln.idle { stroke: var(--divider-color); stroke-dasharray: 3 5; }
  .flowsvg .nd { fill: var(--card-background-color); stroke-width: 2.5; }
  .flowsvg .nd.sim { stroke-dasharray: 5 4; }
  .flowsvg .ring-bg { fill: none; stroke: var(--divider-color); stroke-width: 3; }
  .flowsvg .ring { fill: none; stroke-width: 3; stroke-linecap: round; }
  .flowsvg text { text-anchor: middle; font-family: inherit; }
  .flowsvg .val { fill: var(--primary-text-color); font-size: 13px; font-weight: 600; }
  .flowsvg .val.small { font-size: 10.5px; font-weight: 500; }
  .flowsvg .sub2 { fill: var(--secondary-text-color); font-size: 9px; }
  .flowsvg .lbl { fill: var(--secondary-text-color); font-size: 11px; }
  .simtag-i { fill: var(--secondary-text-color); }
  .flowsvg .app { cursor: pointer; }
  td.num { white-space: nowrap; text-align: right; }
  td.barcell { width: 40%; }
  .mini { height: 8px; border-radius: 4px; background: var(--divider-color); overflow: hidden; }
  .mini > div { height: 100%; background: var(--hs-sun); }
  .simrow { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; padding: 8px 0; border-top: 1px solid var(--divider-color); }
  .simrow .help { flex: 1; min-width: 240px; }
  .rdy { color: var(--hs-on); font-size: 13px; }
  td .simpill { margin-left: 6px; }
  .seg { display: inline-flex; align-items: center; gap: 6px; background: none; border: 1px solid var(--divider-color);
    color: var(--secondary-text-color); padding: 5px 12px; font-size: 13px; cursor: pointer; }
  .seg:first-child { border-radius: 999px 0 0 999px; }
  .seg:last-child { border-radius: 0 999px 999px 0; border-left: none; }
  .seg svg { width: 16px; height: 16px; fill: currentColor; }
  .seg.active { color: var(--primary-text-color); border-color: var(--primary-text-color); }
  .seg.active + .seg { border-left: 1px solid var(--divider-color); }
  .sankey { width: 100%; }
  .sankey svg { width: 100%; height: auto; display: block; overflow: visible; }
  .sankey .band { opacity: 1; }
  .sankey .flow { fill: none; stroke-linecap: round; stroke-dasharray: 0.1 16; opacity: 0.9; animation: hsflow linear infinite; }
  @keyframes hsflow { to { stroke-dashoffset: -32; } }
  .sankey text { font-family: inherit; paint-order: stroke; stroke: var(--primary-background-color); stroke-width: 3px; stroke-linejoin: round; }
  .sankey .nl { fill: var(--primary-text-color); font-size: 13px; font-weight: 500; }
  .sankey .nv { fill: var(--secondary-text-color); font-size: 11.5px; }
  /* On a coloured band grey letters disappear. */
  .sankey .nv.on { fill: var(--primary-text-color); }
  .sankey rect.sim { fill-opacity: 0.45; }
  .sankey .app { cursor: pointer; }
  .evbar { padding: 30px 0 0; }
  .evbar .evbar-hint { margin: 2px 10px 0; font-size: 12px; }
  .evbar .tags { position: relative; height: 40px; margin: 8px 10px 0; }
  .evbar .tag { position: absolute; top: 0; transform: translateX(calc(-1 * var(--shift, 50%))); font-size: 12px; white-space: nowrap; color: var(--secondary-text-color); }
  .evbar .tag.r2 { top: 19px; }
  .evbar .tag.on { color: var(--primary-text-color); font-weight: 600; }
  .rl-tag { font-size: 11px; font-weight: 600; padding: 1px 7px; border-radius: 9px; background: var(--hs-grid); color: #0b2340; margin-left: 4px; }
  .rl-tag[hidden] { display: none; }
  .evsun { margin: 14px 0 4px; padding: 12px 14px; border: 1px solid var(--divider-color); border-radius: 10px; }
  .evsun-head { display: flex; justify-content: space-between; margin-bottom: 4px; }
  .ev-sun-svg { width: 100%; height: auto; display: block; }
  .ev-gl { stroke: var(--divider-color); stroke-width: 0.5; }
  .ev-ax { font-size: 11px; fill: var(--secondary-text-color); }
  .ev-sun { fill: var(--hs-sun); } .ev-green { fill: var(--hs-on); } .ev-batt { fill: var(--hs-batt-in); }
  .ev-house { fill: var(--secondary-text-color); opacity: 0.35; }
  .ev-line { fill: none; stroke: var(--primary-text-color); stroke-width: 1.5; stroke-dasharray: 5 4; }
  .evsun-leg { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12px; color: var(--secondary-text-color); margin: 4px 0 8px; }
  .evsun-leg .sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
  .evsun-leg .sw.ev-sun { background: var(--hs-sun); } .evsun-leg .sw.ev-green { background: var(--hs-on); }
  .evsun-leg .sw.ev-batt { background: var(--hs-batt-in); } .evsun-leg .sw.ev-house { background: var(--secondary-text-color); opacity: 0.35; }
  .evsun-leg .sw.ev-line { height: 0; border-top: 2px dashed var(--primary-text-color); border-radius: 0; vertical-align: 3px; }
  .evsun-start { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 6px; }
  .evsun-start input[type=range] { flex: 1; min-width: 140px; accent-color: var(--hs-ok-text); }
  .evsun-verdict { margin: 8px 0 0; font-weight: 500; }
  @media (max-width: 600px) {
    .evbar .tags { position: static; height: auto; display: flex; flex-wrap: wrap; gap: 2px 12px; }
    .evbar .tag, .evbar .tag.r2 { position: static; transform: none; }
    .evsun { padding: 10px; }
  }
  .evbar .track { position: relative; height: 12px; margin: 0 10px; border-radius: 6px; background: var(--divider-color); }
  .evbar .zone { position: absolute; top: 0; bottom: 0; }
  .evbar .zone.night { left: 0; background: var(--hs-grid); border-radius: 6px 0 0 6px; }
  .evbar .zone.sun { background: var(--hs-sun); }
  .evbar .zone.stop { border-radius: 0 6px 6px 0; }
  .evbar .car { position: absolute; top: -28px; transform: translateX(calc(-1 * var(--shift, 50%))); display: flex; align-items: center; gap: 3px;
    font-size: 12px; white-space: nowrap; pointer-events: none; }
  .evbar .car::after { content: ""; position: absolute; left: var(--shift, 50%); top: 22px; width: 2px; height: 18px; margin-left: -1px;
    background: var(--primary-text-color); border-radius: 1px; }
  .evbar .car svg { width: 18px; height: 18px; fill: var(--primary-text-color); }
  .evbar .car.away svg { fill: var(--secondary-text-color); }
  .evbar input.r { position: absolute; left: -10px; width: calc(100% + 20px); top: -6px; height: 24px; margin: 0;
    background: none; pointer-events: none; -webkit-appearance: none; appearance: none; }
  .evbar input.r::-webkit-slider-runnable-track { background: none; height: 24px; }
  .evbar input.r::-moz-range-track { background: none; }
  .evbar input.r::-webkit-slider-thumb { -webkit-appearance: none; pointer-events: auto; width: 20px; height: 20px; margin-top: 2px;
    border-radius: 50%; border: 3px solid var(--card-background-color); cursor: grab; }
  .evbar input.r::-moz-range-thumb { pointer-events: auto; width: 14px; height: 14px; border-radius: 50%;
    border: 3px solid var(--card-background-color); cursor: grab; }
  .evbar input.r.min::-webkit-slider-thumb { background: var(--hs-grid); }
  .evbar input.r.min::-moz-range-thumb { background: var(--hs-grid); }
  .evbar input.r.max::-webkit-slider-thumb { background: var(--hs-sun); }
  .evbar input.r.max::-moz-range-thumb { background: var(--hs-sun); }
  .evbar input.r.sunny::-webkit-slider-thumb { background: var(--card-background-color); border: 2px dashed var(--hs-grid); width: 16px; height: 16px; margin-top: 4px; }
  .evbar input.r.sunny::-moz-range-thumb { background: var(--card-background-color); border: 2px dashed var(--hs-grid); }
  .knob-i { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
  .knob-i.min { background: var(--hs-grid); }
  .knob-i.max { background: var(--hs-sun); }
  .knob-i.sunny { border: 2px dashed var(--hs-grid); width: 9px; height: 9px; }
  .evbar input.r.grey::-webkit-slider-thumb { background: var(--secondary-text-color); border: 2px solid var(--hs-grid); }
  .evbar input.r.grey::-moz-range-thumb { background: var(--secondary-text-color); border: 2px solid var(--hs-grid); }
  .knob-i.grey { background: var(--secondary-text-color); border: 2px solid var(--hs-grid); width: 9px; height: 9px; }
  .power { color: var(--secondary-text-color); font-size: 13px; display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; }
  .power .link { font-size: 13px; padding: 0; }
  .statusline { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .chip { border: 1px dashed var(--secondary-text-color); border-radius: 999px; padding: 4px 12px; font-size: 14px; }
  .chip.manual { border: 1px solid var(--hs-manual); color: var(--hs-manual); }
  .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
  .comp { display: flex; flex-direction: column; gap: 8px; }
  .comp.override { border-color: var(--hs-manual); border-style: solid; }
  .comp-head { display: flex; align-items: baseline; gap: 2px 8px; flex-wrap: wrap; }
  .name { font-weight: 600; font-size: 16px; }
  .type { color: var(--secondary-text-color); font-size: 13px; }
  .badge { margin-left: auto; border: 1px dashed var(--secondary-text-color); color: var(--secondary-text-color);
    border-radius: 6px; padding: 0 6px; font-size: 11px; }
  td .badge { margin-left: 0; }
  .state { font-size: 22px; color: var(--secondary-text-color); }
  .state.on { color: var(--hs-on-text); }
  .reason { color: var(--secondary-text-color); font-size: 14px; min-height: 20px; }
  .modes { display: flex; gap: 6px; flex-wrap: wrap; margin-top: auto; }
  .mode { display: inline-flex; align-items: center; gap: 4px; border: 1px solid var(--divider-color); background: none;
    color: var(--secondary-text-color); border-radius: 999px; padding: 4px 10px 4px 6px; cursor: pointer; font-size: 13px; }
  .mode svg.mi { width: 20px; height: 20px; fill: currentColor; flex: none; }
  .mode.active { color: var(--primary-text-color); border-color: var(--primary-text-color); }
  .mode.active.manual { color: var(--hs-manual); border-color: var(--hs-manual); }
  .sentence { line-height: 2; margin: 0; }
  .rulelist { display: grid; grid-template-columns: max-content max-content 1fr; gap: 0 14px; align-items: baseline; line-height: 1.9; }
  .rl-head { grid-column: 1 / -1; color: var(--secondary-text-color); font-size: 14px; margin-top: 6px; }
  .rl-head:first-child { margin-top: 0; }
  .rl-k { font-weight: 600; white-space: nowrap; display: inline-flex; align-items: center; gap: 7px; }
  .rl-v { white-space: nowrap; }
  .rl-v.wide { grid-column: 2 / -1; white-space: normal; }
  .rl-n { color: var(--secondary-text-color); font-size: 14px; line-height: 1.5; }
  @media (max-width: 600px) {
    .rulelist { grid-template-columns: max-content 1fr; gap: 0 10px; }
    .rl-n { grid-column: 2 / -1; margin-bottom: 4px; }
  }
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
  .hsw { background: none; border: none; padding: 4px 0 4px 4px; cursor: pointer; display: inline-flex; vertical-align: middle; margin-left: 10px; }
  .hsw .knob { display: block; }
  .hsw.on .knob { background: var(--primary-color); }
  .hsw.on .knob::after { left: 18px; }
  .hsw:disabled { cursor: default; opacity: 0.6; }
  .swnote { font-weight: 400; color: var(--secondary-text-color); }
  code { font-size: 12px; }
  .actions { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
  .primary { display: inline-flex; align-items: center; gap: 6px; background: var(--primary-color); color: var(--text-primary-color, #fff);
    border: none; border-radius: 10px; padding: 10px 16px; cursor: pointer; font-size: 14px; font-weight: 500; }
  .primary svg, .secondary svg { width: 18px; height: 18px; fill: currentColor; }
  .secondary { display: inline-flex; align-items: center; gap: 6px; background: none; color: var(--primary-color);
    border: 1px solid var(--primary-color); border-radius: 8px; padding: 9px 14px; cursor: pointer; font-size: 14px; }
  .secondary ha-icon { --mdc-icon-size: 18px; }
  .primary.small { padding: 6px 12px; font-size: 13px; }
  .discover { display: flex; flex-direction: column; gap: 6px; border-color: var(--primary-color); }
  .progress { height: 4px; border-radius: 2px; background: var(--divider-color); overflow: hidden; margin: 6px 0 2px; }
  .progress > div { width: 35%; height: 100%; border-radius: 2px; background: var(--primary-color); animation: hsbusy 1.1s ease-in-out infinite; }
  @keyframes hsbusy { from { transform: translateX(-100%); } to { transform: translateX(290%); } }
  .discover .close { margin-left: auto; font-size: 20px; color: var(--secondary-text-color); }
  .discover .help { margin: 0; }
  .sug { display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; padding: 10px 0; border-top: 1px solid var(--divider-color); }
  .sug-i { width: 28px; height: 28px; fill: var(--secondary-text-color); flex: none; }
  .sug-t { flex: 1 1 200px; min-width: 0; }
  .sug-a { margin-left: auto; display: flex; gap: 6px; align-items: center; flex-wrap: wrap; justify-content: flex-end; }
  .link { background: none; border: none; color: var(--primary-color); cursor: pointer; font-size: 14px; padding: 4px 6px; }
  .link.danger { color: var(--error-color, #db4437); }
  .form { display: flex; flex-direction: column; gap: 14px; max-width: 720px; }
  .form > .sect { margin-bottom: 0; }
  .fold .foldhead { cursor: pointer; margin: -4px -4px 0; padding: 4px; border-radius: 10px; }
  .fold .foldhead .sect { margin-bottom: 0; }
  .fold .foldhead .sect > svg:last-child { width: 22px; height: 22px; fill: var(--secondary-text-color); transition: transform 0.15s; transform: rotate(180deg); }
  .fold.shut .foldhead .sect > svg:last-child { transform: none; }
  .fold .foldbody { display: flex; flex-direction: column; gap: 14px; margin-top: 14px; }
  .fold.shut .foldbody { display: none; }
  details.adv { border-top: 1px solid var(--divider-color); padding-top: 12px; }
  details.adv > summary { cursor: pointer; color: var(--primary-color); font-weight: 500; font-size: 14px; display: flex; align-items: baseline;
    gap: 10px; flex-wrap: wrap; list-style: none; }
  details.adv > summary::-webkit-details-marker { display: none; }
  details.adv > summary::before { content: "▸"; display: inline-block; transition: transform 0.15s; }
  details.adv[open] > summary::before { transform: rotate(90deg); }
  details.adv > summary .help { font-weight: 400; margin: 0; }
  .advbody { display: flex; flex-direction: column; gap: 14px; margin-top: 14px; }
  .form h3 { margin: 6px 0 0; }
  .form hr { border: none; border-top: 1px solid var(--divider-color); width: 100%; margin: 4px 0; }
  .field { display: flex; flex-direction: column; gap: 4px; font-size: 14px; min-width: 0; }
  .field > span { color: var(--secondary-text-color); font-size: 13px; }
  .field input, .field select, .addrow input { font-size: 15px; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--divider-color);
    background: var(--primary-background-color); color: var(--primary-text-color); }
  .two { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 12px; }
  .field input, .field select { min-width: 0; width: 100%; box-sizing: border-box; }
  .check { display: flex; gap: 8px; align-items: center; font-size: 14px; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip-e { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--divider-color); border-radius: 999px; padding: 2px 4px 2px 12px; max-width: 100%; box-sizing: border-box; }
  .chip-name { background: none; border: none; padding: 0; font: inherit; color: var(--primary-text-color); cursor: pointer; text-align: left;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .chip-name:hover { color: var(--primary-color); }
  .chip-v { color: var(--secondary-text-color); font-size: 12px; white-space: nowrap; }
  .chip-e.gone { border-color: var(--warning-color, #f4b400); }
  .chip-e.gone .chip-v { color: var(--warning-color, #f4b400); }
  .pick { display: block; }
  .pick ha-entity-picker { display: block; }
  .infobtn { background: none; border: none; padding: 2px; margin: 0; cursor: pointer; display: inline-flex; border-radius: 50%; }
  .infobtn svg.ic { width: 18px; height: 18px; fill: var(--secondary-text-color); }
  .infobtn:hover svg.ic, .infobtn.on svg.ic { fill: var(--primary-color); }
  .helpbox { background: rgba(127, 127, 127, 0.08); border-radius: 8px; padding: 10px 12px; margin: 0 0 12px; line-height: 1.45; }
  .nextat { color: var(--secondary-text-color); font-weight: 400; }
  .x { background: none; border: none; color: var(--secondary-text-color); cursor: pointer; font-size: 16px; }
  .addrow { display: flex; gap: 8px; }
  .addrow input { flex: 1; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 6px 8px; border-bottom: 1px solid var(--divider-color); vertical-align: top; font-size: 14px; }
  td.when { white-space: nowrap; color: var(--secondary-text-color); }
  .logf { margin-bottom: 4px; }
  .dayh { font-size: 12px; font-weight: 500; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 0.05em; margin: 18px 0 2px; }
  .logt td.when, .logt td.who { width: 1%; white-space: nowrap; }
  .ldot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--secondary-text-color); opacity: 0.45; margin-right: 8px; vertical-align: 1px; }
  .ldot.on { background: var(--hs-on); opacity: 1; }
  .logt .simicon svg { width: 14px; height: 14px; vertical-align: -2px; margin-right: 6px; }


  /* Header: brand plus tabs with icons. */
  .brandbox { display: contents; }
  .stack { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
  .stack .help { margin: 0; }
  .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 0 10px; padding: 6px 12px 0;
    background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, #fff); }
  .coffee { margin-left: auto; display: flex; align-items: center; justify-content: center; width: 40px; height: 40px;
    border-radius: 50%; color: inherit; }
  .coffee:hover, .coffee:focus-visible { background: rgba(127, 127, 127, 0.25); }
  .coffee .ic { width: 22px; height: 22px; }
  .brand { display: flex; align-items: center; gap: 10px; min-height: 48px; }
  .logo { width: 36px; height: 36px; border-radius: 11px; display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--hs-sun), var(--hs-on)); box-shadow: 0 2px 10px rgba(0, 0, 0, 0.18); }
  .logo svg { width: 22px; height: 22px; fill: #fff; }
  .title { font-size: 18px; font-weight: 600; line-height: 1.15; }
  .subtitle { font-size: 12px; opacity: 0.8; }
  .tabs { display: flex; gap: 2px; flex-basis: 100%; overflow-x: auto; scrollbar-width: none; }
  .tabs::-webkit-scrollbar { display: none; }
  .tab { display: inline-flex; align-items: center; gap: 6px; background: none; border: none; color: inherit; opacity: 0.72;
    padding: 10px 14px 9px; font-size: 14px; cursor: pointer; border-bottom: 3px solid transparent; white-space: nowrap; }
  .tab svg { width: 18px; height: 18px; fill: currentColor; }
  .tab:hover { opacity: 1; }
  .tab.active { opacity: 1; border-bottom-color: currentColor; font-weight: 500; }

  /* Section heads with an icon, like the cards in Omnibattery. */
  .ic { width: 18px; height: 18px; fill: currentColor; flex: none; }
  .sect { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 10px; font-size: 16px; font-weight: 600; margin: 0 0 12px; }
  .sect .segs { margin-left: auto; }
  .sect > svg + span { white-space: nowrap; }
  .sect > svg.ic { width: 20px; height: 20px; padding: 7px; border-radius: 11px; box-sizing: content-box;
    fill: var(--primary-color); background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.12); }
  .sect .grow { flex: 1; }
  .grid2 { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }

  /* Status: ring for own power now, then the facts. */
  .status { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; }
  svg.ring { width: 136px; height: 136px; flex: none; overflow: visible; }
  .er-v { fill: var(--primary-text-color); font-size: 19px; font-weight: 600; text-anchor: middle; }
  .er-u { font-size: 12px; font-weight: 500; }
  .er-l { fill: var(--secondary-text-color); font-size: 11px; text-anchor: middle; }
  .elg { display: flex; flex-wrap: wrap; gap: 3px 12px; font-size: 13px; min-height: 18px; }
  .ei { display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; }
  .ei small { font-size: 13px; color: var(--secondary-text-color); margin-left: 3px; }
  .today.ring { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
  .today.ring svg.ring { width: 120px; height: 120px; }
  .today .elg.words { flex-direction: column; gap: 6px; font-size: 14px; }
  .today.bar { display: flex; flex-direction: column; gap: 6px; }
  .today.bar .eh { font-size: 13px; font-weight: 500; }
  .today.bar .elg.words { flex-direction: row; gap: 4px 16px; }
  .sunline { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; margin-top: 10px; font-size: 13px; }
  .saldo-h .segs { margin-right: 6px; }
  .ei svg { width: 16px; height: 16px; fill: var(--c); flex: none; }
  .seg.icon { padding: 4px 7px; }
  .seg.icon svg { fill: currentColor; stroke: currentColor; stroke-width: 0; }
  .seg.icon svg .o { fill: none; stroke-width: 2.2; }
  .ring-seg { fill: none; stroke-width: 12; }
  .s-sun { stroke: var(--hs-sun); background: var(--hs-sun); }
  .s-battin { stroke: var(--hs-batt-in); background: var(--hs-batt-in); }
  .s-battout { stroke: var(--hs-batt-out); background: var(--hs-batt-out); }
  .s-grid { stroke: var(--hs-grid); background: var(--hs-grid); }
  .s-export { stroke: var(--hs-export); background: var(--hs-export); }
  .sb-l span { display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; }
  .sw.s-sun, .sw.s-battin, .sw.s-battout, .sw.s-grid, .sw.s-export { display: inline-block; width: 8px; height: 8px; border-radius: 50%; }
  .saldo { margin-top: 14px; padding: 12px 14px; border-radius: 12px; border: 1px solid var(--divider-color); }
  .saldo-h { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }
  .saldo-h .grow { flex: 1; }
  .sb { display: grid; grid-template-columns: 120px 1fr; gap: 3px 10px; align-items: center; margin-bottom: 8px; font-size: 13px; }
  .sb-h { color: var(--secondary-text-color); }
  .sb-bar { display: flex; height: 12px; border-radius: 6px; overflow: hidden; gap: 2px; background: rgba(127, 127, 127, 0.12); }
  .sb-bar i { display: block; height: 100%; }
  .sb-l { grid-column: 2; display: flex; flex-wrap: wrap; gap: 2px 12px; font-size: 12px; color: var(--secondary-text-color); }
  .saldo-t { margin: 4px 0 0; font-size: 13px; }
  svg.ring text { font-family: inherit; text-anchor: middle; }
  .ring-bg { fill: none; stroke: var(--divider-color); stroke-width: 12; }
  .ring-v { fill: var(--primary-text-color); font-size: 28px; font-weight: 600; }
  .ring-u { font-size: 16px; font-weight: 500; }
  .ring-l { fill: var(--secondary-text-color); font-size: 10px; }
  .st-list { flex: 1 1 280px; min-width: 260px; display: flex; flex-direction: column; }
  .st-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 6px 0;
    border-bottom: 1px solid var(--divider-color); font-size: 14px; }
  .st-row:last-child { border-bottom: none; }
  .st-row > span { color: var(--secondary-text-color); white-space: nowrap; }
  .st-row > b { font-weight: 500; text-align: right; display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
  .st-row > b.sun { color: var(--hs-sun-text); }
  .st-row .link { padding: 0 0 0 4px; font-size: 13px; }
  .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; flex: none; }
  .dot.ok { background: var(--hs-on); box-shadow: 0 0 6px var(--hs-on); }
  .dot.warn { background: var(--warning-color, #f0a020); }
  .statusline { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 12px; }

  /* Points of attention. */
  .tip { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: flex-start; padding: 10px 0; border-top: 1px solid var(--divider-color); }
  .sect + .tip { border-top: none; padding-top: 0; }
  .tip > svg.ic { width: 20px; height: 20px; margin-top: 1px; }
  .tip.warn > svg.ic { fill: var(--warning-color, #f0a020); }
  .tip.info > svg.ic { fill: var(--primary-color); }
  .tip.ok > svg.ic { fill: var(--hs-on); }
  .tip-t { flex: 1; min-width: 180px; font-size: 14px; line-height: 1.4; }
  .tip-a { display: flex; gap: 4px; align-items: center; margin-left: auto; }
  .count { min-width: 22px; height: 22px; padding: 0 6px; border-radius: 11px; box-sizing: border-box; font-size: 12px; font-weight: 600;
    display: inline-flex; align-items: center; justify-content: center; background: var(--warning-color, #f0a020); color: #fff; }
  .segs { display: inline-flex; }
  .explain { display: flex; gap: 8px; align-items: flex-start; font-size: 13px; line-height: 1.45; color: var(--secondary-text-color);
    background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.07); border-radius: 10px; padding: 8px 10px; }
  .checks + .explain { margin-top: 10px; }
  .explain > svg.ic { fill: var(--primary-color); margin-top: 1px; }
  .view-only { opacity: .8; }
  .explain ul { margin: 0; padding-left: 16px; }
  .explain li { margin: 2px 0; }

  /* Order: who gets the sun first. */
  .order-row { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-top: 1px solid var(--divider-color); }
  .order-row .ic.type { width: 22px; height: 22px; fill: var(--secondary-text-color); }
  .order-row .grow { flex: 1; }
  .order-row { position: relative; background: var(--card-background-color); transition: transform 0.15s ease; }
  .order-row.dragging { transition: none; z-index: 2; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35); border-radius: 10px; }
  .order-row.is-hidden .copen, .order-row.is-hidden .cnode { opacity: 0.45; }
  /* The list from the sun down: a line through round nodes. */
  .chain { margin-top: 8px; }
  .chain-row { display: flex; align-items: center; gap: 12px; padding: 8px 0; position: relative; }
  /* Where the sun goes now: one kW scale for everything. */
  .sc { margin-top: 6px; }
  .sc-row { display: grid; grid-template-columns: 136px minmax(0, 1fr); align-items: center; gap: 10px; min-height: 36px; width: 100%;
    background: none; border: none; padding: 2px 0; color: inherit; font: inherit; text-align: left; }
  button.sc-row { cursor: pointer; border-radius: 8px; }
  button.sc-row:hover { background: rgba(127, 127, 127, 0.08); }
  .sc-name { display: flex; flex-direction: column; min-width: 0; font-size: 13px; line-height: 1.25; }
  .sc-name b { font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .sc-name small { font-size: 12px; color: var(--secondary-text-color); white-space: normal; overflow-wrap: anywhere; }
  .sc-name small.is-on { color: var(--hs-on-text); }
  .sc-name small.is-short { color: var(--hs-sun-text); }
  .sc-track { position: relative; height: 18px; }
  .sc-bar { position: absolute; top: 0; bottom: 0; border-radius: 4px; display: flex; align-items: center; justify-content: center;
    font-size: 11px; white-space: nowrap; overflow: hidden; }
  .sc-bar.sun { background: var(--hs-sun); color: #3d2800; }
  .sc-bar.on { background: var(--hs-on); color: #fff; }
  .sc-bar.avail { background: color-mix(in srgb, var(--hs-on) 35%, transparent); }
  .sc-bar.rest { background: rgba(127, 127, 127, 0.45); }
  .sc-bar.free { background: color-mix(in srgb, var(--hs-sun) 45%, transparent); }
  .sc-name small .simicon svg { width: 12px; height: 12px; margin-left: 4px; vertical-align: -2px; fill: var(--secondary-text-color); }
  .sc-need { position: absolute; top: 0; bottom: 0; border-radius: 4px; border: 1.5px dashed var(--hs-sun-text); box-sizing: border-box; }
  .sc-short { position: absolute; top: 0; bottom: 0; border-radius: 0 4px 4px 0;
    background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--hs-sun) 45%, transparent) 0 4px, transparent 4px 8px); }
  .sc-line { position: absolute; top: -7px; bottom: -7px; width: 0; border-left: 2px dashed var(--hs-sun-text); }
  .sc-axis { min-height: 18px; }
  .sc-ticks { position: relative; height: 14px; font-size: 11px; color: var(--secondary-text-color); }
  .sc-ticks span { position: absolute; transform: translateX(-50%); }
  .sc-ticks span:first-child { transform: none; }
  .sc-legend { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-top: 10px; font-size: 12px; color: var(--secondary-text-color); }
  .sc-legend .sw { display: inline-block; width: 12px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; }
  .sc-legend .sw.on { background: var(--hs-on); }
  .sc-legend .sw.avail { background: color-mix(in srgb, var(--hs-on) 35%, transparent); }
  .sc-legend .sw.need { border: 1.5px dashed var(--hs-sun-text); box-sizing: border-box; }
  .sc-legend .sw.short { background: repeating-linear-gradient(135deg, color-mix(in srgb, var(--hs-sun) 60%, transparent) 0 3px, transparent 3px 6px); }
  .sc-legend .sw.line { width: 0; border-left: 2px dashed var(--hs-sun-text); border-radius: 0; }
  @media (max-width: 600px) { .sc-row { grid-template-columns: 104px minmax(0, 1fr); gap: 8px; } }
  .chain .order-row { border-top: none; }
  .cnode { width: 32px; height: 32px; flex: none; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
    background: var(--card-background-color); border: 2px solid var(--divider-color); position: relative; z-index: 1; box-sizing: border-box; }
  .cnode svg { width: 18px; height: 18px; fill: currentColor; }
  .cnode.sun { color: ${COLORS.sun}; border-color: ${COLORS.sun}; }
  .cnode.batt { color: ${COLORS.battOut}; border-color: ${COLORS.battOut}; }
  .cnode.grid { color: ${COLORS.grid}; border-color: ${COLORS.grid}; }
  .cnode.num { font-size: 13px; font-weight: 600; color: var(--primary-text-color); }
  .ctext { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
  .copen { background: none; border: none; padding: 2px 0; color: inherit; cursor: pointer; font: inherit; text-align: left; }
  .copen:hover .name { color: var(--primary-color); }
  .cname { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .cname .ic.type { width: 20px; height: 20px; fill: var(--secondary-text-color); flex: none; }
  .chain-row.fixed .name { font-size: 15px; }
  .csum { color: var(--secondary-text-color); font-size: 13px; }
  .eye, .handle { width: 40px; height: 40px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;
    color: var(--secondary-text-color); background: none; border: none; padding: 0; flex: none; }
  .eye { cursor: pointer; }
  .eye[data-visible="1"] { color: var(--primary-text-color); }
  .eye:hover, .handle:hover, .handle:focus-visible { background: rgba(127, 127, 127, 0.15); outline: none; }
  .eye svg, .handle svg { width: 24px; height: 24px; fill: currentColor; }
  .handle { cursor: grab; touch-action: none; }
  .order-row.dragging .handle { cursor: grabbing; }

  /* Tiles and entities you can click. */
  .tile { cursor: pointer; transition: border-color 0.15s; }
  .tile:hover { border-color: var(--primary-color); }
  .cfg { margin-left: auto; background: none; border: none; padding: 2px; border-radius: 8px; cursor: pointer;
    color: var(--secondary-text-color); display: inline-flex; }
  .badge + .cfg { margin-left: 6px; }
  .cfg svg { width: 20px; height: 20px; fill: currentColor; }
  /* On a tile the cog stays top right; name, type and the Simulation label wrap next to it. */
  .tile .comp-head { position: relative; padding-right: 30px; align-items: center; }
  .comp-head .ic.type { width: 18px; height: 18px; fill: var(--secondary-text-color); flex: none; }
  .hero .openable { font-weight: 500; }
  .typehelp { margin: -6px 0 0; }
  .day .yield { margin-top: 14px; }
  .tile .comp-head .cfg { position: absolute; right: 0; top: -2px; }
  .cfg:hover { color: var(--primary-color); }
  .state.more, .more { cursor: pointer; }
  .state.more:hover, .more:hover { text-decoration: underline dotted; text-underline-offset: 4px; }
  .targets { display: flex; flex-wrap: wrap; gap: 6px; }
  .ent { font: inherit; font-size: 13px; color: var(--secondary-text-color); background: rgba(127, 127, 127, 0.1);
    border: 1px solid var(--divider-color); border-radius: 6px; padding: 2px 8px; cursor: pointer; }
  .ent:hover { color: var(--primary-color); border-color: var(--primary-color); }
  .hidden-note { margin: -4px 0 0; }
  .tile { display: flex; flex-direction: column; gap: 6px; }
  .tile .reason.clamp { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .tile .evbar { margin: 18px 0 0; }
  .simicon { display: inline-flex; color: var(--secondary-text-color); }
  .simpill { display: inline-flex; align-items: center; gap: 4px; font-size: 12px; line-height: 1; padding: 3px 8px 3px 6px;
    border-radius: 999px; border: 1px solid var(--divider-color); color: var(--secondary-text-color); white-space: nowrap; align-self: center; }
  .simpill svg { width: 13px; height: 13px; fill: currentColor; }
  .says { font-size: 13px; line-height: 1.35; margin-top: 2px; }
  .nowline { display: flex; gap: 14px; align-items: baseline; padding: 8px 12px; border-radius: 10px;
    background: rgba(127, 127, 127, 0.08); font-size: 14px; }
  .nowline > span { color: var(--secondary-text-color); }
  .modehelp { margin: -2px 0 0; }
  .mtext { display: flex; flex-direction: column; gap: 1px; text-align: left; }
  .mnote { display: flex; gap: 8px; align-items: flex-start; margin: 4px 2px 2px; padding: 8px 8px 4px; border-top: 1px solid var(--divider-color);
    font-size: 12px; color: var(--secondary-text-color); }
  .mnote svg { width: 14px; height: 14px; fill: currentColor; flex: none; margin-top: 1px; }
  .mdesc { font-size: 12px; color: var(--secondary-text-color); font-weight: 400; white-space: normal; }
  .ntest { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 8px; }
  .ntest svg { width: 16px; height: 16px; fill: currentColor; }
  .simbox { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 10px; padding: 10px 12px; border-radius: 10px;
    border: 1px dashed var(--divider-color); font-size: 13.5px; color: var(--secondary-text-color); }
  .simbox > svg { width: 18px; height: 18px; fill: currentColor; flex: none; }
  .simbox > span, .simbox .simtext { flex: 1; min-width: 200px; }
  .simtext { display: flex; flex-direction: column; gap: 2px; }
  .simtext b { font-weight: 500; color: var(--primary-text-color); }
  .simbox.ready { border-style: solid; border-color: var(--hs-ok-line); background: var(--hs-ok-bg); }
  .simbox.doubt { border-style: solid; border-color: var(--hs-warn-line); background: var(--hs-warn-bg); }
  /* The appliance window: five boxes, always in the same order. */
  .box { border: 1px solid var(--divider-color); border-radius: 12px; padding: 12px 14px; margin-top: 12px; }
  .box:first-child { margin-top: 0; }
  .box.ok { border-color: var(--hs-ok-line); background: var(--hs-ok-bg); }
  .box.warn { border-color: var(--hs-warn-line); background: var(--hs-warn-bg); }
  .box-h { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; font-size: 12px; font-weight: 600; letter-spacing: .04em;
    text-transform: uppercase; color: var(--secondary-text-color); }
  .box-h > span:first-child { flex: 1; }
  .box .modehelp { margin: 6px 0 0; }
  .box-h .simpill { text-transform: none; letter-spacing: 0; font-weight: 400; }
  .box-lead { margin: 0 0 6px; font-size: 15px; }
  .box-when { display: flex; gap: 8px; align-items: center; margin: 0 0 6px; font-size: 13.5px; color: var(--secondary-text-color); }
  .box-when svg, .preview svg { width: 16px; height: 16px; fill: currentColor; flex: none; }
  .box > .row { margin-top: 10px; }
  .checks { list-style: none; margin: 6px 0 0; padding: 0; display: flex; flex-direction: column; gap: 3px; font-size: 13.5px; }
  .checks li { display: flex; gap: 8px; align-items: baseline; }
  .checks i { font-style: normal; font-weight: 700; width: 14px; flex: none; text-align: center; }
  .checks li.ok i { color: var(--hs-ok-text); }
  .checks li.no { color: var(--secondary-text-color); }
  .checks li.no i { color: var(--hs-warn-text); }
  .preview { display: flex; gap: 8px; align-items: center; margin: 10px 0 0; padding: 8px 10px; border-radius: 8px;
    background: rgba(127, 127, 127, 0.08); font-size: 13.5px; }
  .preview[hidden] { display: none; }
  .role { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; padding: 4px 0; }
  .role > span { min-width: 140px; font-size: 13px; color: var(--secondary-text-color); }
  .thumbs { display: inline-flex; gap: 2px; }
  .thumb { border: 1px solid transparent; background: none; border-radius: 8px; padding: 2px 5px; cursor: pointer; font-size: 14px; opacity: .45; }
  .thumb:hover:not([disabled]) { opacity: .9; border-color: var(--divider-color); }
  .thumb.on { opacity: 1; border-color: var(--divider-color); background: rgba(127, 127, 127, 0.1); }
  .thumb[disabled] { cursor: default; }
  .logt .fbcell { width: 1%; white-space: nowrap; text-align: right; }
  .hero { display: flex; align-items: center; justify-content: space-between; gap: 10px 16px; flex-wrap: wrap; margin: 0 0 14px; }
  .hero p { margin: 0; font-size: 17px; flex: 1; min-width: 240px; }
  .health-row { display: flex; gap: 8px; flex-wrap: wrap; }
  .health { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px 5px 9px; border-radius: 999px; font-size: 13px;
    border: 1px solid var(--divider-color); color: var(--primary-text-color); background: none; font-family: inherit; }
  .health svg { width: 16px; height: 16px; fill: currentColor; }
  .health.ok { border-color: var(--hs-ok-line); background: var(--hs-ok-bg); }
  .health.ok svg { color: var(--hs-ok-text); }
  .health.warn { border-color: var(--hs-warn-line); background: var(--hs-warn-bg); }
  .health.warn svg { color: var(--hs-warn-text); }
  .health.sim { cursor: pointer; color: var(--secondary-text-color); }
  .st-group + .st-group { margin-top: 10px; }
  .st-group h4 { margin: 0 0 2px; font-size: 11.5px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; color: var(--secondary-text-color); }
  .tblh { margin: 16px 0 6px; font-size: 14px; font-weight: 500; }
  .nexttbl { width: 100%; border-collapse: collapse; font-size: 14px; }
  .nexttbl th, .nexttbl td { text-align: left; padding: 7px 8px 7px 0; border-top: 1px solid var(--divider-color); vertical-align: top; }
  .nexttbl th { font-weight: 500; width: 45%; overflow-wrap: anywhere; padding-right: 12px; }
  .nexttbl td { border-bottom: none; }
  .nexttbl .nn-i { width: 1%; text-align: right; padding-right: 0; }
  .nexttbl .nn-help td { border-top: none; padding-top: 0; }
  .subbox { display: flex; flex-direction: column; gap: 12px; border: 1px solid var(--divider-color); border-radius: 10px; padding: 10px 12px 12px; margin-bottom: 10px; }
  .subbox .help { margin: 0; }
  .subbox h4 { margin: 0 0 -4px; font-size: 11.5px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase; color: var(--secondary-text-color); }
  .dot.hol { background: var(--hs-sun); }
  .hrow { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; padding: 8px 0;
    border-top: 1px solid var(--divider-color); }
  .hrow .hcheck { display: flex; align-items: center; gap: 10px; cursor: pointer; flex: 1; min-width: 200px; font-size: 14px; }
  .hrow .hcheck input { width: auto; flex: none; margin: 0; }
  .hrow .hcheck .help { margin: 0; }
  .htemp { display: inline-flex; align-items: center; gap: 6px; font-size: 14px; }
  .htemp input { width: 70px; padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color);
    background: var(--secondary-background-color, transparent); color: var(--primary-text-color); font: inherit; }
  .yield { display: flex; align-items: center; gap: 12px; margin-top: 14px; padding: 12px 14px; border-radius: 12px;
    background: color-mix(in srgb, var(--hs-on) 10%, transparent); border: 1px solid color-mix(in srgb, var(--hs-on) 30%, transparent); }
  .yield > svg { width: 26px; height: 26px; fill: var(--hs-on-text); flex: none; }
  .ymain { font-size: 14px; }
  .ymain b { font-size: 22px; font-weight: 600; color: var(--hs-on-text); margin-right: 2px; }
  .ysub { font-size: 12.5px; color: var(--secondary-text-color); margin-top: 2px; }
  .welcome .help { margin: 0 0 8px; }
  .wsteps { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .wstep { display: flex; align-items: flex-start; gap: 10px; padding: 12px; border-radius: 12px; border: 1px solid var(--divider-color);
    flex-wrap: wrap; }
  .wstep > svg { width: 22px; height: 22px; fill: var(--secondary-text-color); flex: none; }
  .wstep.done > svg { fill: var(--hs-on); }
  .wstep.next { border-color: var(--primary-color); }
  .wstep.next > svg { fill: var(--primary-color); }
  .wstep.done .wtext b { text-decoration: line-through; color: var(--secondary-text-color); font-weight: 500; }
  .wtext { flex: 1; min-width: 150px; display: flex; flex-direction: column; gap: 2px; font-size: 14px; }
  .wtext span { color: var(--secondary-text-color); }
  .wstep > button { margin-left: 32px; }
  @media (max-width: 700px) { .wsteps { grid-template-columns: 1fr; } }
  .simicon svg { width: 16px; height: 16px; fill: currentColor; }
  .modepick { position: relative; margin-top: auto; padding-top: 4px; align-self: flex-start; }
  .modepick > .mode svg:not(.mi) { width: 16px; height: 16px; fill: currentColor; margin-left: 2px; }
  .modepick .menu { position: absolute; left: 0; bottom: calc(100% + 6px); z-index: 5; min-width: 200px; width: 280px;
    max-width: calc(100vw - 56px); box-sizing: border-box; padding: 6px;
    background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35); display: flex; flex-direction: column; gap: 2px; }
  .mitem { display: flex; align-items: flex-start; gap: 10px; background: none; border: none; color: var(--primary-text-color);
    padding: 8px 10px; border-radius: 8px; cursor: pointer; font-size: 14px; text-align: left; }
  .mitem:hover { background: rgba(127, 127, 127, 0.15); }
  .mitem.active { color: var(--primary-color); font-weight: 500; }
  .mitem > svg:not(.mi) { width: 18px; height: 18px; fill: currentColor; flex: none; }
  .mhead { display: flex; align-items: center; gap: 8px; padding: 6px 10px 4px; font-size: 13px; color: var(--secondary-text-color); }
  .mhead svg { width: 16px; height: 16px; fill: currentColor; }
  .untilrow { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  .untilrow .help { margin: 0 4px 0 0; }
  .mitem svg.mi { width: 18px; height: 18px; fill: currentColor; flex: none; }
  svg .app, svg .src { cursor: pointer; }
  svg .src:hover circle.nd, svg .app:hover circle { stroke-width: 4; }
  svg .node.src:hover rect, svg .node.app:hover rect { filter: brightness(1.25); }
  .pchip { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--divider-color); background: none; cursor: pointer;
    color: var(--secondary-text-color); border-radius: 999px; padding: 5px 12px 5px 8px; font-size: 14px; }
  .pchip svg { width: 18px; height: 18px; fill: currentColor; }
  .pchip.on { color: var(--primary-color); border-color: var(--primary-color); background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.1); }
  .pchip:hover { border-color: var(--primary-color); }
  .nphones { display: flex; flex-direction: column; gap: 6px; margin-top: 10px; }
  .nphones .link { align-self: flex-start; padding: 0; }
  .nrow { display: flex; align-items: baseline; gap: 4px 10px; flex-wrap: wrap; padding: 6px 0; border-top: 1px solid var(--divider-color); font-size: 14px; }
  .nrow .grow { flex: 1; }
  .nrow .link { padding: 0 4px; }

  /* The window for one appliance. */
  .backdrop { position: fixed; inset: 0; z-index: 20; background: rgba(0, 0, 0, 0.55); display: flex; align-items: flex-start;
    justify-content: center; padding: 48px 16px; }
  .backdrop.enter { animation: hsfade 0.15s ease-out; }
  @keyframes hsfade { from { opacity: 0; } }
  .dlg { width: min(860px, 100%); max-height: calc(100vh - 96px); display: flex; flex-direction: column; background: var(--card-background-color);
    border: 1px solid var(--divider-color); border-radius: 16px; box-shadow: 0 16px 48px rgba(0, 0, 0, 0.45); }
  .dlg-head { display: flex; align-items: center; gap: 6px; padding: 12px 12px 10px 20px; border-bottom: 1px solid var(--divider-color); }
  .dlg-title { font-size: 18px; font-weight: 600; display: flex; align-items: baseline; gap: 8px; min-width: 0; }
  .dlg-title .type { font-weight: 400; }
  .dlg-head .grow { flex: 1; }
  .dlg-x { background: none; border: none; color: var(--secondary-text-color); cursor: pointer; padding: 6px; border-radius: 8px; display: inline-flex; }
  .dlg-x svg { width: 22px; height: 22px; fill: currentColor; }
  .dlg-x:hover { background: rgba(127, 127, 127, 0.15); color: var(--primary-text-color); }
  .dlg-body { overflow-y: auto; padding: 16px 20px 20px; overscroll-behavior: contain; }
  .dlg-foot { display: flex; align-items: center; gap: 10px; padding: 12px 20px; border-top: 1px solid var(--divider-color); flex-wrap: wrap; }
  .dlg-foot > .grow, .removeask > .grow { flex: 1; }
  .removeask { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; width: 100%; font-size: 14px; }
  .card .removeask { margin: 4px 0 8px; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--error-color, #db4437); }
  .dangerbtn { display: inline-flex; align-items: center; gap: 6px; background: var(--error-color, #db4437); color: #fff; border: none;
    border-radius: 10px; padding: 8px 16px; font: inherit; font-weight: 500; cursor: pointer; }
  .dlg-body .form { max-width: none; }
  .dlg-card { display: flex; flex-direction: column; gap: 10px; }
  @media (max-width: 700px) {
    .backdrop { padding: 0; }
    .dlg { max-height: none; height: 100%; border-radius: 0; border: none; }
    .dlg-head { padding-left: 14px; }
    .dlg-body { padding: 14px; }
    .dlg-foot { padding: 10px 14px calc(10px + env(safe-area-inset-bottom, 0px)); }
  }

  /* Now & next: one day as a timeline. */
  svg.timeline { width: 100%; height: auto; display: block; margin: 6px 0 4px; }
  svg.timeline text { font-family: inherit; }
  .tl-grid { stroke: var(--divider-color); stroke-width: 1; }
  .tl-hour { fill: var(--secondary-text-color); font-size: 11px; text-anchor: middle; }
  .tl-night { fill: var(--secondary-text-color); opacity: 0.16; }
  .tl-fc { fill: none; stroke: var(--hs-sun); stroke-opacity: 0.9; stroke-width: 1.5; stroke-dasharray: 5 4; }
  .tl-sunarea { fill: var(--hs-sun); fill-opacity: 0.3; stroke: var(--hs-sun); stroke-width: 1.5; stroke-linejoin: round; }
  .tl-surplus { fill: var(--hs-sun); fill-opacity: 0.6; }
  .tl-house { fill: none; stroke: var(--secondary-text-color); stroke-width: 1.5; stroke-linejoin: round; opacity: 0.8; }
  .tl-name { fill: var(--secondary-text-color); font-size: 12px; text-anchor: end; }
  .tl-allowed { fill: var(--divider-color); opacity: 0.75; }
  .tl-expected { fill: none; stroke: var(--hs-on); stroke-width: 1.5; stroke-dasharray: 4 3; }
  .tl-expected.batt { stroke: var(--hs-batt-in); }
  .tl-ran { fill: var(--hs-on); }
  .tl-batt { fill: var(--hs-batt-in); }
  .tl-sim { fill: var(--hs-on); fill-opacity: 0.35; stroke: var(--hs-on); stroke-width: 1; stroke-dasharray: 3 2; }
  .tl-now { stroke: var(--error-color, #db4437); stroke-width: 1.5; }
  .tlwrap { position: relative; }
  .tl-row.tap { cursor: pointer; }
  .tl-rowbg { fill: transparent; }
  .tl-row.tap:hover .tl-rowbg { fill: rgba(127, 127, 127, 0.08); }
  .tl-row.tap:hover .tl-name { fill: var(--primary-text-color); }
  .tl-hover { stroke: var(--primary-text-color); stroke-width: 1; stroke-dasharray: 2 3; opacity: 0.55; pointer-events: none; }
  .tltip { position: absolute; z-index: 3; pointer-events: none; min-width: 160px; max-width: 260px; padding: 8px 10px; border-radius: 10px;
    background: var(--card-background-color); border: 1px solid var(--divider-color); box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
    font-size: 12.5px; display: flex; flex-direction: column; gap: 3px; }
  .tltip[hidden] { display: none; }
  .tltip div { display: flex; justify-content: space-between; gap: 14px; }
  .tltip div span { color: var(--secondary-text-color); white-space: nowrap; display: inline-flex; align-items: center; gap: 6px; }
  .tltip .sw { margin-left: 0; flex: none; }
  .tltip div b { font-weight: 500; text-align: right; }
  .tltip b.sun { color: var(--hs-sun-text); }
  .openable { cursor: pointer; }
  .openable:hover { color: var(--primary-color); }
  .tl-nowl { fill: var(--error-color, #db4437); font-size: 11px; text-anchor: middle; }
  .legend3 { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; font-size: 12px; color: var(--secondary-text-color); margin-bottom: 8px; }
  .legend3 .lgi { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }
  .sw { width: 14px; height: 10px; border-radius: 3px; display: inline-block; margin-left: 10px; box-sizing: border-box; }
  .sw:first-child { margin-left: 0; }
  .sw.fc { width: 18px; height: 0; border-radius: 0; border-top: 2px dashed var(--hs-sun); }
  .sw.sun { background: color-mix(in srgb, var(--hs-sun) 35%, transparent); border: 1.5px solid var(--hs-sun); }
  .sw.surplus { background: color-mix(in srgb, var(--hs-sun) 70%, transparent); }
  .sw.house { width: 18px; height: 3px; border-radius: 2px; background: var(--secondary-text-color); }
  .sw.allowed { background: var(--divider-color); }
  .sw.expected { border: 1.5px dashed var(--hs-on); }
  .sw.ran { background: var(--hs-on); }
  .sw.batt { background: var(--hs-batt-in); }
  .sw.sim { background: color-mix(in srgb, var(--hs-on) 35%, transparent); border: 1px dashed var(--hs-on); }
  .sw.night { background: color-mix(in srgb, var(--secondary-text-color) 30%, transparent); }
  .plan-row { display: flex; gap: 4px 10px; flex-wrap: wrap; align-items: baseline; padding: 6px 0; border-top: 1px solid var(--divider-color); font-size: 14px; }

  /* Settings as cards. */
  .settings { columns: 3 320px; column-gap: 16px; }
  .settings > .card { break-inside: avoid; margin: 0 0 16px; }
  .settings .card.form { max-width: none; }
  .settings .help { margin: 0; }
  .savebar { display: none; justify-content: flex-end; position: sticky; bottom: 12px; z-index: 2; pointer-events: none; }
  .savebar.show { display: flex; }
  .savebar > * { pointer-events: auto; }
  .savebar .primary { box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25); }
  .filebtn { cursor: pointer; }
  .import-ask { border: 1px solid var(--primary-color); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 8px; }
  .import-ask ul { margin: 0; padding-left: 18px; }
  .secondary.danger-b { color: var(--error-color, #db4437); border-color: var(--error-color, #db4437); }

  @media (max-width: 900px) {
    .grid2 { grid-template-columns: 1fr; }
  }
  @media (max-width: 700px) {
    .content { padding: 10px; gap: 12px; }
    .subtitle { display: none; }
    .tab { flex: 1; flex-direction: column; gap: 2px; padding: 6px 4px 5px; font-size: 11px; }
    .tab svg { width: 20px; height: 20px; }
    .two { grid-template-columns: 1fr; }
    .order-row span.type { display: none; }
    svg.ring { width: 112px; height: 112px; }
    .card { padding: 14px; }
    .simrow { justify-content: space-between; }
    td .simpill { margin-left: 0; }
    .simrow .help { flex: 1 1 100%; order: 3; min-width: 0; }
  }
`;

// After an update Home Assistant can load the new file while the old one is still registered:
// register only once, then a reload of the page picks up the new version.
if (!customElements.get("homesaldo-panel")) customElements.define("homesaldo-panel", HomeSaldoPanel);
