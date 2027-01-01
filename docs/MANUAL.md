# HomeSaldo manual

[Back to the start page](../README.md) · [Nederlands](HANDLEIDING.md)

## What HomeSaldo does, and what it leaves alone

HomeSaldo is a **director, not a controller**. It really acts: it turns appliances on and off, changes a mode or a setpoint and sends notifications. But it only makes the slow decisions, a few times an hour at most. The fast control loops stay with the devices that are built for them.

| HomeSaldo decides | The device keeps doing |
|---|---|
| Boiler on or off | The thermostat of the boiler stops it when the water is hot |
| Air conditioners cool (or heat), at which setpoint, and back to how they were | The unit sets its own compressor power |
| The heat pump's thermostat a little higher (or lower), and back | The heat pump decides how hard it runs |
| The charger's mode (solar or full) and whether it may charge at all | The charger follows the sun second by second in its solar mode |
| Which appliances may use the battery before sunrise | Your battery integration (for example zero export) delivers that power by itself |
| When to send *"Dryer: now is a good moment"* | You start the dryer |

HomeSaldo never sets battery power or charge current. If HomeSaldo or Home Assistant stops, every device just keeps doing its own job, as it did before you installed HomeSaldo.

## Principles

1. **Director, not controller.** Slow decisions by HomeSaldo, fast control by the devices themselves (see above).
2. **Self-consumption first.** As much of your own solar power as possible. A price is optional and only an extra: an indication of what it saved, and cheap power that may count as sun. HomeSaldo never plans ahead on prices.
3. **Safe from the first install.** Every appliance starts in simulation: HomeSaldo decides and explains, but switches nothing until you turn simulation off.
4. **Every decision has a reason**, in one sentence, in English or Dutch.
5. **Manual always wins**, and goes back to automatic by itself.
6. **No YAML.** Everything is set up in the HomeSaldo panel.
7. **It tells you what is missing.** Points of attention warn when something is wrong, such as a meter that seems stuck or gives no value, and tips show what would make HomeSaldo work better, with a button that fixes it. So it never decides on old numbers without you knowing.

## Installation

1. Go to **Settings > Marketplace**, search for **HomeSaldo** and install it.
2. Restart Home Assistant.
3. Go to **Settings > Devices & services > Add Integration > HomeSaldo** and choose your energy sources.
4. Open **HomeSaldo** in the sidebar.

Home Assistant older than 2026.11 has HACS instead of the Marketplace: search for **HomeSaldo** there.

<details>
<summary>Manual installation</summary>

1. Download the source code of the [latest release](https://github.com/sanderlv/homesaldo/releases/latest).
2. Copy the folder `custom_components/homesaldo` to `/config/custom_components/homesaldo` in Home Assistant.
3. Restart Home Assistant and continue with step 3 above.

</details>

<details>
<summary>Test new versions early (beta)</summary>

A new version first comes out as a beta, for example `0.34.0b1`. Only those who want to test get it. Everyone else gets an update only when the tested version comes out, for example `0.34.0`. To test:

1. Go to **Settings > Devices & services > Entities**, open **Filters**, expand **Status** and tick **Disabled**: the switch starts disabled.
2. Search for **HomeSaldo**: you see **Pre-release** and **Update**, from the Marketplace (HACS before 2026.11).
3. Open **Pre-release**, then its gear, and turn on **Enabled**.
4. Turn the **Pre-release** switch on, install the beta with **Update**, and restart Home Assistant.

Turn the switch off again to get only tested versions.

</details>

## Getting started

A new installation opens with a short **Getting started** card on the dashboard: three steps with a checkmark each (energy sources, appliances, go live), and a button for the next one. It goes away once all three are done, or when you hide it.

![Getting started](../images/stills/welcome.png)

1. **Discover.** On the Appliances tab, press **Discover**. HomeSaldo looks through your devices and suggests the biggest users first. Add the ones you want, or press **Add appliance**.
2. **Put them in order.** What gets the sun first? Drag the handles (≡) on the Appliances tab.
3. **Watch the simulation.** For a few sunny days HomeSaldo decides and explains, without switching. The dashboard shows what it would do; the appliance window counts the days and decisions and how much more solar power it would have used. Give its decisions a 👍 or 👎 in the logbook. When it does well, **Ready to go live** shows there and on **Now & next**.
4. **Follow the points of attention.** Missing a power sensor, a forecast or a phone for notifications? A sensor or switch that no longer exists? The dashboard says so, with a button that fills it in. Give a sensor or switch a new entity id and HomeSaldo follows it by itself.
5. **Go live**, one appliance at a time.

## The panel

### Dashboard

One sentence at the top says what happens now, for example *The sun gives 2.4 kW now. On now: Kitchen boiler. Next: Air conditioners, from 3.0 kW, around 14:15.* Next to it: **All good**, or how many points there are to look at, and how many appliances are in simulation. Points of attention are only there when something is wrong. Tips, such as an appliance that could be measured, stand at the bottom and do not count. Below that:

- **Home balance today**: one picture of what the house used today and where it came from, as a ring or a bar (pick with the icons next to the title; Home Assistant remembers it per user). Next to it each part with its icon, number and word, and one line with where the solar power went and how much of it you used yourself. The green box says how much solar power went into your appliances today. Net metering used to do the balancing on your bill; HomeSaldo does it at home.
- **System status**: the switches for HomeSaldo and Holiday, the home battery, room for the sun and the power price.
- **Where your power goes now**: sun, battery and grid on the left, the house in the middle, every appliance on the right. Prefer circles? One click switches to the round view.

Every number shows once. The colours are those of Home Assistant's energy dashboard, one meaning each: orange the sun, blue power from the grid, purple power back to the grid, pink the battery charging, teal the battery delivering (a theme that changes them there changes them here too).

The tiles stay calm: the state, a short reason and one button with the mode, which opens a short list of the other modes. A manual mode asks for how long: 1 hour, 3 hours, or until midnight (for a car: until unplugged). The tile then says so, for example *On · until 14:30*, and afterwards it goes back to Automatic by itself. An appliance in simulation carries a *Simulation* label, and in simulation nothing is switched, not even by a manual mode: the tile shows large what the appliance really does, and under it what HomeSaldo would do when that differs (*On*, with *With HomeSaldo live it would be off now*). Click a tile to open that appliance in a window. It always has the same five boxes, in the same order:

- **Now**: what it does and why, when it probably goes on or how long it probably stays on (*Will probably turn on around 11:15, until about 15:30*, from the forecast), and its rules as a checklist with the values of now: ✓ *Between 10:00 and 16:00 (now 13:40)*, ✗ *More than 2.0 kW of sun (now 1.2 kW)*. So you see at once what it waits for. Green when it runs, amber when its switch cannot be reached.
- **Control**: the modes, and simulation with how it is going: *Day 3 of the simulation: 14 decisions; in the last 3 days live it would have used 5.8 kWh more sun.* It counts the days of the simulation (at most the last 7), so on day 1 it is the same today as the dashboard. In the logbook you give each simulated decision a 👍 or 👎 (would you have wanted this?). As long as there is a 👎, HomeSaldo does not advise going live.
- **Rules**: its numbers in a few short lines. While you type a new number you see what it would mean today: *With these numbers today: about 6 h (10:15–16:15); now 4 h.*
- **Usage**, with where it comes from: *Usage (Heat pump power, last 14 days)*, or *Usage (estimated with the fixed power of 0.4 kW)* when it is not measured.
- **Linked**: what each entity does for HomeSaldo: **Controls** (*Living room*), **Measures the power** (*Heat pump power*), **Reads** (an outside sensor, the car's range, a ready sensor).

**Change** opens the rest of the settings. Click its state, a sensor value or an entity name to get the normal Home Assistant dialog of that entity.

The panel follows your Home Assistant theme, light or dark.

![Home balance today and system status](../images/stills/status.png)

![Flows](../images/stills/flows.png)

### Appliances

**What has enough sun now?**, on one kW scale. The sun at the top, then each appliance in its order: from the top down, each one gets the sun that is left. Solid: it runs. Light: the sun there is for it. Striped: what it is short to start. Everything that fits runs at the same time: the order only counts when the sun is short. The number an appliance starts at already leaves room for the rest of your house. The last two rows are the rest of the house, and what is left over for the battery or the grid. Tap a row to open the appliance.

![What has enough sun now?](../images/stills/sun-chart.png)

**What gets the sun first?**: the home battery when it charges first, then your appliances in their order. Each appliance has one line with its main numbers, for example *on from 1.5 kW · 08:00–20:00*. Drag the handle (≡) to change the order (or use the arrow keys), and the eye shows or hides an appliance on the dashboard. The reason says how much sun is left for it, and in its window also what goes first: *"1.1 kW of sun left; a notification from 2.8 kW. (Electric car, Kitchen boiler first: 6.8 kW)"*.

Tap an appliance and its window opens, the same as from the dashboard: its rule as a few short lines with the numbers in them (**When**, **On**, **Off**; for a car the level in the morning on a sunny, normal or grey day, and how far it charges on the sun), the measured power, simulation and the mode, and at the bottom **Remove** and **Change**. **Change** opens the settings: what everyone needs at the top, the rest (delays, Room for the sun, phones) under **Advanced**.

![What gets the sun first?](../images/stills/order.png)

![An appliance with its rule](../images/stills/appliance.png)

### Now & next

Today on one line, or tomorrow with the **Today / Tomorrow** switch: the sun that came (orange area), the forecast (dashed line), the rest of the house (grey line: what the house uses without the appliances below, so a charging car does not hide the sun) and, where the sun is above it, the solar surplus (darker orange); then room for the sun (a grey block), the home battery (pink when it charged), and per appliance when it may run, when it will probably run and when it really ran (or would have, in simulation). Under the timeline a small table says per appliance when it probably gets sun; the longer story of the home battery (how much sun is left over for it) sits behind its **ⓘ**. Point at the timeline (or touch it) for that moment: the time and every value with the same colour as in the legend, and each appliance that was on with what it used. Click a row to open that appliance. Below that the appliances in simulation, each with a button to go live, and per appliance what it used today, split into sun, battery and grid, in the colours of the home balance. This is about HomeSaldo's decisions; for kWh history, the Home Assistant energy dashboard does that job already.

![Now & next](../images/stills/now-next.png)

### Settings

Energy sources, home battery, room for the sun (with what it will do tonight, in numbers), the power price (optional), the phones for notifications, holiday, language, and backup. Within a card, settings that belong together sit in a small box with its own heading, such as **Measuring** and **Steering on**, or **Buying**, **Selling back** and **Cheap power**. Sensors and switches show by their name, with their value; pick them with Home Assistant's own search by name, area or device. The explanation of each card sits behind its **ⓘ**. On a phone the cards fold open and shut. Someone who is not an administrator sees the settings too, but cannot change them, and cannot change the order of the appliances.

![Settings](../images/stills/settings.png)

### Logbook

Every action, real or simulated, with its reason, per day; it is kept through a restart or update. The chips at the top show one appliance at a time. A simulated decision has a 👍 and a 👎: would you have wanted this? Your thumbs count in the simulation of that appliance. The same lines also go to the Home Assistant logbook.

![Logbook](../images/stills/logbook.png)

## Appliance types

### Switch

Anything on a switch that may run when the sun shines, such as a kitchen boiler on a smart plug.

*"Between 08:00 and 20:00 the boiler turns on when the panels deliver more than **1.5 kW**. When they deliver less than **0.8 kW** for **15 minutes**, it turns off again."*

HomeSaldo only switches off what it switched on itself. Did you, a schedule or another automation turn it on, then it stays on until it is off again; the reason says so. One exception: a switch that is on already when you go from simulation to live is taken over from that moment, so it does not stay on for ever.

### Air conditioner

Air conditioners or air-to-air heat pumps that cool (or heat) on solar power, and then go back to how they were. They only start when the room is warm (or cold) enough, as the unit measures it itself, so no extra sensor is needed; with an outside sensor, also only on a warm (or cold) day. Once on, the unit's own thermostat keeps the room at the target. Air conditioners on one outdoor unit are one appliance (the warmest room counts when cooling, the coldest when heating). Modes: Automatic, or Leave alone. A new one starts at: cooling when the room is above 24 °C, to 23 °C; heating when the room is below 19 °C, to 20 °C. Change the numbers in its lines.

**Automatic (heats and cools).** Set *What they do on solar power* to Automatic and you never have to change over: on the sun a room below 19 °C is heated to 20 °C, a room above 24 °C is cooled to 23 °C, and in between nothing happens. It goes by the room temperature of the units, so no outside sensor is used.

**Solar buffer.** With a lot of sun left over, the units go one or two degrees further (cooler in summer, warmer in winter), and back when the sun drops. The house itself stores the sun.

### Heat pump

The thermostat of a heat pump that heats (or cools) anyway. With enough sun it goes a little further, usually 0.5 to 1.5 °C (up to 5 °C is possible), and back when the sun drops: the house stores the sun as warmth. HomeSaldo never changes the mode of the thermostat.

- **Hybrid safe**: with the power sensor of the heat pump, HomeSaldo only raises the thermostat while the heat pump itself runs, so a hybrid does not start its boiler for it.
- **You win**: if someone (or the thermostat's own schedule) changes the setpoint meanwhile, HomeSaldo leaves that thermostat alone for the rest of the day.
- **Restart safe**: a thermostat that HomeSaldo raised is put back after a restart.

### EV charger

Your charger already follows the sun by itself (for example the solar modes of a Peblar). HomeSaldo chooses the charger's mode and whether it may charge. Its lines say what the car has in the morning, with one bar and four sliders that move the same numbers:

- **Sunny day**: when the solar forecast says the coming day is sunny (and strong enough for the car to charge on), this lower level is enough at night; the sun adds the rest.
- **Normal day**: below this level the car charges at night from the grid or the battery.
- **Day without sun**: when the coming day probably has no green hour, the car charges up to this higher level at night. At the same level as **Normal day** it does nothing.
- **Never below a level.** By default the car only charges from the grid at night. Choose **Charging from the grid: The whole day** in its settings and it does so at any time it drops below the level.
- **The coming day as a picture.** The car's window shows tomorrow (before noon: today) hour by hour: the sun from the forecast, stacked as what the rest of the house uses (learned at night, without HomeSaldo's own measured appliances such as the car or a heat pump), what the home battery takes first (when it charges first, up to its level), and what is left. An hour is **green** when what is left covers the least the car charges with; a tag shows which day it is, and a line under it what that means for the night. The least it charges with is learned from its power, or set it with the slider **Charges on sun from** in the same window (presets 1.4 kW for one phase, 4.2 kW for three); the picture follows while you slide. The dots on the bar carry their names, and the blue part of the bar runs to the level of the coming day.
- **Charge up to**: by day the charger follows the sun up to this level, then stops. Slide it to the end for **full**: HomeSaldo then never stops the charger itself, and the car stops at its own charge limit.

The level can be in % or in km (the range of your car). When the car is asleep and its level is unknown, HomeSaldo uses the last known level and says how old it is. Modes: Automatic, Full (whatever it costs), Sun only, Don't charge and Leave alone. A manual mode goes back to Automatic when the car is unplugged. When a car is plugged in again, HomeSaldo checks that the charger still stands in the mode it chose; choose another mode on the charger yourself while the car charges, and that stays until HomeSaldo has something new to decide.

![EV charger](../images/stills/ev-charger.png)

### Notification

For appliances you start yourself, such as a washing machine or dryer. HomeSaldo never switches them; it tells you when.

- **Every morning**: the best time of the day, and why: *"Forecast today 31 kWh. Dryer needs about 2.1 kW, the rest of your house 0.3 kW: the sun probably covers that between 11:15 and 15:45."* Several appliances with advice at the same time share one message: *"Good moments today, on the sun: Washer 11:15–15:45 · Dryer 12:00–15:00."*
- **Live**: *"Dryer: now is a good moment"*, once a day, when the sun has been strong enough for a while, and not when it already ran.

The phones are set once under **Settings > Notifications**; an appliance can choose its own instead. **Send test notification** (in Settings and in the appliance's window) checks that they arrive.

### Remote start

A washer, dryer or dishwasher that can be started from Home Assistant (for example Bosch or Siemens with Home Connect): fill in its **Start button** and HomeSaldo starts it itself on the sun, instead of sending a message. It shows as *Remote start*.

- **Ready to start** (optional): an on/off sensor that is on while it may be started, such as *Remote Start allowed*. You load the machine and press Remote Start on it; HomeSaldo waits until the sun has enough to spare for a while, then presses start once and sends a message. Without such a sensor it presses at most once a day by itself (**Start now** always works), and the appliance itself refuses when it was not made ready.
- **Start at the latest at** (optional): within the window, at this time it starts anyway, also without sun. After the window it waits for the next day; it never starts in the evening by itself.
- **Not made ready?** Then it works as a notification appliance: the morning advice, and once a day *"Washer: now is a good moment. Start it yourself, or make it ready with Remote Start and HomeSaldo starts it."* A start button in that message cannot work: without Remote Start the machine refuses every start from afar.
- **Starting it yourself always works**: on the machine, or with the mode **Start now** (once, then automatic again). HomeSaldo never stops a program. **Off** means no start and no messages.
- The running sensor may be a program state (*run*, *pause*, *finished*, also as *BSH.Common.EnumType.OperationState.Run*): while it runs or waits for a delayed start, HomeSaldo leaves it alone.
- **Discover** suggests it when a device has a *remote start* sensor and a start button.

## Smart features

- **Battery first.** Appliances wait until the home battery is full enough, for example 80%. With **Do not wait when today's sun will fill it anyway** (on by default; it needs the battery's capacity), an appliance may still go first when the sun that is left today also fills the battery: HomeSaldo compares what the battery needs with the sun left above the house until sunset, counted at a safety margin, and checks again all day. On grey days the battery simply goes first, so it never needs switching per season. When the battery already charges as fast as it can and sun goes to the grid, an appliance that fits in that may start anyway. The **most it charges with** (set it under **Advanced**, or HomeSaldo learns it from the battery's power sensor) also counts in every plan: in the car's picture, on Now & next and in the morning advice, the battery takes its share first, but never more per hour than it can.
- **You win.** When someone switches off an appliance HomeSaldo switched on, or turns off or changes an air conditioner or thermostat HomeSaldo had going, that wins: HomeSaldo puts nothing back and leaves it alone until midnight. Of several air conditioners in one appliance that holds for the one you changed; the others go on, and off with the sun. Tap **Automatic** to hand it back sooner. Something you switched on yourself stays on; HomeSaldo only switches off what it switched on itself.
- **Nothing stays on by accident.** HomeSaldo checks that a device did what it asked. No response: it says so and tries again. A plug that comes back off after a power cut is not someone who switched it off, so it simply goes on again with the sun. No value from the solar or grid sensor: nothing new goes on, and what HomeSaldo has on goes off after 15 minutes (or its own off delay, when that is longer), so it does not run on the grid unseen. An inverter that switches itself off at night just means no sun.
- **Measured power.** Pick the power sensors of an appliance (for air conditioners: one per outdoor unit). HomeSaldo learns from the recorder what it usually uses, its range, its start-up peak and how often it runs, and **Suggest numbers from its measurements** fills them in. No power sensor? HomeSaldo uses a fixed power you enter, and points you to a power sensor on the same device if there is one.
- **Room for the sun.** Your home battery keeps the grid at zero by itself, so whatever runs in the house at night comes from the battery anyway. HomeSaldo only decides *which extra appliances* may run in the last hours before sunrise: only above the charge you set (30% by default), and only when the forecast says the sun fills the battery again that day. That charge is where HomeSaldo stops switching on, not where the battery stops: below it the battery keeps delivering to the house, down to its own minimum. Settings shows tonight's plan in numbers.
- **Solar forecast.** Taken from the forecast in your Home Assistant energy dashboard (hour by hour), or estimated from a day total such as Forecast.Solar.
- **Discover.** Air conditioners, EV chargers with a solar mode and switches with a power meter, biggest users first. Washing machines and dryers become notifications, so they never lose power halfway. Pumps, fridges, servers, network gear and thermostats without a real cooling mode are left out. Say **Never** to a suggestion and it stays away.
- **On/Off.** One switch. Off: HomeSaldo first puts back what it switched on itself (what you set by hand stays), and then touches nothing at all. The same happens to an appliance that you put back in simulation, remove, or give another device.
- **Holiday.** On holiday HomeSaldo puts back what it switched on itself and leaves your appliances alone, except the ones you tick on the Holiday card. An air conditioner that keeps going only cools on the sun, to 27 °C unless you change it (one that heats keeps its own temperature), so the empty house does not get too warm. With Automatic it heats below 16 °C and cools above 27 °C on holiday. The holiday starts with HomeSaldo's own Holiday switch, or with your own holiday mode.

![Discover](../images/stills/discover.png)

## Backup and sharing

**Settings > Backup > Export configuration** downloads one readable JSON file with your energy sources and every appliance with its numbers, in priority order. **Import configuration** adds the appliances from such a file, or replaces everything. Imported appliances always start in simulation.

This makes it easy to keep a backup, move to another Home Assistant, or get help: share your file in the forum topic, or give it to an AI assistant and ask it to adjust the numbers. The file looks like this:

```json
{
  "format": "homesaldo-config",
  "version": 1,
  "sources": { "solar_sensors": ["sensor.inverter_power"], "grid_sensor": "sensor.p1_meter_power" },
  "appliances": [
    { "title": "Kitchen boiler", "type": "switch_load",
      "settings": { "target_entity": "switch.boiler_plug", "window_start": "08:00:00", "window_end": "20:00:00" },
      "rules": { "on_above": 1.5, "off_below": 0.8, "off_delay": 15 } }
  ]
}
```

## Energy sources

| Setting | Meaning |
|---|---|
| Solar power sensors | One or more power sensors (W or kW). HomeSaldo adds them up. |
| Grid power sensor | Usually your P1 meter. |
| Plus when you take power from the grid | Turn off if your meter shows taking power as a negative number. |
| HomeSaldo looks at | *The sun* when a home battery keeps the grid at zero; *What goes to the grid* without a home battery. |
| Battery charge and power | Optional. For the dashboard, Battery first and Room for the sun. |
| Appliances wait until the battery is at | Optional (%). Battery first: 0 = no waiting. |
| Do not wait when today's sun will fill it anyway | On by default. Needs the battery's capacity (kWh); how much of the forecast to count on is 70% by default. |
| Most the battery charges with | Optional (kW). Empty: learned from the battery's power sensor. |
| Room for the sun | Optional. The battery charge where HomeSaldo stops, minutes before sunrise, and the forecast it needs. |
| Phones for notifications | The notify services of your phones, used by every notification appliance unless it has its own. |
| On holiday when this is on | Optional, for example your own holiday mode. |
| Language | Follow Home Assistant, English or Dutch. On Follow Home Assistant everyone sees the panel and the reasons in their own Home Assistant language; the logbook and phone messages use the language of Home Assistant. |

## Power price (optional)

Under **Settings > Power price** you can give HomeSaldo a price: a sensor of your dynamic tariff (Nord Pool, ENTSO-E, Tibber, Frank and so on, in per kWh, per MWh or cents) or a fixed price, and what exporting pays (may be negative). Two things come with it:

- **What it saved, as an indication.** The solar power that went into your appliances, times the price of buying minus what exporting pays, at the price of that moment. It shows on the dashboard (*≈ € 0.62 saved*) and as the sensor *Saved today*. Appliances in simulation count apart, as what they would have saved.
- **Cheap power counts as sun.** Below a limit you choose (for example € 0.00, for negative prices) appliances on Automatic go on within their allowed times, also when the battery would go first, and the car charges at full power up to its solar limit. Their reason says so: *Power costs € -0.02 per kWh now, below € 0.00: that counts as sun, so on.*

HomeSaldo does not plan ahead on prices.

## Entities

HomeSaldo makes one device for itself and one per appliance. You do not need them for the panel; they are there for your own dashboards and automations.

| Device | Entities |
|---|---|
| HomeSaldo | Solar power, grid power and house power (kW); solar used, exported and simulation extra today (kWh); self-consumption today (%); the switches **On/Off** and **Holiday**; *Control signal* (diagnostic: what HomeSaldo looks at) |
| Each appliance | **Status** and **Reason** (diagnostic); **Mode** (Automatic, On, Off, Leave alone and so on); **Simulation** and the numbers of its rules (configuration) |

HomeSaldo has no actions of its own: everything goes through these entities and the panel.

## How it keeps up to date

- **Every 30 seconds** HomeSaldo reads its sensors and decides. It switches at most a few times an hour, because every rule has a delay. Entities update the moment a decision changes; nothing polls your devices.
- **At night (03:17)** it learns from the recorder what each appliance uses and what the house uses without them. The first time a few minutes after installing.
- **The solar forecast** comes from your energy dashboard and is read again on a new day.
- **After a restart** it waits two minutes before switching, so other integrations can load first. When one of several solar sensors drops out for a moment, HomeSaldo holds its decisions for up to 10 minutes; after that the others count.

## Examples

- **Boiler on a smart plug** (Switch): on above 1.5 kW of sun between 08:00 and 20:00, off below 0.8 kW for 15 minutes. With **Battery first**, only once the battery has 80%.
- **Three air conditioners on one outdoor unit** (Air conditioner): cool on the sun when the warmest room is above 24 °C, to 23 °C, and a degree further with a lot of sun left.
- **Car at a Peblar** (EV charger): the charger's solar mode by day; at night only up to 40% on a normal day, 60% before a day without sun, 30% before a sunny one.
- **Washer and dryer** (Notification or Remote start): a message in the morning with the best time, or a start on the sun when it is made ready with Remote Start.

## Supported devices

HomeSaldo works with what Home Assistant already knows; it talks to no device or cloud itself.

| Needed | Works with |
|---|---|
| Solar power | Any power sensor in W or kW (inverter, P1 meter, Enphase, Growatt, SolarEdge and so on), several added up |
| Grid power | Any power sensor, usually the P1 meter; import positive or negative |
| Switch | Any `switch`, `light` or `input_boolean` |
| Air conditioner | `climate` entities with a cool or heat mode (MHI, Daikin, Midea, a Generic thermostat and so on), optionally with a power sensor per outdoor unit |
| Heat pump | A `climate` thermostat with a target temperature |
| EV charger | A charger with a solar mode as a `select` (for example Peblar, or evcc's loadpoint mode: *PV* and *Now*) or a charging switch, optionally the car's level |
| Notification | The `notify` services of the Home Assistant app on your phones |
| Remote start | A start `button` (for example Home Connect), optionally a ready sensor |
| Battery (optional) | A charge sensor (%) and a power sensor; HomeSaldo never controls the battery |

## Known limitations

- One HomeSaldo per Home Assistant.
- Prices are optional and simple: an indication of what the solar power saved, and *cheap power counts as sun* below a limit you choose. No planning ahead on prices, on purpose; evcc or Smart Battery Pilot do that well.
- HomeSaldo never sets battery power or charge current; a charger without its own solar mode can only be allowed or stopped.
- Learning needs the recorder. Without history HomeSaldo uses the fixed power you enter.
- A car that sleeps reports no level; HomeSaldo uses the last known one and says how old it is.
- The panel and the reasons are in English and Dutch.

## Troubleshooting

- **Nothing switches.** Look at the appliance's reason. Usual causes: it is still in **simulation**, HomeSaldo is **off**, it is on **holiday**, a **manual mode** is set, or someone switched it by hand (then HomeSaldo leaves it alone until midnight).
- **Numbers look wrong.** Check the sign of the grid meter (**It shows a plus when you take power from the grid**) and that solar and grid sensors are in W or kW.
- **"Uses an entity that no longer exists"** under Repairs or on the dashboard: pick the entity again in the panel. Renamed entities are followed by themselves.
- **"Has not changed since …"** on the dashboard: the grid meter has not reported for half an hour, the battery for six hours, or solar power stayed the same for an hour while the sun is up. Check the meter or its connection; hide the point if this is normal for your meter.
- **"Has given no value since …"** on the dashboard: the sensor has been unavailable for a quarter of an hour. Without it HomeSaldo does not know how much sun there is, so nothing goes on. That time is left out of today's kWh.
- **"The device did not respond to the last command"** in a reason: the switch or air conditioner still shows its old state after a few minutes. HomeSaldo tries again; check its connection.
- **The panel looks old after an update.** Reload the page without cache (Ctrl+F5, or pull down in the app).
- **More detail.** **Settings > Devices & services > HomeSaldo > ⋮ > Enable debug logging**, reproduce it, then disable it again to download the log. Add the diagnostics to an issue.

## Removing HomeSaldo

1. **Settings > Devices & services > HomeSaldo > ⋮ > Delete.** HomeSaldo first puts back what it switched itself (the boiler off, air conditioners and the heat pump back to how they were, the charger back to its solar mode with charging allowed). Its devices, entities and Repairs go with it.
2. Remove HomeSaldo in **Settings > Marketplace > Installed** (or in HACS on Home Assistant older than 2026.11) and restart Home Assistant.

## Quality

HomeSaldo follows every rule of Home Assistant's [Integration Quality Scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/), Bronze through **Platinum**: a UI setup that can be changed later, translated texts, entities with categories and icons, diagnostics, Repairs, strict typing and tests for nearly every line (about 98%). Every change is tested automatically on two Home Assistant versions and type-checked against the newest. The official tiers are only given to integrations inside Home Assistant itself, so this is self-assessed; the checklist per rule is in [quality_scale.yaml](quality_scale.yaml).

**A house where everything goes wrong.** Tests let HomeSaldo run a simulated house for days, with clouds, a plug that is slow, deaf or cut off, a meter that drops out, and people who press switches and use the remote control. Whatever happens: what someone switched on is never switched off, what someone changed is left alone that day, and without sun nothing stays on because of HomeSaldo.

**Numbers that agree.** A number that shows in more than one place is the same everywhere, and parts add up to their total. Tests check that the day's sun, use and grid always add up, and that the sentence at the top and the appliance's checklist show the same sun. Before every release, [tools/preview/consistency.py](tools/preview/consistency.py) opens the panel in English and Dutch, in situations like little sun in the evening, a battery charging from the grid, or a simulation on day 1. It checks every window and tab, in the flows and the circles: the ring and the bar add up to the kWh they show, the solar power per appliance adds up, every percentage can be worked out from the numbers next to it, the times match, the simulations add up to the dashboard, every colour in every legend means one thing, and every sentence on the demo page (and so in the pictures here) is one HomeSaldo really writes.

## Help and bugs

Questions: the [topic on the Home Assistant forum](https://community.home-assistant.io/). Bugs and ideas: [GitHub issues](https://github.com/sanderlv/homesaldo/issues). Please attach the diagnostics (**Settings > Devices & services > HomeSaldo > ⋮ > Download diagnostics**), and if it helps, your exported configuration.

## Roadmap

- A small card for your own dashboards.
- More appliance types, based on what testers have at home (heat pump boilers, pool pumps).
- Learning from the simulation which thresholds work best.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](../CONTRIBUTING.md). Ideas that fall outside the principles above (for example price optimisation) may be declined.

## Support HomeSaldo

HomeSaldo is free and stays free. If it saves you money, you can [buy me a coffee on Ko-fi](https://ko-fi.com/sanderlv); the coffee cup at the top right of the panel goes there too.

## License

GPL-3.0. See [LICENSE](../LICENSE).
