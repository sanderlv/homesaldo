# HomeSaldo

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Validate](https://github.com/sanderlv/homesaldo/actions/workflows/validate.yml/badge.svg)](https://github.com/sanderlv/homesaldo/actions/workflows/validate.yml)

**Net metering, settled at home.** *Salderen doen we voortaan zelf.*

HomeSaldo is a Home Assistant integration that directs your solar power. It decides which loads may run on your own sun, leaves the fast control loops to the devices themselves (your battery integration, your EV charger, your thermostat), and explains every decision in plain language.

![The HomeSaldo panel: dashboard, appliances, settings and logbook](images/preview.gif)

[Nederlands](#nederlands) below.

> **Status: early alpha.** Three appliance types (Switch, Climate and EV charger) and a sidebar panel with an animated live view. Everything starts in simulation, so nothing is switched until you say so. What changed per version is in the [changelog](CHANGELOG.md).

## Principles

1. **Director, not controller.** HomeSaldo only makes slow decisions: on, off, charge or not. It never drives battery power itself. If HomeSaldo or Home Assistant stops, the devices keep doing their own job.
2. **Self-consumption, not prices.** HomeSaldo aims to use as much of your own solar power as possible. Prices and dynamic tariffs are deliberately out of scope.
3. **Safe from the first install.** Every appliance starts in simulation. HomeSaldo decides and explains, but switches nothing until you turn simulation off.
4. **Every decision has a reason**, in one sentence, in English or Dutch.
5. **Manual always wins**, and goes back to automatic by itself.
6. **No YAML.** Set up with a wizard; appliances are added from the integration page.
7. **Extensible.** Each appliance type lives in its own file, so new types can be added without touching the core.

## Installation

### HACS

[![Open your Home Assistant instance and open HomeSaldo in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sanderlv&repository=homesaldo&category=integration)

1. Open HACS, search for **HomeSaldo** and download it.
2. Restart Home Assistant.
3. Go to **Settings > Devices & services > Add Integration > HomeSaldo** and choose your energy sources.
4. On the HomeSaldo integration page, use **Add appliance** for each load you want HomeSaldo to direct.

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

## Energy sources

| Setting | Meaning |
|---|---|
| Solar power sensors | One or more power sensors (W or kW). HomeSaldo adds them up. |
| Grid power sensor | Usually your P1 meter. |
| Import is positive | Turn off if your meter shows import as a negative number. |
| What the rules look at | *Solar power* when a home battery keeps the grid at zero; *Export to the grid* without a home battery. |
| Battery charge and power | Optional. Shown on the dashboard and used to calculate the house use. |

## Appliance types

### Switch (0.1)

A load that is switched on and off on solar power, such as a boiler on a smart plug.

*"Between 08:00 and 20:00 the boiler turns on when the panels deliver more than **1.5 kW**. When they deliver less than **0.8 kW** for **15 minutes**, it turns off again."*

Each switch appliance gets its own device with:

| Entity | What it does |
|---|---|
| Mode | Automatic, On or Off. Manual modes always act for real and revert at midnight (configurable). |
| Simulation | On: decide and explain, but do not switch. Off: switch for real. |
| On above, Off below, Off delay | The numbers in the rule above. |
| Status | On or off; in simulation, the state HomeSaldo pretends. |
| Reason | One sentence: what HomeSaldo does now and why. The last decisions are in its attributes. |

Every action, real or simulated, is also written to the logbook.

### Climate (0.2)

Air conditioners that cool (or heat) on solar power and then go back to how they were.

*"When the control signal is above **3.0 kW** and it is warmer than **20 °C** outside, the units cool at **21 °C**. When it stays below **1.5 kW** for **15 minutes**, they go back to how they were."*

Modes: Automatic, or Leave alone (HomeSaldo does not touch them; if it had them running, it puts them back first).

### EV charger (0.6)

Your charger already follows the sun by itself (for example the solar modes of a Peblar). HomeSaldo only chooses the charger's mode and whether it may charge, with one bar and three sliders:

- **Always, at night**: below this level the car charges at night from the grid or the battery.
- **Before a sunny day**: when the solar forecast says the coming day is sunny, this lower level is enough at night; the sun adds the rest.
- **On sun up to**: the charger follows the sun up to this level, then stops.

The level can be in % or in km (the range of your car). Modes: Automatic, Full (whatever it costs), Sun only, Don't charge and Leave alone. A manual mode goes back to Automatic when the car is unplugged.

### Measured power (0.5)

An inverter air conditioner is not a light bulb: it can use 0.3 kW for hours, 1.4 kW on a cold start and 3 kW when cooling hard. So instead of one fixed number, pick the power sensors of an appliance (for air conditioners: one per outdoor unit). HomeSaldo then

- uses the real power in the flow diagram and in the *Export to the grid* signal;
- learns from the recorder history what the appliance usually uses, its range, its start-up peak and how often it runs;
- learns what your house uses at night;
- suggests thresholds with one click (**Suggest thresholds**).

## Discover (0.7)

Not sure what to add? Press **Discover** in the Appliances tab. HomeSaldo looks for air conditioners, EV chargers with a solar mode and switches with a power meter, reads what they used in the last two weeks and suggests the biggest users first. Air conditioners on one outdoor unit are suggested as one appliance. **Add** opens a filled-in form; **Never suggest** hides a suggestion for good.

## The HomeSaldo panel

HomeSaldo adds its own page to the sidebar, with four tabs:

- **Dashboard**: a live view of where your power goes, as **Flows** (from sun, battery and grid via the house to every appliance, with the share of sun per appliance) or as **Circles**; moving dots show the direction; per appliance its state, the reason, a SIM label in simulation and buttons for the mode.
- **Appliances**: the rules as sentences with the numbers in them, which you can change in place; what each appliance uses; the simulation switch; add, change and remove appliances.
- **Settings**: the energy sources.
- **Logbook**: every action, real or simulated.

## Roadmap

- Notification: advice for the washing machine and dryer.
- Battery remainder: let what is left in the battery before sunrise go to selected loads.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Ideas that fall outside the principles above (for example price optimisation) may be declined.

## License

GPL-3.0. See [LICENSE](LICENSE).

---

## Nederlands

**Salderen doen we voortaan zelf.**

HomeSaldo is een integratie voor Home Assistant die je zonnestroom regisseert. Het beslist welke apparaten op je eigen zon mogen draaien, laat de snelle regelaars hun eigen werk doen (je batterij-integratie, je laadpaal, je thermostaat) en legt elke beslissing uit in gewone taal.

> **Status: vroege alfa.** Drie soorten verbruikers (Schakelaar, Klimaat en Laadpunt) en een eigen paneel in de zijbalk met een geanimeerd live-overzicht. Alles begint in simulatie, dus er schakelt niets tot jij dat wilt. Wat er per versie veranderde staat in de [changelog](CHANGELOG.md).

### Uitgangspunten

1. **Regisseur, geen regelaar.** HomeSaldo neemt alleen trage beslissingen: aan, uit, wel of niet laden. Het stuurt nooit zelf het vermogen van een batterij.
2. **Salderen, geen prijzen.** HomeSaldo stuurt op zoveel mogelijk eigen zonnestroom zelf gebruiken. Prijzen en dynamische tarieven vallen er bewust buiten.
3. **Veilig vanaf de installatie.** Elke verbruiker begint in simulatie.
4. **Bij elke beslissing een uitleg**, in één zin.
5. **Handmatig gaat altijd voor**, en springt vanzelf terug naar Automatisch.
6. **Geen YAML.** Instellen gaat met een wizard.
7. **Uitbreidbaar.** Elke soort verbruiker staat in een eigen bestand.

### Installeren

1. Open HACS, zoek **HomeSaldo** en download het.
2. Herstart Home Assistant.
3. Ga naar **Settings > Devices & services > Add Integration > HomeSaldo** en kies je energiebronnen.
4. Gebruik op de pagina van de integratie **Add appliance** voor elk apparaat dat HomeSaldo mag regisseren.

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

### Schakelaar (0.1)

*"Tussen 08:00 en 20:00 gaat de boiler aan als de zonnepanelen meer dan **1,5 kW** leveren. Leveren ze **15 minuten** lang minder dan **0,8 kW**, dan gaat hij weer uit."*

Per verbruiker krijg je een apparaat met Stand, Simulatie, Aan vanaf, Uit onder, Wachttijd uit, Status en Uitleg. Elke actie, echt of gesimuleerd, komt ook in het logboek.

### Klimaat (0.2)

*"Komt het stuursignaal boven **3,0 kW** en is het buiten warmer dan **20 °C**, dan koelen de units op **21 °C**. Ligt het **15 minuten** onder **1,5 kW**, dan gaan ze terug naar hoe ze stonden."*

### Laadpunt (0.6)

Je laadpaal volgt de zon al zelf (bijvoorbeeld de zonnestanden van een Peblar). HomeSaldo kiest alleen de stand van de laadpaal en of hij mag laden, met één balk en drie schuifjes: **Altijd, 's nachts** (daaronder laadt de auto 's nachts uit net of batterij), **Voor een zonnige dag** (een lager nachtniveau als de zonverwachting zegt dat de zon de rest doet) en **Op zon tot** (daar stopt hij). In % of in km. Standen: Automatisch, Vol (koste wat kost), Alleen zon, Niet laden en Met rust laten; een handmatige stand gaat terug naar Automatisch als de kabel eruit gaat.

### Gemeten vermogen (0.5)

Een inverter-airco is geen gloeilamp: uren 0,3 kW, 1,4 kW bij een koude start en 3 kW als hij hard koelt. Kies daarom per verbruiker de vermogenssensoren (bij airco's één per buitenunit). HomeSaldo rekent dan met het echte vermogen, leert uit de history wat het apparaat meestal gebruikt en wat je huis 's nachts gebruikt, en stelt met één klik drempels voor (**Stel drempels voor**).

### Ontdekken (0.7)

Geen idee wat je moet toevoegen? Druk bij Verbruikers op **Ontdekken**. HomeSaldo zoekt airco's, laadpalen met een zonnestand en schakelaars met een vermogensmeting, kijkt wat ze de afgelopen twee weken gebruikten en stelt de grootste verbruikers eerst voor. Airco's op één buitenunit worden één verbruiker. **Toevoegen** opent een ingevuld formulier; **Nooit voorstellen** verbergt een voorstel voorgoed.

### Het paneel

HomeSaldo heeft een eigen pagina in de zijbalk met Dashboard, Verbruikers, Instellingen en Logboek. Het dashboard toont live waar je stroom heen gaat, naar keuze als **Stromen** (van zon, batterij en net via het huis naar elke verbruiker, met per verbruiker het deel dat uit de zon komt) of als **Bolletjes**. Bij Verbruikers staan de spelregels als zinnen, met de getallen erin die je direct kunt aanpassen, en voeg je verbruikers toe, wijzig je ze of verwijder je ze. Bij Instellingen kies je de energiebronnen, ook een thuisbatterij.

### Licentie

GPL-3.0. Zie [LICENSE](LICENSE).
