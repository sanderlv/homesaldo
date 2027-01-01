# Changelog

## 0.36.8

- Start page: the same links in Dutch as in English, with the live demo.

## 0.36.7

- Texts: the short description names all appliance types. No change in how HomeSaldo works.

## 0.36.6

- A much shorter page in the Marketplace and on GitHub. The full manual is in [docs](https://github.com/sanderlv/homesaldo/tree/main/docs).

## 0.36.5

- Shorter description; installing is simply through the Marketplace. No change in how HomeSaldo works.

## 0.36.4

- Texts: net metering has ended (README and website). No change in how HomeSaldo works.

## 0.36.3

- **Now & next**: the legend now names the grey block (room for the sun), and shows **probably** only when there is something to show.
- Screen readers: number fields and pop-up windows now have a name.

## 0.36.2

- Phone: long names no longer push the page sideways. This was visible under **Now & next** when several appliances get no sun, and on the dashboard with long appliance names.

## 0.36.1

- Car: a new choice in its settings, **Charging from the grid: Only at night / The whole day**. With the whole day it charges from the grid as soon as it drops below the level.
- With the whole day, the texts no longer speak of "tonight".
- Shorter names for the levels before a sunny or grey day. Their entity IDs stay as they are.

## 0.36.0

- **Automatic (heats and cools)**: a new choice for air conditioners. On the sun a cold room is heated and a warm one cooled, so you never have to change over. Your present setting stays as it is until you change it.
- **Going live takes over** a switch that is on already, so a boiler does not stay on for ever. A switch you turn on afterwards is left alone, as before.
- **Holiday**: heating and cooling each have their own temperature, so 27 °C never carries over into heating.
- **Changing between cooling and heating** puts the temperatures back to the ones that fit.

## 0.35.2

- **A coffee cup at the top right** of the panel, for who wants to support HomeSaldo on Ko-fi.

## 0.35.1

A last check of everything before 1 January. Tested as 0.35.1b1. Your settings and numbers stay as they are.

- **Error messages are visible** when saving fails with a window open, and say which field is still empty.
- **An air conditioner or heat pump without a device** can no longer be saved.
- **An Off number above the On number** no longer makes a switch flap; a line in the rules says so.
- **Every setting has a short explanation** in the Home Assistant screens.
- **Diagnostics leave out phone names.**
- Small fixes: *on* and *off* in your language, longer names in *Now & next* on a phone, and a clearer *Switch or smart plug*.

## 0.35.0

The same HomeSaldo, easier to read and safer. Tested as 0.35.0b1 to 0.35.0b4. Your settings and numbers stay as they are.

- **Nothing stays on by accident**: when a sensor disappears, you turn HomeSaldo off, you remove an appliance or a command gets lost, what HomeSaldo switched on is put back.
- **Better decisions** with export to the grid, after a restart, with remote start, air conditioners and the car.
- **A simpler dashboard**: one sentence says what happens now, today has its own card, and everything is said once.
- **Plain words**: *simulation* instead of trial period, *Air conditioner* instead of Climate, *the sun* instead of your sun.
- **In simulation a tile shows what the appliance really does**, with what HomeSaldo would have done under it.
- **Points of attention** are only there when something is wrong. Tips stand calmly at the bottom, and *Ready to go live* shows with the appliance.

## 0.35.0b4

Beta. Clearer words, and what you see is what really happens.

- The card with the flows and circles is called **Where your power goes now**. It shows power at this moment (kW); the card above it shows today (kWh).
- Appliances are a *what*, not a *who*: **What has enough sun now?** and **What gets the sun first?**
- **In simulation a tile shows what the appliance really does**: a boiler that is on says *On*, with *With HomeSaldo live it would be off now* under it, instead of *Would be off · actually on*. An air conditioner that runs without HomeSaldo now says *On* too.
- **The car**: the rules say that how far it charges at night depends on the day that comes after it.
- **Holiday**: an air conditioner says *cool to* or *heat to*, instead of *to*, and the explanation says why it is 27 °C.

## 0.35.0b3

Beta.

- **Points of attention** are only there when something is wrong, such as a sensor without a value. Only those are orange and counted at the top; otherwise it says *All good*.
- **Ready to go live** is no point of attention any more. It shows with the appliance itself: in its window and on *Now & next*, with the button.
- **Tips**, such as an appliance that could be measured, stand calmly at the bottom of the dashboard.
- It is *the sun*, not *your sun*: the words are changed everywhere, also in notifications and in the names of two sensors. Entity ids stay as they are.

## 0.35.0b2

Beta. The same HomeSaldo, easier to read: less on the screen, everything said once, plain words. Your settings and numbers stay as they are.

**Dashboard**

- The sentence at the top says it all: *The sun gives 2.4 kW now. On now: Kitchen boiler. Next: Air conditioners, from 3.0 kW, around 14:15.* The rows *Sun now*, *Next on* and *Battery first* that said the same again are gone.
- **Home balance today** has its own card, with the ring or bar, where your sun went and how much of it you used yourself. *Balanced at home* and *on balance with the grid* are gone.
- **System status** only has the switches, the battery, room for the sun and the price.
- **Attention points** only take room when there are any.
- Tiles show an icon for the type and a short reason, such as *3.3 kW of sun left, stays on above 0.8 kW*. Who goes first is in the window.

**Appliances**

- Clear titles: **Who has enough sun now?** and **Who gets the sun first?**
- The chart ends with the rest of the house and what is left over for the battery or the grid, instead of *Not shared out yet*.
- **Adding an appliance** starts with what it is, with one line on what HomeSaldo does with it. Then the device; the name fills itself in. Fields that only matter with something else (a start button, a charger mode) show when you need them.
- *Climate* is now called **Air conditioner**.

**Words**

- Settings read like questions you can answer: *Appliances wait until the battery is at*, *HomeSaldo looks at: the sun*, *Keep this much in the battery*. The same words are in Home Assistant's own windows.
- *Trial period* is simply **simulation** everywhere.
- Settings you hardly ever touch (most the battery charges with, share of the forecast) are under **Advanced**.

## 0.35.0b1

Beta. Everything gone through once more: the steering, the panel, the texts, the demo. It looks the same; most of this is about what happens when something goes wrong.

**Nothing stays on by accident**

- **Solar or grid sensor away while something runs:** HomeSaldo left it on, even past the end of its time window. Now the window always counts, and after 15 minutes without a measurement (or the appliance's own off delay, when that is longer) it goes off. An inverter that switches itself off at night counts as no sun.
- **HomeSaldo off, back to simulation, removing an appliance or giving it another device:** what HomeSaldo had switched on stayed on. Now it is put back first. A charger that HomeSaldo had stopped may charge again.
- **Several air conditioners or thermostats in one appliance:** change one by hand and HomeSaldo let go of all of them, so the others stayed on. Now it only leaves alone the one you changed.
- **A command that gets lost** (a slow or unreachable switch) is noticed, shown in the reason and tried again. A switch, air conditioner or thermostat that takes a while to show its new state is no longer taken for *someone else*, and neither is a plug that comes back off after a power cut.
- **A device that is away is no longer switched into the void:** HomeSaldo waits until it is back, then puts it back. One slow device no longer holds up the others.
- **Two rounds at the same moment** (the timer and a tap in the panel) could make an air conditioner forget that it was off before. They now wait for each other.

**Better decisions**

- With **Export to the grid**, running appliances were counted twice, and after a restart HomeSaldo forgot its own ones and switched them off.
- An appliance that just went on keeps its share of the sun until its meter shows it, so the next one does not go on for the same sun.
- **Remote start** without a ready sensor no longer presses start again after the program ran, or after a restart. **Start now** always works.
- **Room for the sun** no longer cools a room that is cool enough.
- Air conditioners that were off get their own temperature back, and a temperature is never outside what the unit can do.
- **Full** for the car stays until it is unplugged, also when the plug sensor drops out in between, and not until midnight. When a car is plugged in again, HomeSaldo checks the charger's mode.

**Numbers and texts**

- While a meter is away, that time is left out of today's kWh instead of being counted wrong, and the dashboard says there is no measurement instead of *0.0 kW* and *All good*. After a quarter of an hour it is a point of attention.
- Today's kWh are saved every 10 minutes: a power cut no longer costs the whole day.
- Simulation no longer counts an appliance that really runs already. *Solar used today* is the same number as on the dashboard, also with a battery that exports.
- When others go first, the reason says how much sun is left: *Sun at 3.3 of 7.9 kW*.
- A battery or other sensor you take out of the settings stays out.
- The panel: an emptied number field saves as empty, the car's bar on its tile follows the coming day like its window does, a running sensor may be a program state, errors stay readable for a while, more room between the settings, readable numbers on the coloured flows.
- **Discover** finds a Dutch or German forecast sensor, and no longer takes *Boiler boven* (upstairs) for an oven.

## 0.34.0

One picture instead of four rings, and betas from now on. Tested as 0.34.0b1.

- **The system status shows each number once.** The rings for now are gone from it: what happens now is in Flows / Circles, which shows it per appliance too. The status keeps its rows (sun now, who goes next, the battery, night and holiday).
- **Home balance today is one picture: what the house used today and where it came from**, as a ring (*21.8 kWh used* in the middle) or a bar. Next to it each part with its icon, number and words (*14.3 from your sun*, *4.3 from the battery*, *3.2 from the grid*), only the parts above zero.
- **Where your sun went is one line**, only when there was sun: *Your sun (24.6 kWh) went to: the house 14.3, the battery 4.8, the grid 5.5*.
- **Two key numbers instead of a long sentence**: *Balanced at home: 19.1 kWh · with the grid: 2.3 kWh out on balance*.
- **Ring or bar**, with the icons next to Home balance today, per Home Assistant user. *Two rings* and *ring and bar* are gone; who chose bars keeps bars.
- **Betas.** New versions come out as a beta first (for example 0.35.0b1). Only who turns on the Pre-release switch of HomeSaldo (Marketplace, or HACS before 2026.11; see the README) gets them. Everyone else gets one update when the tested version comes out, like this one.
- The check before every release also checks that the status card has one picture and shows every number once.

## 0.34.0b1

Beta. One picture instead of four rings.

- **The system status shows each number once.** The rings for now are gone from it: what happens now is in Flows / Circles, which shows it per appliance too. The status keeps its rows (sun now, who goes next, the battery, night and holiday).
- **Home balance today is one picture: what the house used today and where it came from**, as a ring (*21.8 kWh used* in the middle) or a bar. Next to it each part with its icon, number and words (*14.3 from your sun*, *4.3 from the battery*, *3.2 from the grid*), only the parts above zero.
- **Where your sun went is one line**, only when there was sun: *Your sun (24.6 kWh) went to: the house 14.3, the battery 4.8, the grid 5.5*.
- **Two key numbers instead of a long sentence**: *Balanced at home: 19.1 kWh · with the grid: 2.3 kWh out on balance*.
- **Ring or bar**, with the icons next to Home balance today, per Home Assistant user. *Two rings* and *ring and bar* are gone; who chose bars keeps bars.
- **Betas.** A version with a b, like this one, is a pre-release: only who turns on the Pre-release switch of HomeSaldo (Marketplace, or HACS before 2026.11; see the README) gets it. Everyone else gets an update when the tested version comes out. The demo on homesaldo.com stays on the tested version.
- The check before every release also checks that the status card has one picture and shows every number once.

## 0.33.0

Choose how you see the house and the sun.

- **Two rings, two bars, or a ring and a bar.** Icons at the top right of the system status; each Home Assistant user chooses for himself, and Home Assistant remembers it per user (the choice between flows and circles too, which before was kept per browser). New users start with two rings. The choice applies to now and to the home balance of today alike.
- **Two rings side by side**: the house (where its power comes from) and the sun (where it goes). In the middle the total, *0.8 kW use* and *0.4 kW produced*, instead of a percentage.
- **Fewer small numbers, with icons.** Under a ring or bar only the parts above zero, each with an icon for sun, battery, grid or house in its colour and its number; together they are the total. The own sun per appliance in Now & next uses the same icons.
- The house is always first, then the sun, in every look.
- On a narrow card the status list goes under the rings instead of being squeezed next to them.
- The check before every release looks at all three looks, and at the colours of the icons too.

## 0.32.6

- **Where the sun goes now: *Not shared out yet* instead of *Still free*.** The row is the sun no appliance counts on yet, not power that is free: the thresholds already leave room for the rest of your house, so the house does not count here. Under it, what really is left of the sun: *really export 0.6 kW*, the same numbers as the bar under the ring on the dashboard. The (i) explains it.
- The legend says *sun left for it*, the words of the checklists, and a car that is not connected says so in full instead of being cut off.
- The check before every release also looks at the Appliances tab.

## 0.32.5

A critical look at every screen, and checks so it stays right.

- **The battery says where its power goes.** When the battery charges partly from the grid, or delivers partly to the grid, the status says so: *charging 0.4 kW, of which 0.3 kW from the grid*. With the bar under the ring (*battery 0.1*), that adds up.
- **The circles show the house as the ring does.** Before, the house could show 2.7 kW in the circles and 2.5 kW in the ring. The battery now shows its kW too.
- **An appliance in simulation shows its real state in the flows and circles**, as the power there is real; the flask says it is simulated. Before, a heat pump that was really on could show *Off*.
- **Own sun per appliance in sun, battery and grid**, in kWh and in the colours of the home balance. The sun of the appliances HomeSaldo runs live adds up to the number in the green card, which now says which appliances it counts.
- **Colours with one meaning, everywhere.** *Set by hand* no longer has the purple of export; it is shown in the text colour. Green (runs) is no longer the teal of the battery. In the day plan the solar surplus is orange (sun) instead of green, the battery's expected hours pink, and the room for the sun a grey block instead of the grid's blue. Appliance icons are neutral.
- **Clearer words.** The car's checklist says *Not full yet* instead of *Room for the sun*, which is the night feature. *on sun now* became *during the day on sun only*, so it no longer reads as charging when the car is not. The go-live advice says *would have used live*.
- **A trial without its own start date counts today only**, as its sentence says.
- **A car that is not connected does not wait for sun.** *Where the sun goes now* says *no car connected* instead of *waiting* with a block it would need.
- **The check before every release** (`tools/preview/consistency.py`) now also checks every total against its parts, every percentage against the numbers next to it, and the meaning of every colour in every legend, in the flows and the circles, by hand and on holiday. `CONTRIBUTING.md` has a list for looking at every screen as a new user.
- **The demo tells a story that adds up**: reasons and checklists follow the sun of the scene and what the appliances above take, the go-live advice only for an appliance in simulation, and the washer's best moment also in the day plan.

## 0.32.4

Clearer colours and one ring.

- **The colours of Home Assistant's energy dashboard, one meaning each**: orange the sun, blue power from the grid, purple power back to the grid, pink the battery charging, teal the battery delivering. Before, blue meant both taking from and returning to the grid, and yellow meant the sun in one ring and the house in the other. They follow your theme: a theme that changes Home Assistant's energy colours changes them in HomeSaldo too. The same colours in the ring, the home balance, the flows, the circles, the car's sun chart and the day plan.
- **One ring instead of two.** The ring shows where the house gets its power now, with the own share in the middle. Where the sun goes now is a bar under it, like the bars of the home balance today.
- **Numbers you can check by hand.** Ring and bar show their parts in kW, and these add up to the house and the sun shown; the middle is worked out from those same numbers. Before, *House 0.8 kW* and *sun 0.4 kW* could come with 53% in the middle.

## 0.32.3

- **Thumbs in the logbook are for admins only, on the server too.** The panel already showed them only to admins; now the `homesaldo/feedback` command checks it as well, like every other command that changes something. Thanks to @frenck for the review.
- A test now checks that every command that changes something requires an admin. Only reading, the preview and the modes (like the mode entity) are open to every user.
- The preview refuses a value that is not a number at any time of day; in the evening it used to answer "nothing to show" instead.

## 0.32.2

Every number agrees with itself, wherever it shows.

- **The ring and the flows use one split** of who feeds whom, and the percentages are rounded so each track is exactly 100%. The middle is always the sun plus the battery of the outer track. Before, with a battery charging from the grid, the middle could disagree with the legend.
- **The home balance adds up to the tenth.** Each bar's total is the sum of its parts as shown, *used yourself* is exactly the sun to the house plus the battery, and when the grid filled the battery or the battery exported, the sentence says how much: *Of what came in, 1.2 kWh went into the battery.*
- **Who goes on next, with the same sun as its checklist.** When appliances higher up take part of the sun, *Next on*, the opening sentence and the checklist all say what is left for it and who goes first: *from 1.5 kW of sun left for it (now 0.8 of 2.4 kW)*. One in simulation *would* go on next, and carries the Simulation label.
- **The opening sentence only says what is true**: *Kitchen boiler is on*, instead of *runs on it* when the sun has gone.
- **No "no sun for it today" for one that already ran today**: then it is *no more sun today*, in the window and on Now & next.
- **One trial summary everywhere.** The window, Now & next and the go-live advice count the same days of the trial, for every kind of appliance.
- **A check before every release** (`tools/preview/consistency.py`) that opens every window and tab in several situations and fails on any number that disagrees.

## 0.32.1

- **The trial counts its own days.** The sun a simulated appliance would have used was counted over the last 7 days, while its trial said *day 1* and the dashboard counts today; the numbers did not add up. Now the window counts the days of the trial itself (at most the last 7) and says so: *Trial day 1: …; today live it would have used 1.2 kWh more sun.* On day 1 the appliances together give the same as the dashboard.
- **A trial from before 0.32 starts where simulation began.** 0.32.0 started every trial on the day of the update with 0 decisions. The start and the number of decisions now come from the logbook: the first of the latest simulated decisions.

## 0.32.0

A calmer, clearer panel, built around the question "what does it do now, and why?".

- **Every appliance window has the same five boxes, in the same order**: **Now**, **Control**, **Rules**, **Usage** and **Linked**. Green is a result (it runs), amber asks for attention (its switch cannot be reached).
- **Rules that explain themselves.** Under **Now** the rules are a checklist with the values of now: ✓ *Between 10:00 and 16:00 (now 13:40)*, ✗ *More than 2.0 kW of sun (now 1.2 kW)*, ✗ *Battery first: at least 80% (now 41%)*. For the car, a message or a remote start too (plugged in, room for the sun, ready to start, already done today).
- **When it probably goes on.** From the forecast: *Will probably turn on around 11:15, until about 15:30*, or *Probably stays on until about 16:00*. The dashboard's *Next on* gets the time as well.
- **See what a number does before you save it.** While you type the sun threshold, the window shows what it would mean today: *With these numbers today: about 6 h (10:15–16:15); now 4 h.*
- **Simulation as a trial period.** *Trial day 3: 14 decisions, live it would have used 5.8 kWh more sun.* Give simulated decisions a 👍 or 👎 in the logbook; with a 👎, HomeSaldo does not advise going live. A new trial starts each time you put an appliance in simulation, and it survives a restart.
- **Usage says where it comes from**: *Usage (Heat pump power, last 14 days)*, or *estimated with the fixed power of 0.4 kW*. The vague *Measurements* line is gone.
- **Linked entities with their role**: **Controls**, **Measures the power** or **Reads**, for every kind of appliance.
- **Dashboard**: one sentence on what happens now, a label **All good** or *2 points to look at* plus how many are in trial, and the status in three groups (Now, Battery, Night and holiday).
- **A ring with two tracks.** Outside: where the house gets its power now (sun, battery, grid). Inside: where the sun goes now (house, battery, export). The own share stays in the middle, the percentages are under it, so *15%* explains itself: 0.1 kW of sun out of 0.7 kW.
- **Home balance today.** One bar for where your sun went today (house, battery, export), one for where your use came from (sun, battery, grid), and the balance with the grid. Net metering used to do that on your bill; HomeSaldo does it at home.
- **Now & next**: a tidy table per appliance; the long text about the home battery sits behind its ⓘ.
- **Settings**: related fields sit together in small boxes (Measuring, Steering on, Battery first, Buying, Selling back, Cheap power).

## 0.31.0

- **Power price, optional.** Under **Settings > Power price** you can give a price sensor of your dynamic tariff (per kWh, per MWh or in cents) or a fixed price, and what exporting pays. Nothing changes without it.
- **What it saved, as an indication.** With a price, the dashboard shows what the own sun in your appliances was worth today (*≈ € 0.62 saved*): the kWh times the price of buying minus what exporting pays, at the price of that moment. Appliances in simulation count apart. Also as the sensor *Saved today*.
- **Cheap power counts as sun.** Below a limit you choose, appliances on Automatic go on within their allowed times (the battery does not have to go first), and the car charges at full power up to its solar limit. The reason says why: *Power costs € -0.02 per kWh now, below € 0.00: that counts as sun, so on.* HomeSaldo still plans nothing ahead on prices.
- The status on the dashboard shows the price now.

## 0.30.0

Ideas taken over from Smart Battery Pilot, where they fit HomeSaldo.

- **A stuck meter is pointed out.** When the grid meter has not reported for half an hour, the home battery for six hours, or solar power has not changed for an hour while the sun is up, the dashboard says so: *"Inverter power has not changed since 10:12"*. HomeSaldo would otherwise decide on an old number without anyone noticing. Hide it if this is normal for your meter.
- **Fuller diagnostics.** The download under **Settings > Devices & services > HomeSaldo > ⋮ > Download diagnostics** now holds every logbook line of every appliance and the current attention points: what HomeSaldo decided and why, for a bug report.
- **evcc works as the charger.** evcc's loadpoint mode (*PV* for the sun, *Now* for full) is recognised when you pick it as the charger's mode.
- **Every text checked in both languages.** A test makes sure English and Dutch have the same texts with the same values in them, so a translation never drops a number or a name.

## 0.29.0

- **Where the sun goes now.** The Appliances tab starts with one chart on one kW scale: the sun, and per appliance what it uses (solid), what it needs to start (dashed) and, when that reaches past the sun line, what it is short (striped). It shows what was hard to see in the list: everything that fits runs at the same time, and the order only counts when the sun is short. Tap a row to open the appliance.
- **The order list is simpler.** No line from the sun down any more, and no surplus and grid rows: the chart shows those. The battery (when it charges first) and the appliances keep their numbers, the same as in the chart.
- **Fix: no two appliances on the same sun.** An appliance that HomeSaldo switched on in this round now counts at once with its usual power for the ones below it. Before, its meter still showed 0 in that round, so with just enough sun for one, the next could go on as well and had to go off again after its delay.

## 0.28.0

- **Settings to look at for everyone.** Someone who is not an administrator now sees all settings, greyed out and without the save, test and backup buttons, instead of only "Only administrators can change this". Handy for others in the house, and for visitors of the live demo. Changing still needs an administrator.
- **No drag hint for who cannot drag.** The order of the appliances no longer tells a non-administrator to drag ≡; it says that only an administrator can change the order.

## 0.27.0

- **Everyone in their own language.** With the language on *Follow Home Assistant* (the default), the panel and every reason, explanation and point of attention now come in the Home Assistant language of whoever looks, English or Dutch. Two people in one house, or visitors of the live demo, each read their own. The logbook and the messages on your phone keep the language of Home Assistant, like the entity names. A language you choose in Settings still holds for everyone.

## 0.26.1

- **Fix: air conditioners that only take the mode on its own now start.** HomeSaldo sent the cool or heat mode along with the new setpoint, but not every integration takes it there (Generic thermostat, for one, ignores it), so such a unit stayed off. HomeSaldo now sets the mode first and then the setpoint, and does the same when it puts a unit back the way it was.

## 0.26.0

Simpler to read, after comparing HomeSaldo with similar projects (evcc, Omnibattery, Surplus Manager, PV Excess Control).

- **Names instead of entity ids.** Sensors and switches show as Home Assistant names them (*Inverter power 2500 W*), in Settings, in an appliance's window and in the points of attention. The entity id is in the tooltip.
- **Home Assistant's own picker.** Choosing a sensor or switch uses the same search as Home Assistant itself: by name, area or device, and only what fits (power sensors for the sun, climate entities for an air conditioner).
- **Next on.** The status on the dashboard names the appliance that goes on next, and from how much sun: *Next on: Air conditioners from 3.0 kW of sun (now 2.4 kW)*. Click it to open that appliance.
- **Less text.** The explanation of each Settings card, and of the day chart, is behind an **ⓘ**. The chart's legend has the six main colours; the rest is in its explanation. Room for the sun only shows tonight's plan when it is on, and two long labels are shorter.

## 0.25.1

- **Removing HomeSaldo puts things back.** Delete HomeSaldo and it first undoes what it switched itself: the boiler off, air conditioners and the heat pump back to how they were, the charger back to its solar mode with charging allowed. No more detour via Holiday first.

## 0.25.0

**Platinum.** HomeSaldo now follows every rule of Home Assistant's Integration Quality Scale, Bronze through Platinum. The official tiers only go to integrations inside Home Assistant itself, so this is self-assessed; [quality_scale.yaml](quality_scale.yaml) has the checklist per rule.

- **Repairs.** A sensor or switch that no longer exists now also shows under **Settings > Repairs**, naming the appliance and the entity, even when you never open the panel. It goes away by itself once the entity is back or picked again.
- **Change the energy sources from the integration page.** **Settings > Devices & services > HomeSaldo > ⋮ > Reconfigure** opens the same form as the first setup.
- **Tidier entity lists.** The numbers of the rules and the Simulation switch are now *configuration*, the Reason *diagnostic*, and every entity has its own icon. The *Control signal* sensor (a copy of what the panel shows) starts disabled on new installations.
- **Errors in your language.** When the panel cannot save something, it says so in English or Dutch instead of Home Assistant's English error text.
- **One log line when the sensors go away.** When the solar or grid sensor gives no value, HomeSaldo logs that once, and once more when it is back.
- **Strict typing and tests for nearly every line** (about 98%). Every change is now tested on two Home Assistant versions and type-checked against the newest.
- **Fix: a failed remote start is tried again.** When pressing the start button failed, HomeSaldo counted it as pressed and did not try again that day.
- **Ready for Home Assistant 2026.12**, including its new way of keeping entity states over a restart.
- **Fix: long names on the outer circles are no longer cut off** (for example *Wasmachine* in **Circles**); they lean inwards.
- **Shorter grid text in the flow chart:** *in balance* (*in balans*) instead of a cut-off *no import or export*.
- **README:** new sections on the entities, how HomeSaldo keeps up to date, examples, supported devices, known limitations, troubleshooting and removal.

## 0.24.1

- **Listed in the right Marketplace categories.** The manifest now names its categories (solar and batteries, EV charging, heat pumps and air conditioning), so HomeSaldo shows up under those filters in the Home Assistant Marketplace.

## 0.24.0

A second bug hunt, this time from other sources: Home Assistant's own quality rules and developer notes, the recorder, extra checks on the code, and the installation it runs in.

- **A renamed sensor or switch is followed.** Give an entity a new entity id and HomeSaldo now uses the new one by itself, in the settings and in every appliance. Before, it kept the old id and quietly stopped reading or switching it.
- **A sensor or switch that no longer exists is pointed out.** An attention point says which appliance uses it, with a button to pick another one. Until then, the card no longer pretends that switching worked.
- **Learning no longer starts over after every restart.** What HomeSaldo learned (what the house and each appliance use, the battery's most) is kept, so the cards no longer say *still learning* after a restart or update, and the history is not read again each time.
- **Lighter on small machines.** The nightly learning reads two weeks of history. It now reads it in the recorder's compact form instead of building a full state for each of the hundreds of thousands of values a P1 meter leaves behind.
- **No warm-up after a settings change.** Moving a slider or adding an appliance reloads HomeSaldo; it now goes on at once instead of only watching for two minutes. After a restart of Home Assistant it still warms up.
- **One of several inverters dropping out for a moment no longer looks like less sun.** HomeSaldo holds for up to 10 minutes; an inverter that stays away (switched off or removed) is then left out.
- **Ready for in-place entity renames** (Home Assistant 2026.11+): HomeSaldo's own entities can now get a new entity id without being removed and added again.

## 0.23.3

Found by walking through every page and window of the panel with real data from a running installation.

- **The logbook survives a restart.** The panel's logbook was empty after every restart or update of Home Assistant, while the day chart still showed what ran. Its lines are now kept.
- **"Would run" only when HomeSaldo pretends.** In the flow chart an appliance in simulation that was really on (switched on by you or a schedule) showed *would run*. It now shows *on*.
- **The car's level no longer covers the drag hint.** With the car almost full, its label sat on top of *drag the dots*. The hint is now a line under the bar: *Drag the dots to change the levels.*
- **One air conditioner is "it".** The rule of a single unit read *back to how they were*; it now reads *back to how it was* (*terug naar hoe hij stond*). Several units keep *they*.

## 0.23.2

- **Fix: the day chart no longer counts the car as house use.** The grey line on **Now & next** was the whole house, so a car charging at 11 kW stretched the scale to 15 kW: the sun became a flat line and the surplus disappeared. The line is now **the rest of the house**, without the appliances in the rows below (as the car's window and the learning already did since 0.22.3). Pointing at the chart shows the rest of the house and each appliance that ran with its own kW, which together make the whole house.

## 0.23.1

A deeper bug hunt: tested against Home Assistant 2026.12, plus what can go wrong with devices, sensors and restarts.

- **Ready for Home Assistant 2026.12.** The appliance devices no longer use the device info "like a dict", which 2026.12 warns about at every start and which stops working in 2027.12.
- **A device that fails no longer goes unnoticed.** When a switch, air conditioner or charger refuses an action (offline, out of range), the card says *"That did not work: … HomeSaldo tries again in a moment."*, the log gets one line instead of one every 30 seconds, and the other appliances carry on. With several air conditioners, only the units that really changed are put back later; a unit that could not be put back is tried again.
- **Everyone in the house can change a mode.** *On now*, *Start now* or *Charge now* in the panel needed an admin account (the mode entity itself never did). Settings stay admin-only.
- **Midnight is caught up after a restart.** When Home Assistant was off at midnight, manual modes that should go back to automatic at midnight now do so when it starts again.
- **Quarter-hour and half-hour forecasts.** A paid Forecast.Solar account and Solcast give the forecast per 15 or 30 minutes. HomeSaldo read each period as a whole hour, so the sun per hour looked half (or a quarter) as strong: fewer green hours for the car. Now the periods add up per clock hour. Just after midnight the forecast also switches to the new day at once.
- **A wrong sensor reads as "not available", not as a wild number.** An energy meter (kWh) picked as a power sensor, or a value like *NaN*, no longer counts as thousands of kW. *Watt* written out in a template sensor now also counts as W.

## 0.23.0

Bug fixes, after comparing HomeSaldo with evcc, Solar Optimizer and PV Excess Control and the problems their users run into.

- **The home battery cannot charge faster than it can.** What it takes first was counted as *all* sun above the house until it was full, so on a sunny morning nothing seemed left for the car or the other appliances. Now it takes at most its charging power per hour, for example 3 kW. Set it under **Settings > Home battery > Most it charges with**, or leave it empty and HomeSaldo learns it from the battery's power sensor.
- **Battery first no longer sends sun to the grid.** When the battery already charges as fast as it can and power goes to the grid, an appliance that fits in that may start, before the battery reaches its level (*"The home battery cannot take more sun (1.2 kW goes to the grid), so this may go first."*).
- **Plans follow battery first for every appliance**, not only the car: the boiler, air conditioners and heat pump on Now & next, and the morning advice of a washer or dryer, now wait for the battery's share as HomeSaldo itself does. Before, the advice could name a moment at which HomeSaldo would then hold the appliance back.
- **You win, for the rest of the day.** You switch off an appliance HomeSaldo switched on: it no longer switches it on again a few minutes later. You turn off or change an air conditioner HomeSaldo had cooling: it no longer puts it back later to how it was in the morning (which could even switch it on again). In both cases, and when a thermostat is changed, HomeSaldo leaves it alone until midnight; tap **Automatic** to hand it back sooner. This survives a restart.
- **Capacity of the home battery** is now always shown with Battery first, not only with Battery full today: the car's picture needs it too.

## 0.22.3

- **Fix: "the house" no longer includes the car.** What the house uses anyway is learned at night (01:00–05:00). That included a car charging at night, a heat pump and every other appliance HomeSaldo measures itself, so the house could look like 1.6 kW instead of 0.4 kW. Then the sun seemed to cover less: fewer green hours for the car (more nights charged to the *Day without sun* level) and no morning advice for the washer. Now HomeSaldo takes its own measured appliances out first. No extra sensor needed. The texts say *the rest of your house*.

## 0.22.2

- **The good-moment message of a washer that was not made ready** now also says you can start it yourself: *"Washer: now is a good moment, the sun delivers 2.4 kW. Start it yourself, or make it ready with Remote Start and HomeSaldo starts it."*

## 0.22.1

- **Remote start, not made ready: still a message.** When the washer is not made ready (no Remote Start pressed), it works as before: the morning advice, and once a day *"Washer: now is a good moment, the sun delivers 2.4 kW. Make it ready with Remote Start and HomeSaldo starts it."* Its lines say so too.

## 0.22.0

- **Remote start: HomeSaldo starts the washer itself on the sun.** A notification appliance gets an optional **Start button** (a button, script or switch), **Ready to start** (for example *Remote Start allowed*) and **Start at the latest at**. Load the machine and press Remote Start on it: HomeSaldo presses start once when the sun has enough to spare for a while, or at the latest time within the window, and sends a message. It shows as *Remote start*, for any brand that can be started from Home Assistant.
- **Starting it yourself always works**: on the machine, or with the new mode **Start now** (at once, once, then automatic again). HomeSaldo never stops a program; **Off** means no start and no messages. In simulation it only writes down what it would do.
- **Program states count as running**: *run*, *pause*, *delayed start* and *action required* (also as *BSH.Common.EnumType.OperationState.Run*); *ready*, *finished* and *inactive* as not running.
- **Discover suggests a remote start** when a device has a *remote start* sensor and a start button.

## 0.21.0

- **The car's window shows the coming day as a picture.** Hour by hour: the sun, what the house uses, what the home battery takes first, and what is left for the car. Hours where the car can charge on sun are green. *Sunny day*, *Normal day* and *Day without sun* now say it in those words (*"no hour is green"*), with a tag on the one the coming day is, and a line that says what it means for the night.
- **The home battery counts.** When the battery charges first (up to 80%, say), the sun it takes is no longer counted for the car. On a winter day the one good hour often goes into the battery; then it is a *Day without sun* and the car gets its higher night level. The car's windows on Now & next follow the same rule.
- **"Charges on sun from" as a slider** in the car's window, with presets for one phase (1.4 kW) and three phases (4.2 kW). The picture follows while you slide; it is saved when you let go.
- **The dots on the car's bar carry their names**, and the blue part of the bar runs to the level of the coming day.
- **Air conditioners look at the room, not only outside.** They start only when the room is warmer than a limit (cooling, 24 °C to begin with) or colder (heating, 19 °C), as the unit measures it itself. With an outside sensor that stays an extra condition. Once on, the unit's own thermostat keeps the room at the target.

## 0.20.2

- **Fix: a warning in the Home Assistant log** ("calls device_registry.async_get_or_create with a deprecated via_device parameter"). Newer Home Assistant links each appliance's device to the HomeSaldo device by its device id; HomeSaldo now does that, and keeps the old way for older versions. Without it, HomeSaldo would stop working in Home Assistant 2027.8.

## 0.20.1

- **Now & next, clearer.** The sun that came is an orange area, the forecast a dashed line, the house use a grey line, and where the sun is above the house the **solar surplus** shows in green. By day the scale also follows the house use, so the grey line is no longer cut off at the top.
- **The hover box uses the legend's colours**: every value has the same swatch as its line, and the solar surplus of that moment is in it too.
- **Appliances that probably get no sun share one line** under the timeline, instead of the same sentence nine times.
- **Fix: an error in the Home Assistant log after an update** ("the name homesaldo-panel has already been used"). The panel now registers itself only once.
- **Battery full today is on by default.** It decides by itself from the forecast (on grey days the battery still goes first), so it never needs switching per season. Attention asks for the battery's capacity when it is missing. A choice you made yourself stays.

## 0.20.0

- **A switch someone else turned on stays on.** HomeSaldo now only switches off what it switched on itself. Did you, a schedule or another automation turn it on, then HomeSaldo leaves it alone until it is off again, and the reason says so.
- **One morning message for several appliances.** When the washer and the dryer both have advice at the same time, the phone gets one message: *"Good moments today, on your own sun: Washer 11:15–15:45 · Dryer 12:00–15:00."*
- **EV charger: "Charges on sun from (kW)"**, under Advanced. Empty, it is learned from the charger's power as before; set it to 1.4 kW for a charger that switches to one phase on sun. It decides whether the coming day has sun for the car, and the car's windows on Now & next.
- **A simulated state is no longer green**: *Would be on* is grey, so it never looks like a real *On*.
- **Settings: the Save button only shows after a change**, instead of floating over the page.
- **The flask instead of "SIM"** in the flow diagram and the circles, like the *Simulation* label on the tiles.
- **Phone**: the legend on Now & next keeps each colour with its word, and the grid in the flow diagram shows *0.0 kW* instead of a cut-off sentence.

## 0.19.5

- **Fix: after a restart or reload, air conditioners that HomeSaldo had started kept running.** HomeSaldo only remembered in memory that it had started them and how they were before. A restart of Home Assistant, or saving any HomeSaldo setting (which reloads it), made it forget: the units kept cooling, and later "back to how they were" could even mean back to HomeSaldo's own setting. Now that is kept on disk, together with a switch HomeSaldo turned on, and it simply carries on.
- **Fix: notifications could go out twice on the same day.** Whether the morning advice and "now is a good moment" were already sent today is now also kept across a restart or reload.

## 0.19.4

- **Simulation switches nothing, also not with a manual mode.** Until now a manual mode (On, Off, Full, Solar only, Do not charge) acted for real even in simulation; a charger set to *Solar only* stayed on its solar mode after going back to Automatic, and a car could stay nearly empty. Now a manual mode in simulation is simulated too: the tile says *Would be on* and the logbook *Simulation, would …*. Want it to really switch? Put the appliance live.
- The note in the mode menu says so. (This replaces the put-back of 0.19.3, which is no longer needed.)

## 0.19.3

- **Back on Automatic in simulation, HomeSaldo puts back what a manual mode changed.** A manual mode (On, Off, Full, Solar only, Do not charge) switches for real, also in simulation. Going back to Automatic used to leave it that way, because simulation switches nothing: a charger stayed on its solar mode, a switch stayed on. Now HomeSaldo remembers how it was and puts it back, with a line in the logbook.
- **The mode menu and the window say so**: in simulation a manual mode does switch for real.

## 0.19.2

- **The home battery has a number in the order on solar surplus**: 1 when it charges first, otherwise after the last appliance. The appliances count on from there, so the numbers follow the list.
- **Icons on a phone**: the appliance icons in that list now also show on a narrow screen.

## 0.19.1

- **No more negative sun in a reason.** When an appliance higher in the order uses more than the sun, the one below sees 0 kW instead of, say, *Sun -1.3 kW*.
- **Dutch: "Wasmachine gaat voor"** for one appliance, "gaan voor" only for more.

## 0.19.0

- **Solar surplus, in plain words.** The Appliances list is now called *Order on solar surplus*: surplus is sun the house does not use itself, and HomeSaldo switches appliances on with it from the top down. The home battery on Now & next: *Probably charges on solar surplus 09:00–15:00, about 1.4 kWh more today. Appliances wait until it is at 80% (Battery first).*
- **What a mode does**: every mode in the menu has one line under its name (*Automatic: HomeSaldo switches it on the sun, by its rules*; *On: stays on, whatever the sun does*; …), and the window says what the current mode does.
- **Simulation is a label, not a dashed border**: tiles and the list show *Simulation* with the flask. A tile in simulation says *Would be on* or *Would be off*, and adds the real state when that differs (*Would be off · actually on*).
- **Now in the window**: the current reason under the rules, so you see why it is (not) on. *Nothing to report yet* now says what it means: in the last 7 days HomeSaldo would not have switched it on.
- **README animation**: frames end below the last whole card instead of halfway through one, and the moving dots are recorded at their real speed (fast dots no longer seem to run backwards).

## 0.18.0

- **Appliances: one list, from the sun down.** The list shows the whole chain: the sun (first for what the house itself uses), the home battery when it goes first, your appliances in their order, and at the bottom what is left over. Each appliance has one line with its main numbers (*on from 1.5 kW · 08:00–20:00*), whether it is in simulation and its manual mode if set. Drag and the eye work as before. Tap an appliance and the same window opens as from the dashboard; the separate cards are gone.
- **Rules as short lines instead of one long sentence**: **When**, **On**, **Off** (and **Extra**, **Night**, **Notification**, **To**, **Morning** where they apply), with the numbers in the lines.
- **EV charger in plain lines**: what the car has in the morning on a **Sunny day**, a **Normal day** and a **Day without sun**, and how far it charges on the sun by day. The labels under the bar are gone: the lines carry the same dot as each slider, and dragging a slider changes the number in its line.
- **Change and Remove** sit at the bottom of the window, also when you open it from the Appliances tab.

## 0.17.0

- **EV charger: before a grey day.** A fourth slider on the car's bar: when the coming day probably has no hour with enough sun for the car, it charges up to this higher level at night (for example 75%), on top of the normal night level. It starts at the same level as *Always, at night*, so nothing changes until you raise it. "Enough sun for the car" means the sun above the house plus the least the car charges with, learned from its power (about 1.4 kW on one phase, 4.2 kW on three).
- **A sunny day only counts when the car can use it**: a lot of kWh spread over weak hours no longer lowers the night level.
- **Fix: changing an appliance kept its holiday settings.** Saving an appliance from its form dropped *Keep going on holiday* and the holiday temperature.
- **On holiday, a notification appliance says *No notifications*** instead of *Waiting for sun*, without a best time.
- **Phone layout**: the flow diagram no longer hides a middle label behind a bar on the right (the battery shows its charge, export says *To grid*), appliance headers wrap instead of overlapping, suggestions put their buttons under the text, and the floating Save button no longer blocks taps next to it.
- **Plain words**: *on/off sensor* instead of *binary sensor*, *without solar buffer* only for a unit that has one, and a translated close button.

## 0.16.5

- **Timeline legend**: the grey line is now called *house use*, and the line samples in the legend are bigger, so you see which line is which.

## 0.16.4

- **Switches in the status** for HomeSaldo On/Off and Holiday, like Home Assistant's own, instead of text with a link. A holiday started by your own holiday mode shows the switch read-only, with the reason as its tooltip.

## 0.16.3

- **Today's numbers say what they are a share of**: *100% of your sun used yourself* (sun that did not go to the grid) and, new, *38% of your use from own sun or battery* (what the house used without the grid).

## 0.16.2

- **Fix: the Holiday card now saves.** Ticking *Keep going on holiday* or changing the holiday temperature was refused by the appliance check. The holiday settings are now checked on their own, are accepted in an import file, and are kept when you change an appliance through Home Assistant's own settings.

## 0.16.1

- **Safer appliance window**: Change and Remove moved from next to the close button to the bottom of the window. Remove now asks in the window itself (*Remove Electric car? …* with Cancel and Remove) instead of a browser pop-up, also on the Appliances tab.
- **Home battery on Now & next, in plain words**: it charges with all the sun the house does not use itself, and how much more is expected today; no more "sun left over", which sounded like a condition.

## 0.16.0

- **Holiday**, all in one place: a Holiday card in Settings. On holiday HomeSaldo puts back what it switched on itself and then leaves your appliances alone, except the ones you tick (**Keep going on holiday**). An air conditioner that keeps going cools only on the sun, to its holiday temperature (27 °C when cooling unless you change it; when heating, its own temperature), without solar buffer. The holiday starts with HomeSaldo's new **Holiday** switch or with your own holiday mode (the entity that used to pause HomeSaldo). The status says what keeps going.
- **On/Off instead of Pause**: off means HomeSaldo touches nothing at all.
- **Plain words**: no more "sun window" or "thresholds". For example *Today there is probably not enough sun for this appliance*, *Best time today: 11:15–15:45* and *Suggest numbers from its measurements*. "Override active" is now *Set by hand*.

## 0.15.0

- **Manual mode for a while**: picking a manual mode on a tile asks for how long: 1 hour, 3 hours, or until midnight (for a car: until unplugged). The tile shows it (*On · until 14:30*), the window offers the same choices, and afterwards the appliance goes back to Automatic by itself, with a line in the logbook. The end time survives a restart and is also an attribute (`until`) of the mode entity.
- **Today's yield** in the status: how much of your own sun went into your appliances today, and how much more would have in simulation.
- **Simulation result in the appliance window**: what it would have used of your own sun in the last 7 days, with a button to go live.
- **Tomorrow on Now & next**: a Today / Tomorrow switch shows tomorrow's forecast and when each appliance will probably run.
- **Shorter appliance forms**: what everyone needs at the top; delays, measured power, Room for the sun, phones and when a manual mode ends under **Advanced**.
- **Settings fold on a phone**, so the long page becomes a short list of headings.

## 0.14.1

- **No more flicker** in an open appliance window, on a phone in particular: the window only fades in when it opens, and every refresh only redraws what changed. The mode icons are drawn at once.
- **Air conditioners start at sensible numbers**: cooling above 23 °C outside, to 23 °C (was 20 and 21); heating below 15 °C outside, to 20 °C. Existing appliances keep their numbers; change them in the sentence of the appliance.
- **Room for the sun, clearer**: the 30% is where HomeSaldo stops switching on before sunrise, not where the battery stops. Below it the battery keeps delivering to the house, down to its own minimum. The setting is now called *Stop at battery charge*, with a short explanation.
- Dutch numbers in "Battery full today" now use a decimal comma.

## 0.14.0

- **Calmer dashboard tiles**: a tile shows the state, a short reason and one mode button that opens a short list of the other modes. Sliders, the full explanation and all modes are in the appliance's window.
- **One simulation line** at the top of the dashboard: how many appliances are in simulation and how many are ready to go live, with a button. A small flask on a tile replaces the SIM label.
- **Getting started**: a new installation gets three steps with checkmarks on the dashboard (energy sources, appliances, go live). It goes away when they are done, or when you hide it.
- **Send test notification**, under Settings > Notifications and in the window of a notification appliance.
- **Touch the timeline** on Now & next: point at or touch a moment for the time, sun, house, battery, forecast and what was on. Click a row to open that appliance.
- **Logbook per day**, with chips to show one appliance at a time.
- **Light theme**: sun-yellow and green text are darker on a light background, so they stay readable.

## 0.13.0

- **Battery full today**: with Battery first on, an appliance may go first when the sun that is left today still fills the battery as well. HomeSaldo compares what the battery still needs (from its capacity) with the sun left above the house until sunset, counted at a safety margin (70% of the forecast by default), and checks again all day: if the battery falls behind, it goes first again. Set it under Settings > Home battery.
- **Battery first also holds back notifications**: the "now is a good moment" message waits for the battery too, unless the battery gets full today anyway.

## 0.12.2

- **"Night remainder" is now "Room for the sun"** (*Ruimte voor de zon*): before sunrise, chosen appliances switch on early on what is left in the battery, so the battery has room when the sun comes up. Only the name changed; settings stay as they are.
- **Flows and circles are clickable**: an appliance opens its window, and sun, grid and battery open their sensor in Home Assistant.
- **Notifications in the appliance itself**: in the window of a washing machine or dryer, tap the phones that get its notifications. Untouched, it follows the standard phones under Settings > Notifications.

## 0.12.1

- **Round view**: a name is only shortened when it really does not fit; otherwise the circles zigzag so every name stays whole.
- The preview GIF shows the whole dashboard again, and there is a Dutch one too.

## 0.12.0

- New appliance type **Heat pump**: its thermostat goes a little further on the sun (0.5 °C steps, usually 0.5 to 1.5 °C, up to 5 °C), warmer when it heats and cooler when it cools, and back when the sun drops. The house stores the sun as warmth. HomeSaldo never changes the thermostat's mode.
  - **Hybrid safe**: with the heat pump's power sensor it only raises the thermostat while the heat pump itself runs, so the boiler does not start for it.
  - If someone or the thermostat's schedule changes the setpoint meanwhile, that wins and HomeSaldo steps back.
  - A raised thermostat is put back after a restart.
  - A point of attention when a heat pump has no power measurement.

## 0.11.4

- **Round view**: in the smaller appliance circles the icon and the state (On, Off, kW) no longer overlap.

## 0.11.3

- **Round view**: with many appliances every other circle sits lower (a zigzag), so each name has room under its own circle.

## 0.11.2

- **Home battery on Now & next**: the battery gets the sun first, so it is the first line of the timeline: when it probably charges on the sun, how many kWh of sun are left over today, and when it really charged.
- The night remainder band only shows when the night remainder really ran, or can still run.
- Clearer simulation report line when an appliance has not switched on yet.
- **Round view**: with many appliances the names go high and low in turns, so they no longer run into each other on a phone.
- The car's level on the EV bar stays inside the card at both ends, and section titles keep their line on a phone.

## 0.11.1

- **Phones by name**: notifications are set by ticking the phones with the Home Assistant app, shown by the name of their device, instead of typing notify services.
- **Per appliance**: Settings > Notifications shows who gets each notification, with **Change** to give an appliance its own phones; then only those get its notifications.
- **Night remainder** explained better: your house runs on the battery at night anyway; this only switches on appliances that would otherwise wait for the sun, a little earlier, so the battery has room for the sun.

## 0.11.0

- **Click a tile** on the dashboard and that appliance opens in a window: its numbers, simulation and modes, with **Change** for the rest. Changing or adding an appliance also happens in a window now, so the page stays in view.
- **Entities open in Home Assistant**: click a state, a sensor value or an entity name for the normal Home Assistant dialog of that entity.
- **Order** works like the lists in Home Assistant: drag the handle (≡), or use the arrow keys. The **eye** shows or hides an appliance on the dashboard; it keeps working either way.
- **EV charger "until full"**: slide *On sun up to* to the end and HomeSaldo never stops the charger itself; the car stops at its own charge limit.
- The panel uses more of a wide screen, and the timeline on **Now & next** is taller and scaled to the sun, so a car charging at night no longer flattens the solar curve.
- **Discover** no longer fills in every phone in the house for a washing machine or dryer; notifications go to the phones under Settings > Notifications.

## 0.10.0

- **A new look**, in the style of the other energy panels: a header with tabs and icons, cards with section heads, and a status card with a ring for how much of the house runs on your own sun or battery right now.
- **Points of attention** on the dashboard: HomeSaldo says what is missing or could work better (a power sensor on the same device, an outside sensor, a solar forecast, phones for notifications, an appliance ready to go live), with a button that fixes it. Hide a point and it stays away.
- **Now & next** replaces the Overview tab: today on one line, with the solar forecast, the sun and the house as measured, the night remainder, and per appliance when it may run, when it will probably run and when it really ran (or would have, in simulation). The simulation report and the own sun per appliance stay. kWh history is left to the Home Assistant energy dashboard.
- **Solar forecast per hour** from your Home Assistant energy dashboard, or estimated from a day total.
- **Solar buffer** for air conditioners: with a lot of sun left over, they cool (or heat) one or two degrees further, and go back when the sun drops.
- **Order** has its own card with big arrows on the Appliances tab.
- **Settings** as cards: energy sources, home battery, night remainder, notifications, behaviour and backup.
- **Night remainder** explained in numbers: when it runs tonight, the battery charge it keeps, the forecast it checks, and that your battery delivers the power by itself.
- **Morning advice** explained: the forecast, what the appliance needs and what the house uses.
- **Phones for notifications** set once in Settings; an appliance can still choose its own.
- **Export and import** of the whole configuration as one readable JSON file (Settings > Backup). Imported appliances always start in simulation.
- **Discover** only suggests real air conditioners and EV chargers: no settings switches of an air conditioner (such as 3D Auto), no selects of a battery, no thermostats without a cooling mode, no pumps. A progress bar shows while it searches.
- **EV charger**: when the car is asleep and its level is unknown, HomeSaldo uses the last known level and says how old it is.
- The expected sunny window of an appliance now stays inside its own time window.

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
