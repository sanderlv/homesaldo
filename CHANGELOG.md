# Changelog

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
