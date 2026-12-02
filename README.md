# HomeSaldo

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Validate](https://github.com/sanderlv/homesaldo/actions/workflows/validate.yml/badge.svg)](https://github.com/sanderlv/homesaldo/actions/workflows/validate.yml)

**Net metering, settled at home.** *Salderen doen we voortaan zelf.*

HomeSaldo is a Home Assistant integration that directs your solar power. It decides which appliances may run on your own sun, leaves the fast control loops to the devices themselves (your battery integration, your EV charger, your thermostat), and explains every decision in plain language.

![The HomeSaldo panel](images/preview.gif)

[Nederlands](#nederlands) below.

> **Status: early alpha.** Four appliance types (Switch, Climate, EV charger and Notification) and a sidebar panel. Everything starts in simulation, so nothing is switched until you say so. What changed per version is in the [changelog](CHANGELOG.md).

## Principles

1. **Director, not controller.** HomeSaldo only makes slow decisions: on, off, charge or not. It never drives battery power itself. If HomeSaldo or Home Assistant stops, the devices keep doing their own job.
2. **Self-consumption, not prices.** HomeSaldo aims to use as much of your own solar power as possible. Prices and dynamic tariffs are deliberately out of scope.
3. **Safe from the first install.** Every appliance starts in simulation. HomeSaldo decides and explains, but switches nothing until you turn simulation off.
4. **Every decision has a reason**, in one sentence, in English or Dutch.
5. **Manual always wins**, and goes back to automatic by itself.
6. **No YAML.** Everything is set up in the HomeSaldo panel.
7. **Extensible.** Each appliance type has its own rules, so new types can be added without touching the rest.

## Installation

[![Open your Home Assistant instance and open HomeSaldo in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sanderlv&repository=homesaldo&category=integration)

1. Open HACS, search for **HomeSaldo** and download it.
2. Restart Home Assistant.
3. Go to **Settings > Devices & services > Add Integration > HomeSaldo** and choose your energy sources.
4. Open **HomeSaldo** in the sidebar and press **Discover**, or **Add appliance**.

<details>
<summary>Not found in HACS? Add it as a custom repository</summary>

1. In HACS, open the menu (⋮) and choose **Custom repositories**.
2. Add `https://github.com/sanderlv/homesaldo` with type **Integration**.
3. Search for **HomeSaldo**, download it and continue with step 2 above.

</details>

<details>
<summary>Manual installation</summary>

1. Download the source code of the [latest release](https://github.com/sanderlv/homesaldo/releases/latest).
2. Copy the folder `custom_components/homesaldo` to `/config/custom_components/homesaldo` in Home Assistant.
3. Restart Home Assistant and continue with step 3 above.

</details>

## Where does my sun go?

The dashboard shows live where your power comes from and where it goes: sun, battery and grid on the left, the house in the middle, every appliance on the right, with the share of sun per appliance. Prefer circles? One click switches to the round view; your browser remembers the choice.

![Flows](images/stills/flows.png)

Above the diagram you see today in kWh: generated, used yourself and exported.

## Appliance types

### Switch

Anything on a switch that may run when the sun shines, such as a kitchen boiler on a smart plug.

*"Between 08:00 and 20:00 the boiler turns on when the panels deliver more than **1.5 kW**. When they deliver less than **0.8 kW** for **15 minutes**, it turns off again."*

### Climate

Air conditioners or air-to-air heat pumps that cool (or heat) on solar power, optionally only above (or below) an outside temperature, and then go back to how they were. Modes: Automatic, or Leave alone.

![An appliance with its rule](images/stills/appliance.png)

### EV charger

Your charger already follows the sun by itself (for example the solar modes of a Peblar). HomeSaldo chooses the charger's mode and whether it may charge, with one bar and three sliders:

- **Always, at night**: below this level the car charges at night from the grid or the battery.
- **Before a sunny day**: when the solar forecast says the coming day is sunny, this lower level is enough at night; the sun adds the rest.
- **On sun up to**: the charger follows the sun up to this level, then stops.

The level can be in % or in km (the range of your car). Modes: Automatic, Full (whatever it costs), Sun only, Don't charge and Leave alone. A manual mode goes back to Automatic when the car is unplugged.

![EV charger](images/stills/ev-charger.png)

### Notification

For appliances you start yourself, such as a washing machine or dryer. HomeSaldo never switches them; it tells you when.

- **Every morning**: the solar window of the day, from the forecast and the sun (*"Dryer: today there is probably enough sun between 11:15 and 15:45"*).
- **Live**: *"Dryer: now is a good moment"*, once a day, when the sun has been strong enough for a while, and not when it already ran.

You choose the phones (notify services), and optionally a sensor that tells when it runs.

Every appliance gets its own device with Mode, Simulation, the numbers of its rule, Status and Reason. Every action, real or simulated, is also written to the logbook.

## Smart features

- **Order.** Who gets the sun first? Put your appliances in order with the arrows; the sun goes from top to bottom, and an appliance only sees what the ones above it leave. The reason says so: *"(Tesla first: 4.6 kW)"*.
- **Battery first.** Appliances only start once the home battery is full enough, for example 80%.
- **Measured power.** Pick the power sensors of an appliance (for air conditioners: one per outdoor unit). HomeSaldo learns from the recorder what it usually uses, its range, its start-up peak and how often it runs, and **Suggest thresholds** fills in the numbers for you.
- **Night remainder.** Before sunrise, what is left in the home battery may run appliances that allow it, but only above the level to keep and only when the forecast says the sun fills the battery again today.
- **Discover.** HomeSaldo looks for air conditioners, EV chargers with a solar mode and switches with a power meter, and suggests the biggest users first. Air conditioners on one outdoor unit become one appliance; washing machines and dryers are suggested as notifications, so they never lose power halfway.
- **Overview.** Today and the last 7 days: generated, used yourself, exported, per appliance how much came from your own sun, and a **simulation report**: *"Live, HomeSaldo would have used 5.8 kWh more of your own sun"*, with a button to switch an appliance to live.
- **Pause.** One switch makes HomeSaldo step back. It can also pause by itself while a helper is on, such as your holiday mode.

![Discover](images/stills/discover.png)

![Overview](images/stills/overview.png)

## Energy sources

| Setting | Meaning |
|---|---|
| Solar power sensors | One or more power sensors (W or kW). HomeSaldo adds them up. |
| Grid power sensor | Usually your P1 meter. |
| Import is positive | Turn off if your meter shows import as a negative number. |
| What the rules look at | *Solar power* when a home battery keeps the grid at zero; *Export to the grid* without a home battery. |
| Battery charge and power | Optional. For the dashboard, the house use, Battery first and the night remainder. |
| Battery first | Optional. Appliances start from this battery charge. |
| Pause while this is on | Optional, for example your holiday mode. |
| Night remainder | Optional. Battery to keep, minutes before sunrise, and the forecast it needs. |

## Help and bugs

Questions: the [topic on the Home Assistant forum](https://community.home-assistant.io/). Bugs and ideas: [GitHub issues](https://github.com/sanderlv/homesaldo/issues). Please attach the diagnostics: **Settings > Devices & services > HomeSaldo > ⋮ > Download diagnostics**.

## Roadmap

- Solar buffer: on very sunny days, air conditioners heat or cool one degree extra and then go back.
- A small card for your own dashboards.
- More appliance types, based on what testers have at home.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Ideas that fall outside the principles above (for example price optimisation) may be declined.

## License

GPL-3.0. See [LICENSE](LICENSE).

---

## Nederlands

**Salderen doen we voortaan zelf.**

HomeSaldo is een integratie voor Home Assistant die je zonnestroom regisseert. Het beslist welke apparaten op je eigen zon mogen draaien, laat de snelle regelaars hun eigen werk doen (je batterij-integratie, je laadpaal, je thermostaat) en legt elke beslissing uit in gewone taal.

> **Status: vroege alfa.** Vier soorten verbruikers (Schakelaar, Klimaat, Laadpunt en Melding) en een eigen paneel in de zijbalk. Alles begint in simulatie, dus er schakelt niets tot jij dat wilt. Wat er per versie veranderde staat in de [changelog](CHANGELOG.md).

### Uitgangspunten

1. **Regisseur, geen regelaar.** HomeSaldo neemt alleen trage beslissingen: aan, uit, wel of niet laden. Het stuurt nooit zelf het vermogen van een batterij.
2. **Salderen, geen prijzen.** HomeSaldo stuurt op zoveel mogelijk eigen zonnestroom zelf gebruiken. Prijzen en dynamische tarieven vallen er bewust buiten.
3. **Veilig vanaf de installatie.** Elke verbruiker begint in simulatie.
4. **Bij elke beslissing een uitleg**, in één zin.
5. **Handmatig gaat altijd voor**, en springt vanzelf terug naar Automatisch.
6. **Geen YAML.** Alles stel je in via het HomeSaldo-paneel.
7. **Uitbreidbaar.** Elke soort verbruiker heeft eigen spelregels.

### Installeren

1. Open HACS, zoek **HomeSaldo** en download het.
2. Herstart Home Assistant.
3. Ga naar **Settings > Devices & services > Add Integration > HomeSaldo** en kies je energiebronnen.
4. Open **HomeSaldo** in de zijbalk en druk op **Ontdekken**, of op **Verbruiker toevoegen**.

<details>
<summary>Niet gevonden in HACS? Voeg hem toe als custom repository</summary>

1. Open in HACS het menu (⋮) en kies **Custom repositories**.
2. Voeg `https://github.com/sanderlv/homesaldo` toe met type **Integration**.
3. Zoek **HomeSaldo**, download het en ga verder bij stap 2 hierboven.

</details>

<details>
<summary>Handmatig installeren</summary>

1. Download de broncode van de [laatste release](https://github.com/sanderlv/homesaldo/releases/latest).
2. Kopieer de map `custom_components/homesaldo` naar `/config/custom_components/homesaldo` in Home Assistant.
3. Herstart Home Assistant en ga verder bij stap 3 hierboven.

</details>

### Waar gaat mijn zon heen?

Het dashboard toont live waar je stroom vandaan komt en waar hij heen gaat, als **Stromen** (van zon, batterij en net via het huis naar elke verbruiker, met per verbruiker het deel dat uit de zon komt) of als **Bolletjes**. Erboven staat vandaag in kWh: opgewekt, zelf gebruikt en teruggeleverd.

### Soorten verbruikers

- **Schakelaar**: alles op een schakelaar dat op zon mag draaien, zoals een keukenboiler op een slimme stekker.
- **Klimaat**: airco's die op zon koelen of verwarmen en daarna teruggaan naar hoe ze stonden.
- **Laadpunt**: één balk met drie schuifjes. **Altijd, 's nachts** (daaronder laadt de auto 's nachts uit net of batterij), **Voor een zonnige dag** (een lager nachtniveau als de zon de rest doet) en **Op zon tot** (daar stopt hij). In % of in km. Standen: Automatisch, Vol (koste wat kost), Alleen zon, Niet laden en Met rust laten.
- **Melding**: voor apparaten die je zelf start, zoals wasmachine en droger. 's Ochtends het zonvenster van de dag, en live *"nu is een goed moment"*, één keer per dag.

### Slimme functies

- **Volgorde**: wie krijgt de zon als eerste? Zet je verbruikers op volgorde met de pijltjes; de zon gaat van boven naar beneden.
- **Batterij eerst**: verbruikers starten pas als de thuisbatterij vol genoeg is.
- **Gemeten vermogen**: HomeSaldo leert uit de history wat een apparaat echt gebruikt, en **Stel drempels voor** vult de getallen in.
- **Nachtrest**: voor zonsopkomst mag wat er nog in de thuisbatterij zit verbruikers laten draaien, als de zon de batterij die dag weer vult.
- **Ontdekken**: HomeSaldo zoekt airco's, laadpalen en schakelaars met een vermogensmeting en stelt de grootste verbruikers eerst voor. Wasmachines en drogers worden een melding, zodat ze nooit halverwege zonder stroom komen.
- **Overzicht**: vandaag en de afgelopen 7 dagen, per verbruiker het deel eigen zon, en een **simulatierapport**: *"live had HomeSaldo 5,8 kWh meer eigen zon gebruikt"*, met een knop om live te gaan.
- **Pauze**: één schakelaar en HomeSaldo doet een stap terug, ook vanzelf zolang bijvoorbeeld je vakantiestand aan staat.

### Hulp en bugs

Vragen: het topic op het Home Assistant-forum. Bugs en ideeën: [GitHub issues](https://github.com/sanderlv/homesaldo/issues). Voeg graag de diagnostics toe: **Settings > Devices & services > HomeSaldo > ⋮ > Download diagnostics**.

### Licentie

GPL-3.0. Zie [LICENSE](LICENSE).
