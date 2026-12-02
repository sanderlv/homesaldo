# Changelog

## 0.9.0

- **Order**: put your appliances in order with the arrows. The sun goes from top to bottom: an appliance only sees what the ones above it leave, and its reason says so. New installations start with the EV charger, then switches, then climate.
- **Battery first**: appliances only start once the home battery is this full (Settings).
- **Overview** tab: today and the last 7 days in kWh (generated, used yourself, exported, from the grid), per appliance how much came from your own sun or battery, and a **simulation report** with a button to switch an appliance to live. Today's numbers also stand above the dashboard diagram, and as sensors.
- **Night remainder**: before sunrise, what is left in the home battery may run appliances that allow it, above the level to keep and only when the forecast says the sun fills the battery again today.
- New appliance type **Notification**, for a washing machine or dryer: every morning the solar window of the day, and live "now is a good moment", once a day and not when it already ran. Discover suggests washers and dryers as notifications, never as switches.
- **Pause**: a switch on the dashboard (and the entity *HomeSaldo Active*) makes HomeSaldo step back; it can also pause by itself while a helper such as your holiday mode is on.
- **Diagnostics** to attach to a bug report.
- An EV charger without a power sensor is no longer counted as using power just because charging is allowed.

## 0.8.0

- Choose your view on the dashboard: **Flows** (the Sankey diagram) or **Circles** (the round view from 0.4). Your browser remembers the choice.
- The round view now shows the real power of each appliance, and the dots run faster when more power flows.

## 0.7.0

- **Discover** (Appliances tab): HomeSaldo looks around your house and suggests appliances that could run on your own sun, the biggest users first.
  - It finds air conditioners and air-to-air heat pumps with a power meter, EV chargers with a solar mode, and switches with exactly one power meter on the same device.
  - From the last two weeks it shows what each one usually uses, how often it runs and how many kWh a day; switches that use almost nothing or are always on are left out.
  - Air conditioners that report exactly the same power share an outdoor unit; they are suggested as one appliance with one power sensor, so nothing is counted twice.
  - **Add** opens the form already filled in, with suggested thresholds; **Never suggest** hides a suggestion for good (and you can show hidden ones again).

## 0.6.0

- New appliance type **EV charger**. Your charger keeps following the sun on its own; HomeSaldo chooses its mode and whether it may charge.
  - One bar with sliders: *always charge to* (at night, from the grid or the battery), *before a sunny day* (a lower night level when the solar forecast says the sun will add the rest) and *on sun up to* (the charger stops there).
  - Works in % or km, for example with the range of your car.
  - Modes: Automatic, Full (whatever it costs), Sun only, Don't charge and Leave alone. A manual mode goes back to Automatic when the car is unplugged.
  - Tested with a Peblar: the solar option (for example custom_solar) and the full power option (default) are picked from the charger's own list.
  - Starts in simulation, like every appliance.

## 0.5.0

- Where does my sun go? The dashboard now shows a live flow diagram (Sankey): sun, battery and grid on the left, the house in the middle, every appliance and the rest of the house on the right. The width of a band is its power; dots run through the bands. Each appliance band shows how much of it comes from the sun, the battery and the grid.
- Measured power: choose one or more power sensors per appliance. HomeSaldo adds them up (one per outdoor unit for air conditioners that share one) and uses the real power instead of one fixed number.
- HomeSaldo learns from the recorder what each appliance usually uses: typical power, range, start-up peak, how often it runs and how many kWh a day. It also learns what the house uses at night. This runs shortly after starting and every night.
- "Suggest thresholds": one click fills in the on and off numbers from what was learned.
- An appliance that is only on in simulation no longer counts as using power.

## 0.4.0

- New dashboard: an animated flow diagram with round nodes for sun, grid, meter cupboard and battery, and the appliances below. Moving dots show the direction of the power; the faster they move, the more power flows.
- The battery shows its charge as a ring around the node.
- Appliances in simulation have a dashed ring; a manual mode turns the ring purple. Click an appliance to jump to its card.
- The README preview now shows the animation.

## 0.3.1

- Language setting for HomeSaldo's texts (panel and reasons): follow Home Assistant, English or Nederlands. Entity names keep following the language of Home Assistant.
- Releases are now created automatically when a new version passes validation.

## 0.3.0

- Dashboard with a flow diagram: sun, grid, meter cupboard (house use) and battery.
- Add, change and remove appliances, and change the energy sources, in the panel itself.
- Optional home battery (charge and power) as an energy source.
- Rules in plain language: "when the solar panels deliver more than 1.5 kW".
- Components are now called appliances (Verbruikers).

## 0.2.0

- Sidebar panel with Dashboard, Appliances, Settings and Logbook, in English and Dutch.
- New appliance type Climate: cool or heat on solar power, then restore the previous state.
- Clearer names for the rule numbers.

## 0.1.0

- Energy sources wizard: solar power, grid power, what the rules look at.
- Appliance type Switch: on and off on solar power, with a time window, minimum on and off times and a manual mode that reverts at midnight.
- Every appliance starts in simulation; reasons and logbook in English and Dutch.
