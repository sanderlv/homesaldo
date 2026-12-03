// HomeSaldo sidebar panel: dashboard, appliances, settings and logbook.
// Plain web component without a build step, so anyone can read and change it.

const TEXTS = {
  en: {
    tabs: { dashboard: "Dashboard", appliances: "Appliances", overview: "Overview", settings: "Settings", logbook: "Logbook" },
    today: "Today", generated: "Generated", usedOwn: "Used yourself", exportedT: "Exported", importedT: "From the grid",
    selfSufficient: "self-sufficient", simExtra: "Simulation: extra own sun", lastDays: "Last 7 days",
    weekLine: (solar, pct) => `${solar} kWh of sun, ${pct}% used yourself`,
    appliancesToday: "Appliances today", ownShare: "own sun or battery",
    simReport: "Simulation report",
    simLine: (sun, other) =>
      `Live, HomeSaldo would have used ${sun} kWh more of your own sun in the last 7 days; ${other} kWh would have come from the grid or the battery.`,
    simNone: "Nothing to report yet: no appliance in simulation would have switched on.",
    goLive: "Switch to live", goLiveConfirm: (n) => `Switch ${n} to live? From then on HomeSaldo really switches it.`,
    noData: "No measurements yet today.", legendUsed: "used yourself", legendExported: "exported",
    sun: "Sun", grid: "Grid", home: "Meter cupboard", homeSub: "house use", battery: "Battery",
    noBattery: "Not set up", importing: "importing", exporting: "exporting", balanced: "no import or export",
    charging: "charging", discharging: "discharging", idle: "idle",
    views: { flows: "Flows", circles: "Circles" },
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
    evModes: { auto: "Automatic", full: "Full", solar: "Sun only", off: "Don't charge", leave: "Leave alone" },
    evModesLong: { full: "Full, whatever it costs" },
    notifyModes: { auto: "Automatic", off: "No notifications" },
    types: { switch_load: "Switch", climate_load: "Climate", ev_load: "EV charger", notify_load: "Notification" },
    notifyState: { running: "Running", ranToday: "Ran today", sent: "Notification sent", waiting: "Waiting for sun" },
    windowToday: (w) => `Solar window today: ${w}`,
    pause: "Pause", resume: "Resume", paused: "Paused: HomeSaldo touches nothing",
    pausedBy: (n) => `Paused while ${n} is on`,
    ev: {
      charging: (kw) => `Charging ${kw}`, notCharging: "Not charging", unplugged: "No car connected",
      always: "Always, at night", sunnyNight: "Before a sunny day", sunUpTo: "On sun up to", now: "Now",
      zoneNight: "night: grid or battery", zoneSun: "on sun", zoneStop: "stops",
    },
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
      battery_first_soc: "Battery first: appliances start from this charge (%, 0 = off)",
      pause_entity: "Pause while this is on (optional, for example your holiday mode)",
      notify_services: "Send to (notify services)", busy_sensor: "Running sensor (optional; binary or power sensor)",
      run_hours: "How long a run takes (hours)", morning: "Morning advice with the solar window of the day",
      morning_time: "Morning advice at", notify_start: "Notifications from", notify_end: "Notifications until",
      expected_kw: "Power while running (kW)",
      night_remainder: "Night remainder: before sunrise, what is left in the battery may run appliances that allow it",
      night_keep_soc: "Battery to keep (%)", night_forecast_sensor: "Solar forecast today, kWh (optional)",
      night_refill_kwh: "Only when the forecast is at least (kWh)", night_minutes: "Minutes before sunrise",
      use_night_remainder: "May use the night remainder before sunrise",
      level_sensor: "Charge level of the car (% or km)", level_max: "Full car (100 for %, or the range in km)",
      mode_select: "Charger mode (select)", solar_option: "Option for solar charging", full_option: "Option for full power",
      charge_switch: "Charge switch (optional; to stop at the solar limit)", plug_sensor: "Car connected (optional)",
      forecast_today: "Solar forecast today, kWh (optional)", forecast_tomorrow: "Solar forecast tomorrow, kWh (optional)",
      night_start: "Night charging from", night_end: "Night charging until", unplug: "When the car is unplugged",
    },
    sourcesTitle: "Energy sources", nightTitle: "Night remainder",
    nightSentence: "Before sunrise it may also use what is left in the home battery.",
    orderHelp: "The sun goes from top to bottom: the appliance at the top gets it first, after the home battery.",
    up: "Higher", down: "Lower",
    discover: "Discover", discoverTitle: "Suggestions", discovering: "HomeSaldo is looking around your house…",
    discoverHelp: "Appliances that could run on your own sun, the biggest users first. Nothing is added until you choose, and new appliances start in simulation.",
    discoverNone: "Nothing new found.", discoverShowIgnored: (n) => `Show ${n} hidden ${n === 1 ? "suggestion" : "suggestions"} again`,
    addThis: "Add", never: "Never suggest",
    sharedUnit: "These share an outdoor unit, so they become one appliance with one power sensor.",
    evFound: (solar) => `Charger with a solar mode (${solar}).`,
    discoverLine: (typ, share, kwh) => `usually ${typ} kW · runs ${share}% of the time · ${kwh} kWh a day`,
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
      notify_load: (c, i, s) =>
        `Between ${c.start} and ${c.end}, when ${s.above(i("on_above"))} for ${i("steady_minutes")} minutes, ` +
        `${c.who} gets "${c.name}: now is a good moment". Once a day, and not when it already ran.` +
        (c.morning ? ` Every morning at ${c.morning} the solar window of the day.` : ""),
      ev_load: (c, i) =>
        `At night (${c.start}–${c.end}) ${c.name} always charges to ${i("min_level")} ${c.unit}, from the grid or the battery. ` +
        (c.forecast ? `If the coming day looks sunny (more than ${i("sunny_kwh")} kWh), ${i("sunny_night_level")} ${c.unit} is enough at night. ` : "") +
        `After that the charger follows the sun, up to ${i("solar_max")} ${c.unit}.`,
    },
  },
  nl: {
    tabs: { dashboard: "Dashboard", appliances: "Verbruikers", overview: "Overzicht", settings: "Instellingen", logbook: "Logboek" },
    today: "Vandaag", generated: "Opgewekt", usedOwn: "Zelf gebruikt", exportedT: "Teruggeleverd", importedT: "Uit het net",
    selfSufficient: "zelfvoorzienend", simExtra: "Simulatie: extra eigen zon", lastDays: "Afgelopen 7 dagen",
    weekLine: (solar, pct) => `${solar} kWh zon, ${pct}% zelf gebruikt`,
    appliancesToday: "Verbruikers vandaag", ownShare: "eigen zon of batterij",
    simReport: "Simulatierapport",
    simLine: (sun, other) =>
      `Live had HomeSaldo de afgelopen 7 dagen ${sun} kWh meer van je eigen zon gebruikt; ${other} kWh was uit het net of de batterij gekomen.`,
    simNone: "Nog niets te melden: geen verbruiker in simulatie zou zijn aangegaan.",
    goLive: "Live zetten", goLiveConfirm: (n) => `${n} live zetten? Vanaf dan schakelt HomeSaldo hem echt.`,
    noData: "Vandaag nog geen metingen.", legendUsed: "zelf gebruikt", legendExported: "teruggeleverd",
    sun: "Zon", grid: "Net", home: "Meterkast", homeSub: "verbruik huis", battery: "Batterij",
    noBattery: "Niet ingesteld", importing: "afnemen", exporting: "terugleveren", balanced: "geen afname of teruglevering",
    charging: "laadt", discharging: "levert", idle: "staat stil",
    views: { flows: "Stromen", circles: "Bolletjes" },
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
    evModes: { auto: "Automatisch", full: "Vol", solar: "Alleen zon", off: "Niet laden", leave: "Met rust laten" },
    evModesLong: { full: "Vol, koste wat kost" },
    notifyModes: { auto: "Automatisch", off: "Geen meldingen" },
    types: { switch_load: "Schakelaar", climate_load: "Klimaat", ev_load: "Laadpunt", notify_load: "Melding" },
    notifyState: { running: "Draait", ranToday: "Heeft vandaag gedraaid", sent: "Melding verstuurd", waiting: "Wacht op zon" },
    windowToday: (w) => `Zonvenster vandaag: ${w}`,
    pause: "Pauze", resume: "Hervatten", paused: "Pauze: HomeSaldo raakt niets aan",
    pausedBy: (n) => `Pauze zolang ${n} aan staat`,
    ev: {
      charging: (kw) => `Laadt ${kw}`, notCharging: "Laadt niet", unplugged: "Geen auto aangesloten",
      always: "Altijd, 's nachts", sunnyNight: "Voor een zonnige dag", sunUpTo: "Op zon tot", now: "Nu",
      zoneNight: "nacht: net of batterij", zoneSun: "op zon", zoneStop: "stopt",
    },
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
      battery_first_soc: "Batterij eerst: verbruikers starten vanaf deze lading (%, 0 = uit)",
      pause_entity: "Pauze zolang deze aan staat (optioneel, bijvoorbeeld je vakantiestand)",
      notify_services: "Sturen naar (notify-services)", busy_sensor: "Sensor 'draait' (optioneel; binary of vermogenssensor)",
      run_hours: "Hoe lang een keer draaien duurt (uur)", morning: "Ochtendadvies met het zonvenster van de dag",
      morning_time: "Ochtendadvies om", notify_start: "Meldingen vanaf", notify_end: "Meldingen tot",
      expected_kw: "Vermogen tijdens draaien (kW)",
      night_remainder: "Nachtrest: voor zonsopkomst mag wat er nog in de batterij zit verbruikers laten draaien die dat mogen",
      night_keep_soc: "Batterij die overblijft (%)", night_forecast_sensor: "Zonverwachting vandaag, kWh (optioneel)",
      night_refill_kwh: "Alleen als de verwachting minstens is (kWh)", night_minutes: "Minuten voor zonsopkomst",
      use_night_remainder: "Mag voor zonsopkomst de nachtrest gebruiken",
      level_sensor: "Lading van de auto (% of km)", level_max: "Volle auto (100 bij %, of de actieradius in km)",
      mode_select: "Stand van de laadpaal (select)", solar_option: "Optie voor zonneladen", full_option: "Optie voor vol vermogen",
      charge_switch: "Laadschakelaar (optioneel; om te stoppen bij de zongrens)", plug_sensor: "Auto aangesloten (optioneel)",
      forecast_today: "Zonverwachting vandaag, kWh (optioneel)", forecast_tomorrow: "Zonverwachting morgen, kWh (optioneel)",
      night_start: "Nachtladen vanaf", night_end: "Nachtladen tot", unplug: "Als de kabel eruit gaat",
    },
    sourcesTitle: "Energiebronnen", nightTitle: "Nachtrest",
    nightSentence: "Voor zonsopkomst mag hij ook gebruiken wat er nog in de thuisbatterij zit.",
    orderHelp: "De zon gaat van boven naar beneden: de verbruiker bovenaan krijgt hem als eerste, na de thuisbatterij.",
    up: "Hoger", down: "Lager",
    discover: "Ontdekken", discoverTitle: "Voorstellen", discovering: "HomeSaldo kijkt rond in je huis…",
    discoverHelp: "Apparaten die op je eigen zon kunnen draaien, de grootste verbruikers eerst. Er wordt niets toegevoegd tot jij kiest, en nieuwe verbruikers beginnen in simulatie.",
    discoverNone: "Niets nieuws gevonden.", discoverShowIgnored: (n) => `${n} verborgen ${n === 1 ? "voorstel" : "voorstellen"} weer tonen`,
    addThis: "Toevoegen", never: "Nooit voorstellen",
    sharedUnit: "Deze delen een buitenunit en worden daarom één verbruiker met één vermogenssensor.",
    evFound: (solar) => `Laadpaal met een zonnestand (${solar}).`,
    discoverLine: (typ, share, kwh) => `meestal ${typ} kW · draait ${share}% van de tijd · ${kwh} kWh per dag`,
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
      notify_load: (c, i, s) =>
        `Tussen ${c.start} en ${c.end}: als ${s.above(i("on_above"))}, ${i("steady_minutes")} minuten lang, ` +
        `dan krijgt ${c.who} "${c.name}: nu is een goed moment". Eén keer per dag, en niet als hij al gedraaid heeft.` +
        (c.morning ? ` Elke ochtend om ${c.morning} het zonvenster van de dag.` : ""),
      ev_load: (c, i) =>
        `'s Nachts (${c.start}–${c.end}) laadt ${c.name} altijd tot ${i("min_level")} ${c.unit}, uit net of batterij. ` +
        (c.forecast ? `Wordt de komende dag zonnig (meer dan ${i("sunny_kwh")} kWh), dan is 's nachts ${i("sunny_night_level")} ${c.unit} genoeg. ` : "") +
        `Daarna volgt de laadpaal de zon, tot ${i("solar_max")} ${c.unit}.`,
    },
  },
};

// Icon paths from Material Design Icons (Apache License 2.0), embedded so the diagram needs nothing else.
const FLOW_ICONS_BASE = {"sun": "M3.33 16H11V13H4L3.33 16M13 16H20.67L20 13H13V16M21.11 18H13V22H22L21.11 18M2 22H11V18H2.89L2 22M11 8H13V11H11V8M15.76 7.21L17.18 5.79L19.3 7.91L17.89 9.33L15.76 7.21M4.71 7.91L6.83 5.79L8.24 7.21L6.12 9.33L4.71 7.91M3 2H6V4H3V2M18 2H21V4H18V2M12 7C14.76 7 17 4.76 17 2H7C7 4.76 9.24 7 12 7Z", "grid": "M8.28,5.45L6.5,4.55L7.76,2H16.23L17.5,4.55L15.72,5.44L15,4H9L8.28,5.45M18.62,8H14.09L13.3,5H10.7L9.91,8H5.38L4.1,10.55L5.89,11.44L6.62,10H17.38L18.1,11.45L19.89,10.56L18.62,8M17.77,22H15.7L15.46,21.1L12,15.9L8.53,21.1L8.3,22H6.23L9.12,11H11.19L10.83,12.35L12,14.1L13.16,12.35L12.81,11H14.88L17.77,22M11.4,15L10.5,13.65L9.32,18.13L11.4,15M14.68,18.12L13.5,13.64L12.6,15L14.68,18.12Z", "home": "M5 20V12H2L12 3L22 12H19V20H5M12 5.69L7 10.19V18H17V10.19L12 5.69M11.5 18V14H9L12.5 7V11H15L11.5 18Z", "battery": "M16 20H8V6H16M16.67 4H15V2H9V4H7.33C6.6 4 6 4.6 6 5.33V20.67C6 21.4 6.6 22 7.33 22H16.67C17.41 22 18 21.41 18 20.67V5.33C18 4.6 17.4 4 16.67 4M15 16H9V19H15V16M15 7H9V10H15V7M15 11.5H9V14.5H15V11.5Z", "switch_load": "M7.5,10.5A1.5,1.5 0 0,1 9,12A1.5,1.5 0 0,1 7.5,13.5C6.66,13.5 6,12.83 6,12A1.5,1.5 0 0,1 7.5,10.5M16.5,10.5A1.5,1.5 0 0,1 18,12A1.5,1.5 0 0,1 16.5,13.5A1.5,1.5 0 0,1 15,12A1.5,1.5 0 0,1 16.5,10.5M4.22,2H19.78C21,2 22,3 22,4.22V19.78A2.22,2.22 0 0,1 19.78,22H4.22C3,22 2,21 2,19.78V4.22A2.22,2.22 0 0,1 4.22,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "climate_load": "M6.59,0.66C8.93,-1.15 11.47,1.06 12.04,4.5C12.47,4.5 12.89,4.62 13.27,4.84C13.79,4.24 14.25,3.42 14.07,2.5C13.65,0.35 16.06,-1.39 18.35,1.58C20.16,3.92 17.95,6.46 14.5,7.03C14.5,7.46 14.39,7.89 14.16,8.27C14.76,8.78 15.58,9.24 16.5,9.06C18.63,8.64 20.38,11.04 17.41,13.34C15.07,15.15 12.53,12.94 11.96,9.5C11.53,9.5 11.11,9.37 10.74,9.15C10.22,9.75 9.75,10.58 9.93,11.5C10.35,13.64 7.94,15.39 5.65,12.42C3.83,10.07 6.05,7.53 9.5,6.97C9.5,6.54 9.63,6.12 9.85,5.74C9.25,5.23 8.43,4.76 7.5,4.94C5.37,5.36 3.62,2.96 6.59,0.66M5,16H7A2,2 0 0,1 9,18V24H7V22H5V24H3V18A2,2 0 0,1 5,16M5,18V20H7V18H5M12.93,16H15L12.07,24H10L12.93,16M18,16H21V18H18V22H21V24H18A2,2 0 0,1 16,22V18A2,2 0 0,1 18,16Z", "ev_load": "M18.92 2C18.72 1.42 18.16 1 17.5 1H6.5C5.84 1 5.29 1.42 5.08 2L3 8V16C3 16.55 3.45 17 4 17H5C5.55 17 6 16.55 6 16V15H18V16C18 16.55 18.45 17 19 17H20C20.55 17 21 16.55 21 16V8L18.92 2M6.5 12C5.67 12 5 11.33 5 10.5S5.67 9 6.5 9 8 9.67 8 10.5 7.33 12 6.5 12M17.5 12C16.67 12 16 11.33 16 10.5S16.67 9 17.5 9 19 9.67 19 10.5 18.33 12 17.5 12M5 7L6.5 2.5H17.5L19 7H5M7 20H11V18L17 21H13V23L7 20Z", "boiler": "M8 2C6.89 2 6 2.89 6 4V16C6 17.11 6.89 18 8 18H9V20H6V22H9C10.11 22 11 21.11 11 20V18H13V20C13 21.11 13.89 22 15 22H18V20H15V18H16C17.11 18 18 17.11 18 16V4C18 2.89 17.11 2 16 2H8M12 4.97A2 2 0 0 1 14 6.97A2 2 0 0 1 12 8.97A2 2 0 0 1 10 6.97A2 2 0 0 1 12 4.97M10 14.5H14V16H10V14.5Z"};
const FLOW_ICONS = { ...FLOW_ICONS_BASE, notify_load: "M14.83,11.17C16.39,12.73 16.39,15.27 14.83,16.83C13.27,18.39 10.73,18.39 9.17,16.83L14.83,11.17M6,2H18A2,2 0 0,1 20,4V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V4A2,2 0 0,1 6,2M7,4A1,1 0 0,0 6,5A1,1 0 0,0 7,6A1,1 0 0,0 8,5A1,1 0 0,0 7,4M10,4A1,1 0 0,0 9,5A1,1 0 0,0 10,6A1,1 0 0,0 11,5A1,1 0 0,0 10,4M12,8A6,6 0 0,0 6,14A6,6 0 0,0 12,20A6,6 0 0,0 18,14A6,6 0 0,0 12,8Z" };

const UI_ICONS = {"up": "M7.41,15.41L12,10.83L16.59,15.41L18,14L12,8L6,14L7.41,15.41Z", "down": "M7.41,8.58L12,13.17L16.59,8.58L18,10L12,16L6,10L7.41,8.58Z", "bell": "M10,21H14A2,2 0 0,1 12,23A2,2 0 0,1 10,21M21,19V20H3V19L5,17V11C5,7.9 7.03,5.17 10,4.29C10,4.19 10,4.1 10,4A2,2 0 0,1 12,2A2,2 0 0,1 14,4C14,4.1 14,4.19 14,4.29C16.97,5.17 19,7.9 19,11V17L21,19M17,11A5,5 0 0,0 12,6A5,5 0 0,0 7,11V18H17V11M19.75,3.19L18.33,4.61C20.04,6.3 21,8.6 21,11H23C23,8.07 21.84,5.25 19.75,3.19M1,11H3C3,8.6 3.96,6.3 5.67,4.61L4.25,3.19C2.16,5.25 1,8.07 1,11Z", "pause": "M13,16V8H15V16H13M9,16V8H11V16H9M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4Z", "night": "M17.75,4.09L15.22,6.03L16.13,9.09L13.5,7.28L10.87,9.09L11.78,6.03L9.25,4.09L12.44,4L13.5,1L14.56,4L17.75,4.09M21.25,11L19.61,12.25L20.2,14.23L18.5,13.06L16.8,14.23L17.39,12.25L15.75,11L17.81,10.95L18.5,9L19.19,10.95L21.25,11M18.97,15.95C19.8,15.87 20.69,17.05 20.16,17.8C19.84,18.25 19.5,18.67 19.08,19.07C15.17,23 8.84,23 4.94,19.07C1.03,15.17 1.03,8.83 4.94,4.93C5.34,4.53 5.76,4.17 6.21,3.85C6.96,3.32 8.14,4.21 8.06,5.04C7.79,7.9 8.75,10.87 10.95,13.06C13.14,15.26 16.1,16.22 18.97,15.95M17.33,17.97C14.5,17.81 11.7,16.64 9.53,14.5C7.36,12.31 6.2,9.5 6.04,6.68C3.23,9.82 3.34,14.64 6.35,17.66C9.37,20.67 14.19,20.78 17.33,17.97Z", "chart": "M22,21H2V3H4V19H6V10H10V19H12V6H16V19H18V14H22V21Z", "washer": "M14.83,11.17C16.39,12.73 16.39,15.27 14.83,16.83C13.27,18.39 10.73,18.39 9.17,16.83L14.83,11.17M6,2H18A2,2 0 0,1 20,4V20A2,2 0 0,1 18,22H6A2,2 0 0,1 4,20V4A2,2 0 0,1 6,2M7,4A1,1 0 0,0 6,5A1,1 0 0,0 7,6A1,1 0 0,0 8,5A1,1 0 0,0 7,4M10,4A1,1 0 0,0 9,5A1,1 0 0,0 10,6A1,1 0 0,0 11,5A1,1 0 0,0 10,4M12,8A6,6 0 0,0 6,14A6,6 0 0,0 12,20A6,6 0 0,0 18,14A6,6 0 0,0 12,8Z", "leaf": "M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,8 17,8 17,8Z"};

const VIEW_ICONS = { flows: "M22 5H4V2H2V22H22V20H4V9C8.09 9 10.13 11 12.29 13.21S17.09 18 22 18V16C17.91 16 15.87 14 13.71 11.79S8.91 7 4 7H22Z", circles: "M15,4A8,8 0 0,1 23,12A8,8 0 0,1 15,20A8,8 0 0,1 7,12A8,8 0 0,1 15,4M15,18A6,6 0 0,0 21,12A6,6 0 0,0 15,6A6,6 0 0,0 9,12A6,6 0 0,0 15,18M3,12C3,14.61 4.67,16.83 7,17.65V19.74C3.55,18.85 1,15.73 1,12C1,8.27 3.55,5.15 7,4.26V6.35C4.67,7.17 3,9.39 3,12Z" };

const COLORS = { sun: "#f2b134", grid: "#7aa2d6", battery: "#2bb091", on: "#2bb091", manual: "#a371f7" };

const MODE_ICONS = {
  auto: "mdi:alpha-a-circle-outline", on: "mdi:power", off: "mdi:power-off", leave: "mdi:pause-circle-outline",
  full: "mdi:lightning-bolt", solar: "mdi:white-balance-sunny",
};

const LEVEL_RULES = ["min_level", "sunny_night_level", "solar_max"];

const NOTIFY_DEFAULTS = {
  window_start: "09:00:00", window_end: "17:00:00", nominal_power_kw: 2, morning: true, morning_time: "08:30:00", run_hours: 2,
  notify_services: [],
};

const EV_DEFAULTS = {
  window_start: "23:00:00", window_end: "07:00:00", revert: "unplug", nominal_power_kw: 11, level_unit: "%", level_max: 100,
};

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
    this._view = "flows";
    try {
      this._view = window.localStorage.getItem("homesaldo.view") || "flows";
    } catch (err) {
      // No storage available: just use the default.
    }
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
    const names = this._modeNames(c);
    return `<div class="modes">${c.modes
      .map((mode) => {
        const active = c.mode === mode;
        const cls = active ? (mode === "auto" ? "mode active" : "mode active manual") : "mode";
        const long = (c.type === "ev_load" && t.evModesLong[mode]) || names[mode] || mode;
        return `<button class="${cls}" title="${esc(long)}" data-mode="${mode}" data-entity="${esc(c.entities.mode)}">
          <ha-icon icon="${MODE_ICONS[mode] || "mdi:circle-outline"}"></ha-icon><span>${esc(names[mode] || mode)}</span></button>`;
      })
      .join("")}</div>`;
  }

  _modeNames(c) {
    const t = this._t;
    return c.type === "ev_load" ? t.evModes : c.type === "notify_load" ? t.notifyModes : t.modes;
  }

  _applianceCard(c) {
    const t = this._t;
    const hub = this._data.hub;
    let state = c.on === null ? t.unavailable : c.on ? t.on : t.off;
    if (c.notify) {
      const n = c.notify;
      state = n.busy ? t.notifyState.running : n.ran_today ? t.notifyState.ranToday : n.sent_live ? t.notifyState.sent : t.notifyState.waiting;
    }
    if (c.ev) {
      state = c.ev.plugged === false ? t.ev.unplugged
        : c.on ? t.ev.charging(c.power_kw ? `${this._fmt(c.power_kw)} kW` : "") : t.ev.notCharging;
    }
    return `<div class="card comp ${c.simulation ? "simulated" : ""} ${c.mode !== "auto" ? "override" : ""}" data-card="${esc(c.id)}">
      <div class="comp-head"><span class="name">${esc(c.name)}</span><span class="type">${esc(t.types[c.type] || c.type)}</span>
        ${c.simulation ? `<span class="badge">${t.sim}</span>` : ""}</div>
      <div class="state ${c.on ? "on" : ""}">${state}</div>
      <div class="reason">${esc(c.reason || (hub.warming_up ? t.warmup : ""))}</div>
      ${c.notify?.window ? `<div class="help">${esc(t.windowToday(c.notify.window))}</div>` : ""}
      ${c.ev ? this._evBar(c) : ""}
      ${this._modeRow(c)}
    </div>`;
  }

  // One bar from empty to full: night charging up to "always", the sun up to its limit.
  _evBar(c) {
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
    const tag = (key, cls, label) =>
      `<span class="tag" data-tag="${key}"><i class="knob-i ${cls}"></i>${esc(label)} <b>${Math.round(r[key])}</b> ${esc(unit)}</span>`;
    return `<div class="evbar" data-ev="${esc(c.id)}" data-max="${max}">
      <div class="track">
        <div class="zone night" style="width:${pct(r.min_level)}%"></div>
        <div class="zone sun" style="left:${pct(r.min_level)}%;width:${Math.max(0, pct(r.solar_max) - pct(r.min_level))}%"></div>
        <div class="zone stop" style="left:${pct(r.solar_max)}%;right:0"></div>
        ${level !== null && level !== undefined ? `<div class="car ${ev.plugged === false ? "away" : ""}" style="left:${pct(level)}%">
          <svg viewBox="0 0 24 24"><path d="${FLOW_ICONS.ev_load}"/></svg><span>${Math.round(level)} ${esc(unit)}</span></div>` : ""}
        ${range("min_level", "min")}${hasForecast ? range("sunny_night_level", "sunny") : ""}${range("solar_max", "max")}
      </div>
      <div class="tags">${tag("min_level", "min", t.ev.always)}${hasForecast ? tag("sunny_night_level", "sunny", t.ev.sunnyNight) : ""}${tag("solar_max", "max", t.ev.sunUpTo)}</div>
    </div>`;
  }

  _render_dashboard() {
    const t = this._t;
    const hub = this._data.hub;
    const comps = this._data.components;
    const simCount = comps.filter((c) => c.simulation).length;
    const manual = comps.filter((c) => c.mode !== "auto");

    const views = ["flows", "circles"]
      .map((view) => `<button class="seg ${this._view === view ? "active" : ""}" data-view="${view}">
        <svg viewBox="0 0 24 24"><path d="${VIEW_ICONS[view]}"/></svg>${t.views[view]}</button>`)
      .join("");
    const diagram = this._view === "circles"
      ? `<div class="flowsvg">${this._flowSvg(hub, comps)}</div>`
      : `<div class="sankey">${this._sankey(hub, comps)}</div>`;
    const flow = `<div class="viewbar">${this._todayStrip()}<span class="grow"></span>${views}</div>${diagram}`;

    const night = hub.night?.enabled && hub.night.text
      ? `<span class="chip night ${hub.night.active ? "active" : ""}"><svg viewBox="0 0 24 24"><path d="${UI_ICONS.night}"/></svg>${esc(hub.night.text)}</span>` : "";
    const pausedChip = hub.paused
      ? `<span class="chip paused"><svg viewBox="0 0 24 24"><path d="${UI_ICONS.pause}"/></svg>${esc(hub.paused === "switch" ? t.paused : t.pausedBy(hub.paused))}</span>
         ${hub.paused === "switch" && hub.active_entity ? `<button class="link" data-active="on">${t.resume}</button>` : ""}`
      : "";
    const pauseBtn = !hub.paused && hub.active_entity && this._isAdmin
      ? `<button class="link pause-btn" data-active="off"><svg viewBox="0 0 24 24"><path d="${UI_ICONS.pause}"/></svg>${t.pause}</button>` : "";
    const status = `<div class="statusline">${pausedChip}
      <span class="chip sim">${t.simulationCount(simCount, comps.length)}</span>${night}
      ${manual.length ? `<span class="chip manual">${t.overrideActive}: ${manual.map((c) => `${esc(c.name)} ${esc((c.type === "ev_load" && t.evModesLong[c.mode]) || this._modeNames(c)[c.mode] || c.mode)}`).join(", ")}</span>
        <button class="link" data-all-auto>${t.allAuto}</button>` : ""}<span class="grow"></span>${pauseBtn}</div>`;

    const cards = comps.length ? comps.map((c) => this._applianceCard(c)).join("") : `<div class="card">${t.noAppliances}</div>`;
    return `${flow}${status}<div class="cards">${cards}</div>`;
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
          return `<circle r="4.2" fill="${color}"><animateMotion dur="${dur.toFixed(2)}s" begin="${begin.toFixed(2)}s" repeatCount="indefinite" path="${d}" ${order}/></circle>`;
        })
        .join("");
    };
    const line = (d, kw, color, reverse) => {
      const active = kw !== null && Math.abs(kw) >= 0.03;
      return `<path d="${d}" class="${active ? "ln" : "ln idle"}" style="stroke:${active ? color : ""}"/>${dots("", d, kw, color, reverse)}`;
    };
    const icon = (name, color, size, y) => {
      const sc = size / 24;
      return `<path d="${FLOW_ICONS[name]}" fill="${color}" transform="translate(${-12 * sc},${y}) scale(${sc})"/>`;
    };
    // labelAt: "below", "above" or "" (no outside label).
    const node = (key, label, color, value, sub, extra = "", labelAt = "below") => {
      const [x, y] = nodes[key];
      const labelY = labelAt === "above" ? -R - 10 : R + 16;
      return `<g transform="translate(${x},${y})">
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
    svg += line("M104,204 L180,204", grid, COLORS.grid, grid !== null && grid < 0);
    if (hub.has_battery) svg += line("M260,204 L336,204", batt, COLORS.battery, batt !== null && batt < 0);

    // Appliances in a row under the house.
    const n = comps.length;
    const r = n > 5 ? 22 : 28;
    const span = Math.min(340, (n - 1) * 120);
    const xs = comps.map((_, i) => (n === 1 ? 220 : 220 - span / 2 + (i * span) / (n - 1)));
    comps.forEach((c, i) => {
      const x = xs[i];
      const d = `M220,244 C220,295 ${x},290 ${x},${350 - r}`;
      const color = c.mode !== "auto" ? COLORS.manual : COLORS.on;
      const kw = c.power_kw > 0.01 ? c.power_kw : 0;
      svg += line(d, kw, color, false);
    });

    const soc = hub.battery_soc;
    const circ = 2 * Math.PI * (R + 5);
    const socRing = hub.has_battery && soc !== null
      ? `<circle r="${R + 5}" class="ring-bg"/><circle r="${R + 5}" class="ring" style="stroke:${COLORS.battery}"
          stroke-dasharray="${(circ * Math.max(0, Math.min(100, soc))) / 100} ${circ}" transform="rotate(-90)"/>`
      : "";
    svg += node("sun", t.sun, COLORS.sun, `${this._fmt(solar)} kW`, "", "", "above");
    svg += node("grid", t.grid, COLORS.grid, grid === null ? "–" : `${this._fmt(Math.abs(grid))} kW`,
      grid !== null && grid > 0.03 ? t.importing : grid !== null && grid < -0.03 ? t.exporting : "");
    svg += node("home", t.house, "var(--primary-text-color)", `${this._fmt(hub.house_kw)} kW`, t.house, "", "");
    if (hub.has_battery) {
      svg += node("batt", t.battery, COLORS.battery, soc !== null ? `${this._fmt(soc, 0)}%` : "–",
        batt !== null && batt > 0.03 ? `${t.charging} ${this._fmt(batt)}` : batt !== null && batt < -0.03 ? `${t.discharging} ${this._fmt(-batt)}` : t.idle,
        socRing);
    }

    comps.forEach((c, i) => {
      const x = xs[i];
      const y = 350;
      const color = c.mode !== "auto" ? COLORS.manual : c.on ? COLORS.on : "var(--secondary-text-color)";
      const name = c.name.length > 14 ? `${c.name.slice(0, 13)}…` : c.name;
      svg += `<g transform="translate(${x},${y})" class="app" data-jump="${esc(c.id)}">
        <circle r="${r}" class="nd ${c.simulation ? "sim" : ""}" style="stroke:${color}"/>
        ${icon(c.type, color, r > 24 ? 20 : 16, r > 24 ? -16 : -13)}
        <text y="${r > 24 ? 13 : 11}" class="val small">${c.power_kw > 0.01 ? `${this._fmt(c.power_kw)} kW` : c.on === null ? "–" : c.on ? t.on : t.off}</text>
        <text y="${r + 14}" class="lbl">${esc(name)}</text>
        ${c.simulation ? `<text x="${r * 0.72}" y="${-r * 0.72}" class="simtag">${t.sim}</text>` : ""}</g>`;
    });

    const height = n ? 410 : 280;
    return `<svg viewBox="0 0 440 ${height}" role="img" aria-label="${esc(t.sun)}, ${esc(t.grid)}, ${esc(t.home)}">${svg}</svg>`;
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
      const n = c.notify;
      const idle = n ? (n.ran_today ? t.notifyState.ranToday : n.sent_live ? t.notifyState.sent : t.notifyState.waiting)
        : c.on && c.simulation ? t.simWouldRun : c.on ? t.on : t.off;
      const sub = value > EPS ? `${kw(value)} · ${this._fmt(sunShare * 100, 0)}% ${t.sunWord}` : idle;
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
        const digits = (key) => (["off_delay", "steady_minutes"].includes(key) || LEVEL_RULES.includes(key) ? 0 : 1);
        const input = (key) =>
          `<input data-rule="${key}" data-entity="${esc(c.entities.rules[key])}" value="${this._fmt(c.rules[key], digits(key))}" inputmode="decimal">`;
        const ctx = {
          name: esc(c.name),
          start: esc((c.config.window_start || "08:00").slice(0, 5)),
          end: esc((c.config.window_end || "20:00").slice(0, 5)),
          outside: !!c.config.outside_sensor,
          heat: c.config.hvac_mode === "heat",
          unit: esc(c.ev?.unit || "%"),
          who: esc((c.data.notify_services || []).map((x) => String(x).replace(/^notify\.(mobile_app_)?/, "")).join(", ") || "–"),
          morning: c.data.morning === false ? "" : esc((c.data.morning_time || "08:30").slice(0, 5)),
          forecast: !!(c.data.forecast_today || c.data.forecast_tomorrow),
        };
        const sentence = (t.rules[c.type] || t.rules.switch_load)(ctx, input, signal);
        const ids = this._data.components.map((x) => x.id);
        const pos = ids.indexOf(c.id);
        const move = this._isAdmin && ids.length > 1
          ? `<span class="move"><button class="icon-btn" data-move="${esc(c.id)}" data-dir="-1" title="${t.up}" ${pos === 0 ? "disabled" : ""}>
              <svg viewBox="0 0 24 24"><path d="${UI_ICONS.up}"/></svg></button><button class="icon-btn" data-move="${esc(c.id)}" data-dir="1"
              title="${t.down}" ${pos === ids.length - 1 ? "disabled" : ""}><svg viewBox="0 0 24 24"><path d="${UI_ICONS.down}"/></svg></button></span>`
          : "";
        const manage = this._isAdmin
          ? `<div class="manage"><button class="link" data-edit="${esc(c.id)}">${t.edit}</button>
             <button class="link danger" data-remove="${esc(c.id)}">${t.remove}</button></div>`
          : "";
        return `<div class="card comp">
          <div class="comp-head">${move}<span class="prio" title="${esc(t.orderHelp)}">${c.priority || ""}</span>
            <span class="name">${esc(c.name)}</span><span class="type">${esc(t.types[c.type] || c.type)}</span>${manage}</div>
          <p class="sentence">${sentence}${c.data.use_night_remainder ? ` ${t.nightSentence}` : ""}</p>
          ${c.ev ? this._evBar(c) : ""}
          <div class="power">${esc(this._powerLine(c))}
            ${c.suggestion && c.entities.rules.on_above && c.type !== "ev_load" ? `<button class="link" data-suggest="${esc(c.id)}">${t.suggest}</button>` : ""}</div>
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
    const add = this._isAdmin
      ? `<div class="actions"><button class="primary" data-add>${t.add}</button>
          <button class="secondary" data-discover><ha-icon icon="mdi:magnify"></ha-icon>${t.discover}</button></div>`
      : "";
    const discover = this._discover && this._isAdmin ? this._discoverCard() : "";
    const order = this._data.components.length > 1 ? `<p class="help order-help">${t.orderHelp}</p>` : "";
    return `${add}${discover}${order}${cards || `<div class="card">${t.noAppliances}</div>`}`;
  }

  _discoverCard() {
    const t = this._t;
    const d = this._discover;
    const head = `<div class="comp-head"><span class="name">${t.discoverTitle}</span>
      <button class="link close" data-discover-close aria-label="close">×</button></div>`;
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
          <div class="sug-t"><b>${esc(c.name)}</b> <span class="type">${esc(t.types[c.type] || c.type)}</span>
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

  _todayStrip() {
    const t = this._t;
    const d = this._data.energy?.today;
    if (!d || !d.solar) return "";
    const sim = Object.values(d.simulated || {}).reduce((a, v) => a + v.sun, 0);
    return `<div class="today"><span><b>${t.today}</b></span>
      <span class="sun-c">☀ ${this._fmt(d.solar)} kWh</span>
      <span>${t.usedOwn.toLowerCase()} <b>${this._fmt(d.used)}</b> kWh${d.self_consumption !== null ? ` (${d.self_consumption}%)` : ""}</span>
      <span>${t.exportedT.toLowerCase()} <b>${this._fmt(d.exported)}</b> kWh</span>
      ${sim > 0.05 ? `<span class="sim-c">SIM +${this._fmt(sim)} kWh</span>` : ""}</div>`;
  }

  _render_overview() {
    const t = this._t;
    const energy = this._data.energy || { today: null, days: [] };
    const d = energy.today;
    const comps = this._data.components;
    const tile = (label, value, sub, cls = "") =>
      `<div class="tile ${cls}"><div class="label">${esc(label)}</div><div class="value">${value}</div><div class="sub">${sub || ""}</div></div>`;
    const todayCard = d && d.solar + d.imported > 0
      ? `<div class="card"><h3>${t.today}</h3><div class="tiles">
          ${tile(t.generated, `${this._fmt(d.solar)} kWh`, "", "sun")}
          ${tile(t.usedOwn, `${this._fmt(d.used)} kWh`, d.self_consumption !== null ? `${d.self_consumption}%` : "")}
          ${tile(t.exportedT, `${this._fmt(d.exported)} kWh`, "", "grid")}
          ${tile(t.importedT, `${this._fmt(d.imported)} kWh`, d.self_sufficiency !== null ? `${d.self_sufficiency}% ${t.selfSufficient}` : "")}
        </div></div>`
      : `<div class="card">${t.noData}</div>`;

    // The last 7 days, oldest first.
    const days = [d, ...(energy.days || [])].filter(Boolean).slice(0, 7).reverse();
    const lang = this._t === TEXTS.nl ? "nl-NL" : "en-GB";
    const max = Math.max(1, ...days.map((x) => x.solar + 0.001));
    // Drawn at the real width, so the numbers stay readable on a phone.
    const W = Math.round(Math.max(300, Math.min(1000, (this.clientWidth || 800) - 66)));
    const H = 190, top = 22, gap = W < 500 ? 8 : 18;
    const bw = (W - gap * (days.length + 1)) / Math.max(1, days.length);
    const bars = days.map((x, i) => {
      const left = gap + i * (bw + gap);
      const hUsed = (x.used / max) * (H - 26 - top), hExp = (x.exported / max) * (H - 26 - top);
      const label = new Date(`${x.day}T12:00:00`).toLocaleDateString(lang, { weekday: "short" });
      return `<g><title>${esc(x.day)}: ${this._fmt(x.solar)} kWh, ${this._fmt(x.used)} ${t.legendUsed}, ${this._fmt(x.exported)} ${t.legendExported}</title>
        <rect x="${left}" y="${H - 20 - hUsed}" width="${bw}" height="${hUsed}" rx="3" class="b-used"/>
        <rect x="${left}" y="${H - 20 - hUsed - hExp}" width="${bw}" height="${hExp}" rx="3" class="b-exp"/>
        <text x="${left + bw / 2}" y="${H - 5}" class="b-lbl">${esc(label)}</text>
        <text x="${left + bw / 2}" y="${H - 25 - hUsed - hExp}" class="b-val">${this._fmt(x.solar, 0)}</text></g>`;
    }).join("");
    const weekSolar = days.reduce((a, x) => a + x.solar, 0);
    const weekUsed = days.reduce((a, x) => a + x.used, 0);
    const weekCard = days.length
      ? `<div class="card"><h3>${t.lastDays}</h3>
          <p class="help">${t.weekLine(this._fmt(weekSolar, 0), weekSolar > 0 ? Math.round((100 * weekUsed) / weekSolar) : 0)}</p>
          <svg class="week" viewBox="0 0 ${W} ${H}" style="max-width:${W}px">${bars}</svg>
          <div class="legend2"><span class="dot used"></span>${t.legendUsed}<span class="dot exp"></span>${t.legendExported}</div></div>`
      : "";

    const rows = comps
      .map((c) => {
        const a = d?.appliances?.[c.id];
        if (!a || a.kwh < 0.01) return "";
        const own = Math.round((100 * (a.sun + a.battery)) / a.kwh);
        return `<tr><td><b>${esc(c.name)}</b></td><td class="num">${this._fmt(a.kwh)} kWh</td>
          <td class="barcell"><div class="mini"><div style="width:${own}%"></div></div></td><td class="num">${own}% ${t.ownShare}</td></tr>`;
      })
      .join("");
    const appliancesCard = rows ? `<div class="card"><h3>${t.appliancesToday}</h3><table>${rows}</table></div>` : "";

    const simRows = comps
      .filter((c) => c.simulation && c.type !== "ev_load" && c.type !== "notify_load")
      .map((c) => {
        let sun = 0, other = 0;
        for (const x of days) {
          sun += x.simulated?.[c.id]?.sun || 0;
          other += x.simulated?.[c.id]?.other || 0;
        }
        const live = this._isAdmin && c.entities.simulation
          ? `<button class="link" data-go-live="${esc(c.id)}">${t.goLive}</button>` : "";
        return `<div class="simrow"><b>${esc(c.name)}</b><span class="help">${sun + other > 0.01 ? t.simLine(this._fmt(sun), this._fmt(other)) : t.simNone}</span>${live}</div>`;
      })
      .join("");
    const simCard = simRows ? `<div class="card"><h3>${t.simReport}</h3>${simRows}</div>` : "";
    return `${todayCard}${weekCard}${appliancesCard}${simCard}`;
  }

  _render_settings() {
    if (this._form?.kind !== "sources") {
      const s = this._data.sources;
      this._sourcesDraft = {
        solar_sensors: [...s.solar], grid_sensor: s.grid, grid_import_positive: s.import_positive,
        control_signal: s.control_signal || "solar_power", battery_soc_sensor: s.battery_soc || "",
        battery_power_sensor: s.battery_power || "", battery_charge_positive: s.battery_charge_positive,
        battery_first_soc: s.battery_first_soc ?? 0, pause_entity: s.pause_entity || "", night_remainder: !!s.night_remainder, night_keep_soc: s.night_keep_soc ?? 30,
        night_forecast_sensor: s.night_forecast_sensor || "", night_refill_kwh: s.night_refill_kwh ?? 10, night_minutes: s.night_minutes ?? 120,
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

  _listField(field, label, value, options) {
    const list = `dl-${field}`;
    const chips = (value || [])
      .map((v, i) => `<span class="chip-e"><code>${esc(v)}</code><button class="x" data-chip-remove="${field}" data-index="${i}">×</button></span>`)
      .join("");
    return `<div class="field"><span>${label}</span><div class="chips">${chips}</div>
      <div class="addrow"><input list="${list}" data-chip-input="${field}" placeholder="notify.…">
      <datalist id="${list}">${options.map((o) => `<option value="${esc(o)}"></option>`).join("")}</datalist>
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
    const isEv = d.component_type === "ev_load";
    const levelOk = (id, st) => id.startsWith("sensor.") && ["%", "km", "mi"].includes(st.attributes.unit_of_measurement);
    const kwh = (id, st) => id.startsWith("sensor.") && ["kWh", "Wh"].includes(st.attributes.unit_of_measurement);
    const options = this._hass.states[d.mode_select]?.attributes?.options || [];
    const optionField = (field, label) =>
      options.length ? this._selectField(field, label, d[field], options.map((o) => [o, o])) : this._textField(field, label, d[field]);
    const evFields = () =>
      this._entityField("level_sensor", f.level_sensor, d.level_sensor, levelOk, false) +
      this._textField("level_max", f.level_max, d.level_max, "number", "1") +
      this._entityField("mode_select", f.mode_select, d.mode_select, (id) => id.startsWith("select."), false) +
      `<div class="two">${optionField("solar_option", f.solar_option)}${optionField("full_option", f.full_option)}</div>` +
      this._entityField("charge_switch", f.charge_switch, d.charge_switch, (id) => id.startsWith("switch."), false) +
      this._entityField("plug_sensor", f.plug_sensor, d.plug_sensor, (id) => id.startsWith("binary_sensor.") || id.startsWith("sensor."), false) +
      `<div class="two">${this._entityField("forecast_today", f.forecast_today, d.forecast_today, kwh, false)}
        ${this._entityField("forecast_tomorrow", f.forecast_tomorrow, d.forecast_tomorrow, kwh, false)}</div>`;
    const isNotify = d.component_type === "notify_load";
    const services = Object.keys(this._hass.services?.notify || {}).sort().map((n) => `notify.${n}`);
    const notifyFields = () =>
      this._listField("notify_services", f.notify_services, d.notify_services || [], services) +
      this._entityField("busy_sensor", f.busy_sensor, d.busy_sensor,
        (id, st) => id.startsWith("binary_sensor.") || (id.startsWith("sensor.") && ["W", "kW"].includes(st.attributes.unit_of_measurement)), false) +
      this._entityField("forecast_today", f.forecast_today, d.forecast_today, kwh, false) +
      `<div class="two">${this._textField("run_hours", f.run_hours, d.run_hours, "number", "0.5")}
        ${this._textField("morning_time", f.morning_time, (d.morning_time || "").slice(0, 5), "time")}</div>` +
      this._checkField("morning", f.morning, d.morning !== false);
    const typeFields = isNotify
      ? notifyFields()
      : isEv
      ? evFields()
      : d.component_type === "climate_load"
        ? this._entityField("target_entities", f.target_entities, d.target_entities, (id) => id.startsWith("climate."), true) +
          this._selectField("hvac_mode", f.hvac_mode, d.hvac_mode, [["cool", f.cool], ["heat", f.heat]]) +
          this._entityField("outside_sensor", f.outside_sensor, d.outside_sensor, temp, false)
        : this._entityField("target_entity", f.target_entity, d.target_entity,
            (id) => ["switch.", "input_boolean.", "light."].some((p) => id.startsWith(p)), false);
    return `<div class="card form">
      ${this._textField("title", f.name, this._form.title)}
      ${this._form.subentry_id ? "" : this._selectField("component_type", f.type, d.component_type,
        [["switch_load", t.types.switch_load], ["climate_load", t.types.climate_load], ["ev_load", t.types.ev_load],
         ["notify_load", t.types.notify_load]])}
      ${typeFields}
      <div class="two">${this._textField("window_start", isEv ? f.night_start : f.window_start, (d.window_start || "").slice(0, 5), "time")}
        ${this._textField("window_end", isEv ? f.night_end : f.window_end, (d.window_end || "").slice(0, 5), "time")}</div>
      ${["switch_load", "climate_load"].includes(d.component_type) ? this._checkField("use_night_remainder", f.use_night_remainder, d.use_night_remainder) : ""}
      ${isEv ? "" : `<div class="two">${this._textField("min_on_minutes", f.min_on_minutes, d.min_on_minutes, "number", "1")}
        ${this._textField("min_off_minutes", f.min_off_minutes, d.min_off_minutes, "number", "1")}</div>`}
      ${this._entityField("power_sensors", d.component_type === "climate_load" ? f.power_sensors_climate : f.power_sensors, d.power_sensors || [],
        (id, st) => id.startsWith("sensor.") && ["W", "kW"].includes(st.attributes.unit_of_measurement), true)}
      <div class="two">${this._textField("nominal_power_kw", isNotify ? f.expected_kw : f.nominal_power_kw, d.nominal_power_kw, "number", "0.1")}
        ${this._selectField("revert", f.revert, d.revert,
          [...(isEv ? [["unplug", f.unplug]] : []), ["midnight", f.midnight], ["never", f.never]])}</div>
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
      ${this._textField("battery_first_soc", f.battery_first_soc, d.battery_first_soc ?? 0, "number", "5")}
      ${this._entityField("pause_entity", f.pause_entity, d.pause_entity,
        (id) => ["input_boolean.", "binary_sensor.", "switch."].some((p) => id.startsWith(p)), false)}
      <h3>${t.nightTitle}</h3>
      ${this._checkField("night_remainder", f.night_remainder, d.night_remainder)}
      ${d.night_remainder ? `<div class="two">${this._textField("night_keep_soc", f.night_keep_soc, d.night_keep_soc ?? 30, "number", "5")}
        ${this._textField("night_minutes", f.night_minutes, d.night_minutes ?? 120, "number", "15")}</div>
        <div class="two">${this._entityField("night_forecast_sensor", f.night_forecast_sensor, d.night_forecast_sensor,
          (id, st) => id.startsWith("sensor.") && ["kWh", "Wh"].includes(st.attributes.unit_of_measurement), false)}
        ${this._textField("night_refill_kwh", f.night_refill_kwh, d.night_refill_kwh ?? 10, "number", "0.5")}</div>` : ""}
      <hr>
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
    on("[data-active]", "click", (el) => {
      const entity = this._data.hub.active_entity;
      if (entity) this._call("switch", el.dataset.active === "on" ? "turn_on" : "turn_off", { entity_id: entity });
    });
    on("[data-go-live]", "click", (el) => {
      const c = this._data.components.find((x) => x.id === el.dataset.goLive);
      if (c && window.confirm(this._t.goLiveConfirm(c.name))) this._call("switch", "turn_off", { entity_id: c.entities.simulation });
    });
    on("[data-move]", "click", (el) => {
      const ids = this._data.components.map((x) => x.id);
      const from = ids.indexOf(el.dataset.move);
      const to = from + Number(el.dataset.dir);
      if (from < 0 || to < 0 || to >= ids.length) return;
      [ids[from], ids[to]] = [ids[to], ids[from]];
      // Show the new order at once; the next refresh confirms it.
      const byId = Object.fromEntries(this._data.components.map((x) => [x.id, x]));
      this._data.components = ids.map((id, i) => ({ ...byId[id], priority: i + 1 }));
      this._render();
      this._hass.callWS({ type: "homesaldo/order", ids }).then(() => setTimeout(() => this._load(), 300));
    });
    on("[data-view]", "click", (el) => {
      this._view = el.dataset.view;
      try {
        window.localStorage.setItem("homesaldo.view", this._view);
      } catch (err) {
        // Not remembered, but the view still changes.
      }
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
      const typeDefaults = c.type === "ev_load" ? EV_DEFAULTS : c.type === "notify_load" ? NOTIFY_DEFAULTS : {};
      this._form = { kind: "appliance", subentry_id: c.id, title: c.name, data: { ...APPLIANCE_DEFAULTS, ...typeDefaults, ...c.data } };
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
      if (field === "night_remainder") this._render();
      if (field === "component_type") {
        const base = value === "ev_load" ? EV_DEFAULTS : value === "notify_load" ? NOTIFY_DEFAULTS
          : { window_start: "08:00:00", window_end: "20:00:00", revert: "midnight", nominal_power_kw: value === "climate_load" ? 1 : 0.4 };
        Object.assign(data, base);
        if (value === "ev_load" && data.mode_select) Object.assign(data, this._guessOptions(data.mode_select));
        this._render();
      }
      if (field === "level_sensor") {
        const unit = this._hass.states[value]?.attributes?.unit_of_measurement || "%";
        data.level_unit = unit;
        if (unit === "%") data.level_max = 100;
        else if (!data.level_max || data.level_max === 100) data.level_max = 450;
        this._render();
      }
      if (field === "mode_select") {
        Object.assign(data, this._guessOptions(value));
        this._render();
      }
    });
    on("input[data-level-rule]", "input", (el) => this._evDrag(el));
    on("input[data-level-rule]", "change", (el) => {
      const bar = el.closest(".evbar");
      const value = (key) => Number(bar.querySelector(`[data-level-rule="${key}"]`)?.value ?? NaN);
      const key = el.dataset.levelRule;
      let v = Number(el.value);
      // Keep the order: sunny night <= always <= sun limit.
      if (key === "min_level" && v > value("solar_max")) v = value("solar_max");
      if (key === "solar_max" && v < value("min_level")) v = value("min_level");
      if (key === "sunny_night_level" && v > value("min_level")) v = value("min_level");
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
      if (this._form.candidate && this._discover?.candidates) {
        this._discover = { ...this._discover, candidates: this._discover.candidates.filter((x) => x.key !== this._form.candidate) };
      }
      if (this._form.subentry_id) message.subentry_id = this._form.subentry_id;
      this._ws(message);
    });
    on("[data-save-sources]", "click", () => {
      const data = { ...this._formData() };
      for (const key of ["battery_soc_sensor", "battery_power_sensor", "night_forecast_sensor", "pause_entity"]) if (!data[key]) delete data[key];
      this._ws({ type: "homesaldo/sources/save", data });
    });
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
    const min = values.min_level ?? 0;
    const top = values.solar_max ?? max;
    bar.querySelector(".zone.night").style.width = pct(min);
    const sun = bar.querySelector(".zone.sun");
    sun.style.left = pct(min);
    sun.style.width = `${Math.max(0, ((top - min) / max) * 100)}%`;
    bar.querySelector(".zone.stop").style.left = pct(top);
    bar.querySelectorAll("[data-tag]").forEach((tag) => {
      const v = values[tag.dataset.tag];
      if (v !== undefined) tag.querySelector("b").textContent = Math.round(v);
    });
  }

  _cleanAppliance(d) {
    const keep = ["component_type", "window_start", "window_end", "min_on_minutes", "min_off_minutes", "nominal_power_kw", "revert",
      "power_sensors", "initial_rules"];
    if (["switch_load", "climate_load"].includes(d.component_type)) keep.push("use_night_remainder");
    const typeKeys = {
      climate_load: ["target_entities", "hvac_mode", "outside_sensor"],
      ev_load: ["level_sensor", "level_unit", "level_max", "mode_select", "solar_option", "full_option",
        "charge_switch", "plug_sensor", "forecast_today", "forecast_tomorrow"],
      notify_load: ["notify_services", "busy_sensor", "forecast_today", "run_hours", "morning", "morning_time"],
    }[d.component_type] || ["target_entity"];
    const out = {};
    for (const key of [...keep, ...typeKeys]) if (d[key] !== undefined && d[key] !== "" && d[key] !== null) out[key] = d[key];
    if (out.level_max !== undefined) out.level_max = Number(out.level_max);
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
  .flowsvg .simtag { fill: var(--secondary-text-color); font-size: 8.5px; letter-spacing: 0.5px; text-anchor: start; }
  .flowsvg .app { cursor: pointer; }
  .viewbar { display: flex; align-items: center; gap: 0; margin-bottom: -8px; flex-wrap: wrap; row-gap: 8px; }
  .viewbar .grow { flex: 1; }
  .today { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 13px; color: var(--secondary-text-color); align-items: center; }
  .today b { color: var(--primary-text-color); font-weight: 600; }
  .today .sun-c { color: var(--hs-sun); }
  .today .sim-c { border: 1px dashed var(--secondary-text-color); border-radius: 6px; padding: 0 6px; }
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-top: 8px; }
  .tile { border: 1px solid var(--divider-color); border-radius: 10px; padding: 10px 12px; }
  .tile.sun .value { color: var(--hs-sun); }
  .tile.grid .value { color: var(--hs-grid); }
  .card h3 { margin: 0 0 4px; font-size: 16px; }
  svg.week { width: 100%; height: auto; display: block; margin-top: 8px; }
  .b-used { fill: var(--hs-sun); }
  .b-exp { fill: var(--hs-grid); opacity: 0.7; }
  .b-lbl, .b-val { text-anchor: middle; font-size: 12px; fill: var(--secondary-text-color); }
  .b-val { fill: var(--primary-text-color); font-size: 11px; }
  .legend2 { display: flex; gap: 6px; align-items: center; font-size: 12px; color: var(--secondary-text-color); }
  .legend2 .dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; margin-left: 8px; }
  .legend2 .dot:first-child { margin-left: 0; }
  .legend2 .dot.used { background: var(--hs-sun); }
  .legend2 .dot.exp { background: var(--hs-grid); opacity: 0.7; }
  td.num { white-space: nowrap; text-align: right; }
  td.barcell { width: 40%; }
  .mini { height: 8px; border-radius: 4px; background: var(--divider-color); overflow: hidden; }
  .mini > div { height: 100%; background: var(--hs-sun); }
  .simrow { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; padding: 8px 0; border-top: 1px solid var(--divider-color); }
  .simrow .help { flex: 1; min-width: 240px; }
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
  .sankey .simtag { fill: var(--secondary-text-color); font-size: 9.5px; letter-spacing: 0.5px; }
  .sankey rect.sim { fill-opacity: 0.45; }
  .sankey .app { cursor: pointer; }
  .evbar { padding: 30px 0 0; }
  .evbar .track { position: relative; height: 12px; margin: 0 10px; border-radius: 6px; background: var(--divider-color); }
  .evbar .zone { position: absolute; top: 0; bottom: 0; }
  .evbar .zone.night { left: 0; background: var(--hs-grid); border-radius: 6px 0 0 6px; }
  .evbar .zone.sun { background: var(--hs-sun); }
  .evbar .zone.stop { border-radius: 0 6px 6px 0; }
  .evbar .car { position: absolute; top: -28px; transform: translateX(-50%); display: flex; align-items: center; gap: 3px;
    font-size: 12px; white-space: nowrap; pointer-events: none; }
  .evbar .car::after { content: ""; position: absolute; left: 50%; top: 22px; width: 2px; height: 18px; margin-left: -1px;
    background: var(--primary-text-color); border-radius: 1px; }
  .evbar .car svg { width: 18px; height: 18px; fill: var(--hs-on); }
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
  .evbar .tags { display: flex; flex-wrap: wrap; gap: 4px 16px; margin-top: 12px; }
  .evbar .tag { display: inline-flex; align-items: center; gap: 5px; font-size: 13px; color: var(--secondary-text-color); white-space: nowrap; }
  .evbar .tag b { color: var(--primary-text-color); font-weight: 600; }
  .evbar .knob-i { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
  .evbar .knob-i.min { background: var(--hs-grid); }
  .evbar .knob-i.max { background: var(--hs-sun); }
  .evbar .knob-i.sunny { border: 2px dashed var(--hs-grid); width: 9px; height: 9px; }
  .power { color: var(--secondary-text-color); font-size: 13px; display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; }
  .power .link { font-size: 13px; padding: 0; }
  .statusline { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .chip { border: 1px dashed var(--secondary-text-color); border-radius: 999px; padding: 4px 12px; font-size: 14px; }
  .chip.manual { border: 1px solid var(--hs-manual); color: var(--hs-manual); }
  .chip.night { display: inline-flex; align-items: center; gap: 6px; border-style: solid; border-color: var(--divider-color); color: var(--secondary-text-color); }
  .chip.night svg { width: 16px; height: 16px; fill: currentColor; }
  .chip.night.active { border-color: var(--hs-grid); color: var(--hs-grid); }
  .chip.paused { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--warning-color, #f0a020); color: var(--warning-color, #f0a020); }
  .chip.paused svg, .pause-btn svg { width: 16px; height: 16px; fill: currentColor; }
  .pause-btn { display: inline-flex; align-items: center; gap: 4px; color: var(--secondary-text-color); }
  .statusline .grow { flex: 1; }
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
  .sug { display: flex; gap: 12px; align-items: center; padding: 10px 0; border-top: 1px solid var(--divider-color); }
  .sug-i { width: 28px; height: 28px; fill: var(--hs-on); flex: none; }
  .sug-t { flex: 1; min-width: 0; }
  .sug-a { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; justify-content: flex-end; }
  .prio { min-width: 20px; height: 20px; border-radius: 50%; background: var(--divider-color); color: var(--primary-text-color);
    font-size: 12px; display: inline-flex; align-items: center; justify-content: center; align-self: center; }
  .move { display: inline-flex; flex-direction: column; align-self: center; margin-right: -2px; }
  .icon-btn { background: none; border: none; padding: 0; width: 22px; height: 16px; cursor: pointer; color: var(--secondary-text-color); }
  .icon-btn svg { width: 22px; height: 22px; fill: currentColor; margin-top: -3px; }
  .icon-btn:disabled { opacity: 0.25; cursor: default; }
  .order-help { margin: -6px 0 0; }
  .link { background: none; border: none; color: var(--primary-color); cursor: pointer; font-size: 14px; padding: 4px 6px; }
  .link.danger { color: var(--error-color, #db4437); }
  .form { display: flex; flex-direction: column; gap: 14px; max-width: 720px; }
  .form h3 { margin: 6px 0 0; }
  .form hr { border: none; border-top: 1px solid var(--divider-color); width: 100%; margin: 4px 0; }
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
