# HomeSaldo handleiding

[Terug naar de startpagina](../README.md) · [English](MANUAL.md)

## Wat HomeSaldo wel doet, en wat het laat

HomeSaldo is een **regisseur, geen regelaar**. Het doet echt iets: het zet apparaten aan en uit, verandert een stand of een setpoint en stuurt meldingen. Maar het neemt alleen de trage beslissingen, hooguit een paar keer per uur. De snelle regelaars blijven bij de apparaten die daarvoor gemaakt zijn.

| HomeSaldo beslist | Het apparaat blijft zelf doen |
|---|---|
| Boiler aan of uit | De thermostaat van de boiler stopt als het water heet is |
| Airco's koelen (of verwarmen), op welke temperatuur, en terug naar hoe ze stonden | De unit regelt zelf het vermogen van de compressor |
| De thermostaat van de warmtepomp iets hoger (of lager), en terug | De warmtepomp bepaalt zelf hoe hard hij draait |
| De stand van de laadpaal (zon of vol) en of hij mag laden | De laadpaal volgt in zijn zonnestand per seconde de zon |
| Welke verbruikers voor zonsopkomst de batterij mogen gebruiken | Je batterij-integratie (bijvoorbeeld nul op de meter) levert dat vermogen vanzelf |
| Wanneer *"Droger: nu is een goed moment"* komt | Jij start de droger |

HomeSaldo stuurt nooit het vermogen van een batterij of de laadstroom. Stopt HomeSaldo of Home Assistant, dan doet elk apparaat gewoon zijn eigen werk, zoals voordat je HomeSaldo installeerde.

## Uitgangspunten

1. **Regisseur, geen regelaar.** Trage beslissingen door HomeSaldo, snelle regeling door de apparaten zelf (zie hierboven).
2. **Eerst zelf verbruiken.** Zoveel mogelijk eigen zonnestroom zelf gebruiken. Een prijs is optioneel en alleen een extra: een indicatie van wat het bespaarde, en goedkope stroom die als zon mag tellen. HomeSaldo plant nooit vooruit op prijzen.
3. **Veilig vanaf de installatie.** Elke verbruiker begint in simulatie.
4. **Bij elke beslissing een uitleg**, in één zin.
5. **Handmatig gaat altijd voor**, en springt vanzelf terug naar Automatisch.
6. **Geen YAML.** Alles stel je in via het HomeSaldo-paneel.
7. **Het zegt wat er ontbreekt.** Aandachtspunten waarschuwen als er iets mis is, zoals een meter die stilstaat of geen waarde geeft. Tips laten zien wat HomeSaldo beter laat werken, met een knop die het regelt.

## Installeren

1. Ga naar **Settings > Marketplace**, zoek **HomeSaldo** en installeer het.
2. Herstart Home Assistant.
3. Ga naar **Settings > Devices & services > Add Integration > HomeSaldo** en kies je energiebronnen.
4. Open **HomeSaldo** in de zijbalk.

Home Assistant ouder dan 2026.11 heeft HACS in plaats van de Marketplace: zoek daar **HomeSaldo**.

<details>
<summary>Handmatig installeren</summary>

1. Download de broncode van de [laatste release](https://github.com/sanderlv/homesaldo/releases/latest).
2. Kopieer de map `custom_components/homesaldo` naar `/config/custom_components/homesaldo` in Home Assistant.
3. Herstart Home Assistant en ga verder bij stap 3 hierboven.

</details>

<details>
<summary>Nieuwe versies vroeg testen (beta)</summary>

Een nieuwe versie komt eerst uit als beta, bijvoorbeeld `0.34.0b1`. Alleen wie wil testen krijgt die. Alle anderen krijgen pas een update als de geteste versie uitkomt, bijvoorbeeld `0.34.0`. Zo test je mee:

1. Ga naar **Settings > Devices & services > Entities**, open **Filters**, klap **Status** open en vink **Disabled** aan: de schakelaar staat eerst uitgeschakeld.
2. Zoek op **HomeSaldo**: je ziet **Pre-release** en **Update**, van de Marketplace (vóór 2026.11 HACS).
3. Open **Pre-release**, dan het tandwiel, en zet **Enabled** aan.
4. Zet de schakelaar **Pre-release** aan, installeer de beta met **Update** en herstart Home Assistant.

Zet de schakelaar weer uit om alleen geteste versies te krijgen.

</details>

## Aan de slag

Een nieuwe installatie begint met een korte kaart **Aan de slag** op het dashboard: drie stappen met elk een vinkje (energiebronnen, verbruikers, live gaan) en een knop voor de volgende. Hij verdwijnt als alle drie klaar zijn, of als je hem verbergt.

1. **Ontdekken.** Druk op het tabblad Verbruikers op **Ontdekken**. HomeSaldo zoekt in je apparaten en stelt de grootste verbruikers eerst voor. Voeg toe wat je wilt, of druk op **Verbruiker toevoegen**.
2. **Op volgorde zetten.** Wat krijgt de zon als eerste? Sleep de handvatten (≡) op het tabblad Verbruikers.
3. **Simulatie bekijken.** Een paar zonnige dagen beslist en verklaart HomeSaldo zonder te schakelen. **In simulatie** op **Nu & straks** laat zien hoeveel meer zonnestroom het had gebruikt, en welke verbruiker klaar is om live te gaan.
4. **Aandachtspunten volgen.** Mist er een vermogenssensor, een zonverwachting of een telefoon voor meldingen? Bestaat een sensor of schakelaar niet meer? Het dashboard zegt het, met een knop die het invult. Geef je een sensor of schakelaar een nieuwe entity-ID, dan volgt HomeSaldo die vanzelf.
5. **Live gaan**, één verbruiker tegelijk.

## Het paneel

- **Dashboard**: bovenaan één zin over wat er nu gebeurt, bijvoorbeeld *De zon levert nu 2,4 kW. Nu aan: Keukenboiler. Als volgende: Airco's, vanaf 3,0 kW, rond 14:15.* Ernaast: **Alles in orde**, of hoeveel punten er zijn om naar te kijken, en hoeveel verbruikers in simulatie staan. Aandachtspunten staan er alleen als er iets mis is. Tips, zoals een verbruiker die je kunt laten meten, staan onderaan en tellen niet mee. Daaronder:
  - **Thuissaldo vandaag**: één beeld van wat je huis vandaag verbruikte en waar dat vandaan kwam, als ring of als balk (kies met de iconen naast de titel; Home Assistant onthoudt het per gebruiker). Ernaast elk deel met icoon, getal en woord, en één regel met waar de zonnestroom heen ging en hoeveel je er zelf van gebruikte. Het groene vak zegt hoeveel zonnestroom er vandaag in je verbruikers ging. Vroeger deed salderen het verrekenen op je rekening; HomeSaldo doet het thuis.
  - **Systeemstatus**: de schakelaars van HomeSaldo en Vakantie, de thuisbatterij, ruimte voor de zon en de stroomprijs.
  - **Waar je stroom nu heen gaat**: als **Stromen** of als **Bolletjes**.

  Elk getal staat er één keer. De kleuren zijn die van het energiedashboard van Home Assistant, met één betekenis per kleur: oranje de zon, blauw stroom uit het net, paars stroom terug naar het net, roze de batterij die laadt, turquoise de batterij die levert (een thema dat ze daar aanpast, past ze hier ook aan).

  De tegels blijven rustig: de stand, een korte reden en één knop met de modus. Een handmatige stand vraagt hoe lang: 1 uur, 3 uur of tot middernacht (bij een auto: tot afkoppelen); daarna gaat hij vanzelf terug naar Automatisch. In simulatie schakelt HomeSaldo niets, ook niet met een handmatige stand: de tegel toont groot wat het apparaat echt doet, en eronder wat HomeSaldo zou doen als dat anders is (*Aan*, met *Met HomeSaldo live was hij nu uit*). Klik op een tegel en die verbruiker opent in een venster, altijd met dezelfde vijf vakken in dezelfde volgorde:
  - **Nu**: wat hij doet en waarom, wanneer hij waarschijnlijk aangaat of hoe lang hij waarschijnlijk aan blijft (*Gaat waarschijnlijk rond 11:15 aan, tot ±15:30*, uit de verwachting), en zijn regels als checklist met de waarden van nu: ✓ *Tussen 10:00 en 16:00 (nu 13:40)*, ✗ *Meer dan 2,0 kW zon (nu 1,2 kW)*. Zo zie je meteen waar hij op wacht. Groen als hij draait, oranje als zijn schakelaar niet bereikbaar is.
  - **Bediening**: de modi, en simulatie met hoe het gaat: *Dag 3 van de simulatie: 14 beslissingen; de afgelopen 3 dagen had dit live 5,8 kWh meer zon gebruikt.* Het telt de dagen van de simulatie (hooguit de laatste 7), dus op dag 1 is het hetzelfde vandaag als op het dashboard. In het logboek geef je elke gesimuleerde beslissing een 👍 of 👎 (had je dit gewild?). Zolang er een 👎 staat, raadt HomeSaldo live zetten niet aan.
  - **Regels**: zijn getallen in een paar korte zinnen. Terwijl je een getal intypt zie je wat het vandaag zou betekenen: *Met deze getallen vandaag: ±6 uur (10:15–16:15); nu 4 uur.*
  - **Verbruik**, met waar het vandaan komt: *Verbruik (Xtend Power, afgelopen 14 dagen)*, of *Verbruik (geschat met het vaste vermogen van 0,4 kW)* als hij niet gemeten wordt.
  - **Gekoppeld**: wat elke entity voor HomeSaldo doet: **Bedient** (*Thermostaat Woonkamer*), **Meet het vermogen** (*Xtend Power*), **Leest** (een buitensensor, het bereik van de auto, een klaar-sensor).

  Klik op een stand, sensorwaarde of entity-naam voor het gewone Home Assistant-venster van die entity. Het paneel volgt je Home Assistant-thema, licht of donker.
- **Verbruikers**: bovenaan **Wat heeft nu genoeg zon?**, alles op één schaal in kW. Van boven naar beneden krijgt elke verbruiker de zon die er nog over is. Vol: hij draait. Licht: de zon die er voor hem is. Gearceerd: wat hij tekortkomt om te starten. Alles wat past draait tegelijk: de volgorde telt alleen als de zon tekortschiet. Het getal waarop een verbruiker start houdt al ruimte voor de rest van je huis. De laatste twee rijen zijn de rest van het huis, en wat er over is voor de batterij of het net.

  ![Wat heeft nu genoeg zon?](../images/stills/nl/sun-chart.png)

  Daaronder **Wat krijgt de zon eerst?**: de thuisbatterij als die eerst laadt, dan je verbruikers op volgorde. Per verbruiker één regel met de belangrijkste getallen. Sleep het handvat (≡) om de volgorde te wijzigen; het oogje toont of verbergt een verbruiker op het dashboard. De reden zegt hoeveel zon er voor hem over is, en in zijn venster ook wat er voorgaat: *"Nog 1,1 kW zon over; een melding vanaf 2,8 kW. (Elektrische auto, Keukenboiler gaan voor: 6,8 kW)"*. Tik op een verbruiker en zijn venster opent, net als vanaf het dashboard: de regels in een paar korte zinnen met de getallen erin (**Wanneer**, **Aan**, **Uit**; bij een auto het niveau in de ochtend op een zonnige, gewone of grijze dag, en hoe ver hij op zon laadt), en onderaan **Verwijderen** en **Wijzigen**.
- **Nu & straks**: vandaag op één lijn (of morgen, met de knop **Vandaag / Morgen**): zonverwachting, gemeten zon en huis, ruimte voor de zon, de thuisbatterij, en per verbruiker wanneer hij mag, wanneer hij waarschijnlijk draait en wanneer hij echt draaide. Onder de tijdlijn een overzichtelijke tabel met per verbruiker wanneer hij waarschijnlijk zon krijgt; het langere verhaal van de thuisbatterij (hoeveel zon er voor hem over is) zit achter zijn **ⓘ**. Wijs (of tik) op de tijdlijn voor dat moment: tijd, zon, huis, batterij, verwachting en wat er aan stond; klik op een rij om die verbruiker te openen. Daaronder de verbruikers in simulatie, elk met een knop om ze live te zetten, en per verbruiker wat hij vandaag gebruikte, verdeeld in zon, batterij en net, in de kleuren van het thuissaldo. De kWh-geschiedenis laat HomeSaldo aan het energiedashboard van Home Assistant.
- **Instellingen**: energiebronnen, thuisbatterij, ruimte voor de zon (met in getallen wat er vannacht gebeurt), stroomprijs, telefoons voor meldingen (met **Stuur testmelding**), vakantie, taal en back-up. Binnen een kaart staan instellingen die bij elkaar horen in een klein vak met een eigen kopje, zoals **Meten** en **Sturen op**, of **Inkoop**, **Teruglevering** en **Goedkope stroom**. Staat de taal op **Volg Home Assistant**, dan ziet ieder het paneel en de uitleg in zijn eigen taal. Sensoren en schakelaars staan er met hun naam en waarde; kiezen gaat met de zoekfunctie van Home Assistant zelf (op naam, ruimte of apparaat). De uitleg van elke kaart zit achter de **ⓘ**. Op de telefoon klappen de kaarten open en dicht. Wie geen beheerder is, ziet de instellingen ook, maar kan ze niet wijzigen, net als de volgorde van de verbruikers.
- **Logboek**: elke actie, echt of gesimuleerd, met de reden, per dag. Met de knopjes bovenaan zie je één verbruiker tegelijk. Een gesimuleerde beslissing heeft een 👍 en een 👎: had je dit gewild? Je duimen tellen mee in de simulatie van die verbruiker.

## Soorten verbruikers

- **Schakelaar**: alles op een schakelaar dat op zon mag draaien, zoals een keukenboiler op een slimme stekker. HomeSaldo zet alleen uit wat hij zelf aanzette: zette jij, een schema of een andere automatisering hem aan, dan blijft hij aan tot hij weer uit is.
- **Airco**: airco's die op zon koelen of verwarmen en daarna teruggaan naar hoe ze stonden. Met de **zonnebuffer** gaan ze bij veel zon een of twee graden verder, en terug als de zon zakt: het huis slaat de zon op. Met **Automatisch (verwarmt en koelt)** hoef je nooit om te zetten: onder 19 °C verwarmt hij naar 20 °C, boven 24 °C koelt hij naar 23 °C.
- **Warmtepomp**: de thermostaat gaat bij zon iets verder, meestal 0,5 tot 1,5 °C (tot 5 °C kan), en daarna terug: het huis slaat de zon op als warmte. HomeSaldo verandert nooit de stand. Met de vermogenssensor van de warmtepomp hoogt hij alleen op als de warmtepomp zelf draait, zodat bij een hybride de ketel niet aanslaat. Verandert iemand de thermostaat, dan gaat dat voor; na een herstart zet HomeSaldo hem terug.
- **Laadpaal**: één balk met vier schuifjes. Hoe ver hij 's nachts laadt, hangt af van de dag die daarna komt; op die dag staat een label *morgen*. **Zonnige dag** (een lager nachtniveau als de zon de rest doet), **Gewone dag** (daaronder laadt de auto 's nachts uit net of batterij), **Dag zonder zon** (een hoger nachtniveau als er de komende dag waarschijnlijk geen uur genoeg zon voor de auto komt) en **Laden tot** (overdag op zon; daar stopt hij; helemaal naar rechts is **vol**: dan stopt alleen de auto zelf, op zijn eigen laadlimiet). In % of in km. Hoeveel zon de auto minstens nodig heeft, leert HomeSaldo uit het laden, of je zet het zelf bij **Wijzigen > Geavanceerd > Laadt op zon vanaf**, bijvoorbeeld 1,4 kW als de laadpaal op zon naar één fase wisselt. Slaapt de auto, dan gebruikt HomeSaldo het laatst bekende niveau en zegt hoe oud dat is. Gaat de stekker er opnieuw in, dan controleert HomeSaldo of de laadpaal nog in de gekozen stand staat; kies je tijdens het laden zelf een andere stand op de laadpaal, dan blijft die tot HomeSaldo iets nieuws beslist.
- **Nooit onder een niveau**: standaard laadt de auto alleen 's nachts van het net. Kies bij zijn instellingen **Laden van het net: De hele dag** en hij doet dat zodra hij onder het niveau zakt.
- **Melding**: voor apparaten die je zelf start, zoals wasmachine en droger. 's Ochtends het beste moment van de dag met de uitleg erbij (meerdere verbruikers tegelijk in één bericht), en live *"nu is een goed moment"*, één keer per dag. De telefoons stel je één keer in bij **Instellingen > Meldingen**.
- **Start op afstand**: een wasmachine, droger of vaatwasser met een startknop in Home Assistant (bijvoorbeeld Bosch of Siemens met Home Connect). Jij zet hem klaar met Remote Start, HomeSaldo drukt op start als er genoeg zon over is, en uiterlijk op een tijd die jij kiest. Zonder sensor die zegt dat hij klaarstaat drukt HomeSaldo hooguit één keer per dag zelf; **Nu starten** werkt altijd. Een programma stopt HomeSaldo nooit.

## Slimme functies

- **Batterij eerst**: verbruikers wachten tot de thuisbatterij vol genoeg is. Met **Niet wachten als de zon hem vandaag toch wel vol krijgt** (standaard aan; vul de capaciteit van je batterij in) mag een verbruiker toch eerst als de zon van vandaag de batterij ook nog vol krijgt. HomeSaldo rekent met een veiligheidsmarge en kijkt de hele dag opnieuw. Op grijze dagen gaat de batterij gewoon voor, dus je hoeft hem nooit per seizoen om te zetten.
- **Batterij op vol vermogen**: laadt de batterij al zo snel als hij kan en gaat er zon naar het net, dan mag een verbruiker die daarin past toch al. Het **maximale laadvermogen** van de batterij (zelf invullen bij **Geavanceerd**, of HomeSaldo leert het) telt mee in elke planning: de batterij krijgt eerst zijn deel, maar nooit meer per uur dan hij kan.
- **Jij wint**: zet je een verbruiker uit die HomeSaldo aanzette, of zet je een airco of thermostaat uit of anders, dan gaat dat voor. HomeSaldo zet niets terug en laat hem tot middernacht met rust. Bij meer airco's in één verbruiker geldt dat voor de airco die je veranderde; de andere gaan door, en uit als de zon weg is. Tik op **Automatisch** om het eerder weer over te laten.
- **Er blijft niets per ongeluk aan**: HomeSaldo controleert of een apparaat deed wat het vroeg. Geen reactie: dan zegt hij dat en probeert hij het opnieuw. Een stekker die na een stroomstoring uit staat, is niet door iemand uitgezet, dus die gaat gewoon weer aan bij zon. Geen waarde van de zon- of netsensor: dan gaat er niets nieuws aan, en wat HomeSaldo aan heeft staan gaat na 15 minuten uit (of na zijn eigen uitvertraging, als die langer is), zodat het niet ongemerkt op het net draait. Een omvormer die 's nachts zichzelf uitzet betekent gewoon: geen zon.
- **Gemeten vermogen**: HomeSaldo leert uit de history wat een apparaat echt gebruikt, en **Getallen voorstellen uit metingen** vult ze in.
- **Ruimte voor de zon**: je thuisbatterij houdt het net zelf op nul, dus wat er 's nachts aan staat komt toch al uit de batterij. HomeSaldo beslist alleen welke *extra* verbruikers in de laatste uren voor zonsopkomst mogen draaien: alleen boven de lading die je wilt houden, en alleen als de zon de batterij die dag weer vult.
- **Ontdekken**: airco's, laadpalen en schakelaars met een vermogensmeting, de grootste eerst. Pompen, koelkasten, servers, netwerkspullen en thermostaten zonder echte koelstand blijven erbuiten.
- **Aan/Uit**: één schakelaar. Uit: HomeSaldo zet eerst terug wat hij zelf aanzette (wat jij met de hand koos blijft), en raakt daarna niets meer aan. Hetzelfde gebeurt met een verbruiker die je terugzet in simulatie, verwijdert of een ander apparaat geeft.
- **Vakantie**: op vakantie zet HomeSaldo terug wat hij zelf aanzette en laat hij je verbruikers met rust, behalve wat je aanvinkt op de kaart Vakantie. Een airco die doorgaat koelt alleen op zon, tot 27 °C tenzij je het aanpast (verwarmt hij, dan houdt hij zijn eigen temperatuur), zodat het lege huis niet te warm wordt. Met Automatisch verwarmt hij op vakantie onder 16 °C en koelt hij boven 27 °C. De vakantie begint met de Vakantie-schakelaar van HomeSaldo, of met je eigen vakantiestand.

## Back-up en delen

**Instellingen > Back-up** exporteert één leesbaar JSON-bestand met je energiebronnen en alle verbruikers met hun getallen. Importeren voegt verbruikers toe of vervangt alles; geïmporteerde verbruikers beginnen altijd in simulatie. Handig als back-up, bij een nieuwe Home Assistant, of om hulp te vragen: deel het bestand op het forum of geef het aan een AI-assistent.

## Stroomprijs (optioneel)

Onder **Instellingen > Stroomprijs** kun je HomeSaldo een prijs geven: een sensor van je dynamische tarief (Nord Pool, ENTSO-E, Tibber, Frank enzovoort, per kWh, per MWh of in centen) of een vaste prijs, en wat terugleveren oplevert (mag negatief). Daarmee krijg je:

- **Wat het bespaarde, als indicatie**: de zonnestroom in je verbruikers, maal de inkoopprijs min de terugleververgoeding, tegen de prijs van dat moment. Op het dashboard (*≈ € 0,62 bespaard*) en als sensor *Bespaard vandaag*. Verbruikers in simulatie tellen apart, als wat ze bespaard zouden hebben.
- **Goedkope stroom telt als zon**: onder een grens die je kiest (bijvoorbeeld € 0,00, voor negatieve prijzen) gaan verbruikers op Automatisch aan binnen hun toegestane tijden, ook als de batterij eerst zou gaan, en laadt de auto op vol vermogen tot zijn zongrens. De reden zegt het erbij.

HomeSaldo plant niet vooruit op prijzen.

## Bijwerken, beperkingen en problemen

- **Elke 30 seconden** leest HomeSaldo zijn sensoren en beslist; door de vertragingen in de regels schakelt hij hooguit een paar keer per uur. **'s Nachts (03:17)** leert hij uit de history wat elk apparaat en het huis gebruiken. Na een herstart wacht hij twee minuten met schakelen.
- **Prijzen zijn optioneel en eenvoudig**: een indicatie van wat de zonnestroom bespaarde, en *goedkope stroom telt als zon* onder een grens die je zelf kiest. Geen vooruitplanning op prijzen, bewust. HomeSaldo stuurt nooit het vermogen van de batterij of de laadstroom. Eén HomeSaldo per Home Assistant.
- **Er schakelt niets?** Kijk naar de reden bij de verbruiker: staat hij nog in **simulatie**, staat HomeSaldo **uit**, op **vakantie**, in een **handmatige stand**, of zette iemand hem zelf om (dan blijft HomeSaldo er tot middernacht af)?
- **"Gebruikt een entity die niet meer bestaat"** onder Repairs of op het dashboard: kies de entity opnieuw in het paneel. Een hernoemde entity volgt HomeSaldo vanzelf.
- **"Is sinds … niet veranderd"** op het dashboard: de netmeter meldt al een half uur niets, de batterij al zes uur, of het zonvermogen staat een uur stil terwijl de zon schijnt. Kijk naar de meter of de verbinding; verberg het punt als dit bij jouw meter normaal is.
- **"Geeft sinds … geen waarde"** op het dashboard: de sensor is al een kwartier niet beschikbaar. Zonder die sensor weet HomeSaldo niet hoeveel zon er is, dus er gaat niets aan. Die tijd telt niet mee in de kWh van vandaag.
- **"Het apparaat reageerde niet op de laatste opdracht"** in een reden: de schakelaar of airco staat na een paar minuten nog zoals hij stond. HomeSaldo probeert het opnieuw; kijk naar de verbinding.
- **Paneel oud na een update?** Ververs zonder cache (Ctrl+F5, of trek omlaag in de app).

## Verwijderen

**Settings > Devices & services > HomeSaldo > ⋮ > Delete.** HomeSaldo zet eerst terug wat hij zelf schakelde (boiler uit, airco's en warmtepomp terug naar hoe ze stonden, de laadpaal terug naar zijn zonnestand en laden toegestaan). Daarna HomeSaldo verwijderen in **Settings > Marketplace > Installed** (of in HACS bij Home Assistant ouder dan 2026.11) en Home Assistant herstarten.

## Kwaliteit

HomeSaldo volgt alle regels van de [Integration Quality Scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/) van Home Assistant, Brons tot en met **Platinum**: instellen en later wijzigen via de UI, vertaalde teksten, diagnostics, Repairs, strikte typing en tests voor bijna elke regel (ongeveer 98%). De officiële niveaus krijgen alleen integraties die in Home Assistant zelf zitten, dus dit is een eigen beoordeling; de lijst per regel staat in [quality_scale.yaml](quality_scale.yaml).

**Een huis waar alles misgaat.** Tests laten HomeSaldo dagenlang een nagebootst huis draaien, met wolken, een stekker die traag, doof of stroomloos is, een meter die wegvalt, en mensen die op schakelaars drukken en de afstandsbediening pakken. Wat er ook gebeurt: wat iemand aanzette gaat nooit uit, wat iemand veranderde blijft die dag met rust, en zonder zon blijft er niets aan door HomeSaldo.

**Getallen die kloppen.** Een getal dat op meer plekken staat, is overal hetzelfde, en delen tellen op tot hun totaal. Tests controleren dat zon, verbruik en net van de dag altijd optellen, en dat de zin bovenaan en de checklist van de verbruiker dezelfde zon laten zien. Voor elke release opent [tools/preview/consistency.py](tools/preview/consistency.py) het paneel in het Engels en Nederlands, in situaties als weinig zon 's avonds, een batterij die uit het net laadt of een simulatie op dag 1. Het controleert elk venster en elk tabblad, in de stromen en de bolletjes: de ring en de balk tellen op tot de kWh die ze laten zien, de zonnestroom per verbruiker telt op, elk percentage is na te rekenen uit de getallen ernaast, de tijden kloppen, de simulaties tellen op tot het dashboard, elke kleur in elke legenda betekent één ding en elke zin op de demopagina (en dus in de plaatjes hier) is er een die HomeSaldo echt schrijft.

## Hulp en bugs

Vragen: het topic op het Home Assistant-forum. Bugs en ideeën: [GitHub issues](https://github.com/sanderlv/homesaldo/issues). Voeg graag de diagnostics toe: **Settings > Devices & services > HomeSaldo > ⋮ > Download diagnostics**.

## HomeSaldo steunen

HomeSaldo is gratis en blijft gratis. Bespaart het je geld, dan kun je me [trakteren op koffie via Ko-fi](https://ko-fi.com/sanderlv).

## Licentie

GPL-3.0. Zie [LICENSE](../LICENSE).
