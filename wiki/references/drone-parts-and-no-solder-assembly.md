---
title: >-
  Drone parts and no-solder assembly
category: references
tags: [drone, parts, hardware, pixhawk, budget]
sources:
  - conversation:2026-11-11
  - https://ardupilot.org/copter/docs/common-autopilots.html
  - https://docs.px4.io/main/en/frames_multicopter/holybro_x500v2_pixhawk6c.html
  - https://www.expresslrs.org/quick-start/ardupilot-setup
created: 2026-11-11T00:00:00Z
updated: 2026-11-11T00:00:00Z
summary: >-
  Which flight controllers, power modules, motors, ESCs, radios, GPS modules, batteries and chargers let a Pixhawk-based drone be built with plug-in cables only, with prices and wiring gotchas seen on 2026-11-11.
provenance:
  extracted: 0.65
  inferred: 0.2
  ambiguous: 0.15
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Drone parts and no-solder assembly

> Source: ArduPilot, PX4, Holybro and retailer pages read on 2026-11-11. Holybro and several retailer pages blocked direct reads, so most prices come from search snippets. Treat every price as approximate; "unverified" marks anything a source did not confirm.

The owner wants no soldering. The rule that falls out of the research: **only Pixhawk-class boards (Holybro Pixhawk 6C and 6C Mini) give plug-in connectors for GPS, radio and the Pi.** Small FPV-style boards are cheaper but use solder pads for their serial ports.

## Flight controllers

| Board | Price | Size / weight | Free serial ports | Soldering |
|---|---|---|---|---|
| **Pixhawk 6C Mini** | $176.99 (Holybro, Pyrodrone) | 54.3x39x17.5 mm, 42.4 g (Model A); 58.3x39x18.15 mm, 46.8 g (Model B) | 4 on JST-GH: Telem1, Telem2, GPS1, GPS2 | None. A cable set ships in the box, but no source lists its cables |
| **Pixhawk 6C** | $166.49 plastic case, $189.99 aluminum; $245.99 with PM06 and M10 GPS | Unverified | 5: Telem1-3 and GPS1-2 | None |
| Pixhawk 4 Mini | Discontinued per PX4 docs | n/a | n/a | n/a |
| Radiolink MiniPix | About $184, currency unclear | Unverified | 2 MAVLink + 1 GPS | ArduPilot's page carries a licensing caveat, so skip |
| CUAV (Nora, V6X, X7), CubePilot Cube Orange/+ | Unverified | Larger | Several | Cube needs a carrier board; both cost well above the 6C |
| Kakute H7 V2 | $52, made to order | 35x35 mm, 30.5 mm pattern, 8 g | 6 (UART2 is an unusable Bluetooth chip) | Plugs only for the ESC and video ports; UARTs and I2C are pads |
| SpeedyBee F405 V3/V4 | Stack with 55 A ESC $69.99-86.49; FC alone unverified | 9.6 g, 30.5 mm pattern, 9-25 V input | One free (UART3), plus RC on UART2 and GPS on UART6 | Plugs for the ESC and video only; I2C and M5-M8 are pads. No compass. ELRS needs both R2 and T2 |
| Matek H743 family | $84.99-126.49; many listings out of stock or marked discontinued | Page says "tbd" | 7 | Mostly pads (unverified). ELRS needs `BRD_ALT_CONFIG=1` on Rx6 |

- ArduPilot lists all of the above except it marks Kakute H7 Mini and CUAV V5 as discontinued.
- PX4 lists the 6C and 6C Mini as "Pixhawk standard"; Kakute H7 V2, Cube, Nora and Radiolink PIX6 are manufacturer-supported.

## Power
- **Power module:** Holybro PM02 V3 takes 2-12S and outputs 5.2 V at up to 3 A. It has an XT60 input and a plug-in cable to the POWER1 port, and costs $18.99-36.19. PM06 V2 (2-14S, 5.2 V / 3 A) is $20.99 at Holybro. Both are analog modules, which do not work with the Pixhawk 5X/6X (those need a digital module). It also reports battery voltage and current.
- **Do not power the Pi from the flight controller.** ArduPilot says not to power the Pi's 5 V from the TELEM port, and PX4 says to use a separate BEC. The Pixhawk can power only a few low-power peripherals.
- **Pi 4 supply:** the official supply is 5.1 V at 3.0 A. ArduPilot says Pi needs range from about 80 mA to 2.5 A. Community reports put the undervoltage warning near 4.65 V (unverified), so use a regulator at 5.1-5.2 V with short, thick wires.
- **No-solder Pi power options:** a Readytosky XT60-input USB supply (3-6S in, 5 V at 3.4 A out; price not captured); a BEC with a connector fitted (Matek UBEC Duo $19.99, 4 A, 5 V; Holybro Mini UBEC 5A £23.99, both with bare leads, so check the plug); or a spare XT30 port on the X500 V2 power board feeding a BEC with an XT30 plug (inference).
- **Pi-to-flight-controller link:** simplest is a USB cable (appears as `/dev/ttyACM0` per PX4 docs). Or use a TELEM2 cable to Pi pins 8, 10 and 6 (TX, RX, ground), 3.3 V logic. ArduPilot settings for the cable route are `SERIAL2_PROTOCOL=2` and `SERIAL2_BAUD=921`.

## Motors and ESCs
- **Verified plug-in route:** the Holybro X500 V2 ARF kit has motors on XT30 plugs, 20 A BLHeli_S ESCs pre-wired, 1045 props, and a power board with an XT60 battery plug and XT30 ESC plugs. It is a 500 mm frame with a platform board that has Pi 4 mounts.
  - Prices: $260 (Spexdrone), $329.99 (NewBeeDrone, sold out), £329.90 (Flying Tech). The frame alone is £134.90.
  - Motor KV is listed as 920 on most pages, 880 on one. ESC signal plugs go into the 6C PWM outputs, white wire up.
- **Loose ESCs with bullet plugs:** Spedix ES20 Lite 20 A is $8.99-10.99 each. The Holybro QAV250 20 A is £14.50 and sold out.
- **Cheap F450 kits** run about $100-140 (RCDrone, sold out). Whether their power boards need soldering was not confirmed; they usually do.
- **Matching rules** (Oscar Liang table): pick prop and cell count first, then KV.

| Prop | 4S | 6S |
|---|---|---|
| 5 inch | 2300-2700 KV | 1700-2100 KV |
| 6 inch | 2100-2500 KV | 1500-1900 KV |
| 10 inch | not listed | about 900 KV |

A 450-500 mm frame suits 10-inch props with about 900 KV on 4S, which is what the X500 V2 uses.
- **Common mistakes:** KV too high for the prop, wrong CW/CCW direction, ESCs rated below the motor's draw, no threadlocker, the wrong power module type, bench tests with props on.

## Radio
- **Handsets:** RadioMaster Pocket $54.99-80 (GetFPV about $71); TX12 Mark II ELRS $99.99; Zorro ELRS $119.99 on RadioMaster's chart and $145-149 at resellers.
- **Receivers:** RP1 V2 $18.99-24.99, RP2 $18.99-24.99, RP3 $23.99-31.99. These are bare boards with solder pads. **RP3-H** ($19.99, or $25.99 at Pyrodrone) is the only pre-wired one found: a 4-wire JST-GH CRSF pigtail, dual antennas. Pixhawk TELEM ports are 6-pin GH, so the pigtail probably won't fit directly; whether a GH6-to-DuPont cable bridges this is unverified.
- **ELRS (CRSF) needs a real serial port.** On the 6C and 6C Mini the RC IN pin is a timer input and cannot take CRSF. Use a Telem or GPS port (on the Mini, SERIAL1-4). Set `SERIALx_PROTOCOL=23` and `RSSI_TYPE=3`, enable the 420K baud bit in `RC_OPTIONS`; ArduPilot 4.1 or newer is required. FPV boards need the receiver on a UART's RX and TX pads (R2/T2 on SpeedyBee, R6/T6 on Kakute), which means soldering.
- **Cheaper routes:** borrow any ELRS transmitter (the receiver only needs the same bind phrase), buy a used handset, or consider a FlySky i6X (price in [[references/drone-kits-and-platforms-compared]]; its SBUS output suits the 6C's RC port).

## GPS and compass
- Holybro M10 $43.99 (Holybro) or $57.99 (Pyrodrone); Holybro M9N $38.99 (Race Day Quads). Both have an IST8310 compass. The 10-pin GH version plugs into GPS1; the 6-pin fits GPS2. Matek M10Q-5883 $39.99-51.99.
- The 6C and 6C Mini have an internal compass, but ArduPilot prefers an external one away from power wires and ESCs. FPV boards have no compass and their I2C pads need soldering.

## Batteries and chargers
- **Batteries** (4S 5000-5200 mAh, XT60): Tattu 5200 mAh 35C $62.99-85.49; ZOP 5000 mAh 60C $52.91; Turnigy 5200 mAh LiHV $95.19 (needs a LiHV-capable charger). For a 5-inch quad Oscar Liang lists 1300-1500 mAh on 4S.
- **Chargers** (both with a built-in AC supply): SkyRC B6AC Neo $55.99-59.95 (60 W on AC); HOTA D6 Pro $118.95-151.99.
- **Bags** range from about £4.90 to $26. Bags only slow a fire; Oscar Liang recommends a vented metal ammo box for storage.
- **Safe handling:** charge at 1C with the balance lead connected, never unattended; store at 3.80-3.85 V per cell; land at about 3.5-3.6 V per cell; retire swollen packs to a recycling or hazardous-waste site. See also [[references/drone-rules-and-local-flying]].
- **Shipping:** USPS limits standalone batteries to domestic ground, 5 lb and under 100 Wh. A 4S 5 Ah pack is about 74 Wh (qualifies); a 6S 5 Ah pack is about 111 Wh (over, my calculation). eBay's US rules for LiPo packs were not found (unverified). Avoid buying used LiPo packs.

## Tools and hardware
No price sources found; rough estimate $25-40 for all:
- hex drivers (1.5-3 mm), blue threadlocker, zip ties, Velcro battery straps, M3 standoffs;
- foam tape or grommets for vibration damping (the Kakute uses 3 mm grommets);
- wire cutters and tweezers (the PX4 build guide lists these);
- a multimeter to check the BEC output under load.

## Parts lists (approximate)

**Medium, about 500 mm (X500 V2 route)**

| Part | Price |
|---|---|
| X500 V2 ARF kit | $260-330 |
| Pixhawk 6C Mini | $177 |
| PM02 V3 | $19-29 |
| M10 GPS | $44 |
| RP3-H receiver | $20-26 |
| Pi regulator | about $10-25 (estimate) |
| 4S 5000 mAh battery | $53-85 |
| Charger | $56-60 |
| Bag | $5-15 |
| Tools | $25-40 (estimate) |

Total about **$670-830 without a radio**. A new Pocket adds $55-80; a borrowed one adds nothing. Alternative: Holybro's X500 V2 kit is listed at **$507.99** with a Pixhawk 6C or 6X (confirm which), an M10 GPS and a telemetry radio; adding receiver, Pi power, battery, charger and tools gives about $650-750.

**Small, about 250-330 mm:** (correction, later on 2026-11-11: Holybro still sells the QAV250 **ARF** kit at $219, in stock, shipping from China; see [[references/drone-import-duty-and-used-parts]]). The best plug-in kit is the Holybro QAV250 Complete (6C Mini, PM06 V2, M10 GPS, video transmitter) at £524.99, or $517-657 (RCBuying). Frame weight is 347 g, and a Pi 4 build would likely fly at 0.6-1 kg (unverified). With receiver, Pi power, battery, charger and tools the total is about $650-800. The only cheaper route is a SpeedyBee or Kakute stack at $70-90, which needs soldering. A small build saves very little over the medium one, so choose by Pi mounting space.

## Related
- [[references/drone-kits-and-platforms-compared]]
- [[concepts/flight-firmware-and-companion-control]]
- [[synthesis/drone-build-decision-2026-11]]
- [[projects/drone/drone-project-overview]]

## Sources
- [ArduPilot: choosing an autopilot](https://ardupilot.org/copter/docs/common-autopilots.html)
- [ArduPilot: Pixhawk 6C](https://ardupilot.org/copter/docs/common-holybro-pixhawk6C.html)
- [ArduPilot: compass setup](https://ardupilot.org/copter/docs/common-compass-setup-advanced.html)
- [ArduPilot: Raspberry Pi via MAVLink](https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html)
- [ExpressLRS: ArduPilot setup](https://www.expresslrs.org/quick-start/ardupilot-setup)
- [PX4: flight controllers](https://docs.px4.io/main/en/flight_controller/)
- [PX4: Pixhawk and Raspberry Pi](https://docs.px4.io/main/en/companion_computer/pixhawk_rpi.html)
- [PX4: Holybro PM02](https://docs.px4.io/main/en/power_module/holybro_pm02.html)
- [PX4: X500 V2 with Pixhawk 6C](https://docs.px4.io/main/en/frames_multicopter/holybro_x500v2_pixhawk6c.html)
- [Holybro: Pixhawk 6C Mini specifications](https://docs.holybro.com/autopilot/pixhawk-6c-mini/technical-specification)
- [Holybro: power module comparison](https://docs.holybro.com/power-module-and-pdb/power-module-comparison)
- [Holybro: Kakute H7 V2](https://docs.holybro.com/fpv-flight-controller/kakute-h7-v2/overview)
- [Holybro: PX4 dev kit X500 V2](https://holybro.com/products/px4-development-kit-x500-v2)
- [Flying Tech: X500 V2 frame kit](https://www.flyingtech.co.uk/product/holybro-x500-v2-quadcopter-frame-kit/)
- [RadioMaster: radio comparison chart](https://radiomasterrc.com/blogs/radiomaster-press/radiomaster-radio-comparison-chart)
- [RadioMaster: RP3-H receiver](https://radiomasterrc.com/products/rp3-h-expresslrs-2-4ghz-nano-receiver)
- [Oscar Liang: prop, motor and LiPo table](https://oscarliang.com/table-prop-motor-lipo-weight)
- [Oscar Liang: LiPo battery guide](https://oscarliang.com/lipo-battery-guide)
- [Holybro: M9N/M10 GPS](https://holybro.com/products/m9n-m10-gps-v2)
- [USPS: how to mail lithium batteries](https://www.uspis.gov/wp-content/uploads/2026/08/How-to-Mail-Lithium-Batteries.txt)
- [Race Day Quads: HOTA D6 Pro](https://www.racedayquads.com/collections/battery-chargers-accessories/products/hota-d6-pro-dual-channel-325w-15a-ac-dc-battery-charger)
