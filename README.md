# BYD EV Pro — Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)

Custom Home Assistant integration for [BYD EV Pro](https://github.com/ant0nkr/ev-pro-app) — receive real-time vehicle telemetry from your BYD EV via webhook.

## Features

- **25+ sensors**: battery SOC, voltage, current, power, temperatures, range, odometer, speed, charging state, climate status, and more
- **GPS device tracker**: real-time vehicle location on the HA map
- **Voice actions**: configure HA scripts as voice commands in the BYD EV Pro app
- **HMAC webhook security**: optional signature verification for incoming data
- **Zero polling**: the car pushes data — no cloud API, no scraping

## Installation

### HACS (recommended)

1. Open HACS → Integrations → **Custom repositories**
2. Add `https://github.com/ant0nkr/ev-pro-ha-integration` as an **Integration**
3. Search for "BYD EV Pro" and install
4. Restart Home Assistant

### Manual

Copy the `custom_components/byd_ev_pro` folder into your Home Assistant `config/custom_components/` directory and restart.

## Setup

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **BYD EV Pro**
3. Enter your vehicle name
4. Copy the generated webhook URL into the BYD EV Pro app (Settings → Home Assistant)

## Configuration

In the integration options you can configure:

- **Long-lived access token** — allows the car to call HA services (voice commands, automations)
- **Webhook secret** — HMAC-SHA256 signing key for verifying incoming webhooks
- **Voice actions** — map HA scripts to voice phrases (Ukrainian / English) that can be triggered from the car

## Sensors

| Sensor | Device Class | Unit |
|--------|-------------|------|
| Battery Level | battery | % |
| Battery Health | — | % |
| HV Battery Voltage | voltage | V |
| HV Battery Current | current | A |
| Battery Power | power | kW |
| Battery Energy Remaining | energy_storage | kWh |
| 12V Battery | voltage | V |
| Cell Max/Min Voltage | voltage | V |
| Cabin Temperature | temperature | °C |
| Outside Temperature | temperature | °C |
| Battery Max/Min Temp | temperature | °C |
| Motor Temperatures | temperature | °C |
| EV Range | distance | km |
| Odometer | distance | km |
| Speed | speed | km/h |
| Vehicle State | — | OFF/ON/REMOTE ON |
| Charging State | — | Not Charging/Charging/Complete |
| Charging Gun | — | Disconnected/AC/DC |
| Grid Power | power | kW |
| Charging Loss | power | kW |
| Charging Loss Percent | — | % |
| Charge Energy From Grid | energy | kWh |
| Charge Energy Into Battery | energy | kWh |
| Climate | — | Off/On |
| Fan Speed | — | — |
| Steering Wheel Heat | — | Off/On |
| Seat Heat | — | Off/Level 1/Level 2 |
| Front Motor Speed | — | RPM |
| Installed Features (diagnostic) | — | count |

### Grid power and charging loss

The five grid and loss sensors work during AC charging on cars that report their mains power, with the **Battery details** and **Home Assistant** modules up to date on the Vehicle. Otherwise they stay *unknown*.

- **Grid Power** and **Charging Loss** return to 0 when the charge ends. They become *unknown* when a charge cannot be measured, for example DC charging.
- **Charge Energy From Grid** and **Charge Energy Into Battery** count the current charge, keep its total afterwards and start again with the next measured charge. Add **Charge Energy From Grid** to the Home Assistant Energy dashboard as an individual device to follow charging over time.
- While the Vehicle is off, updates arrive about every 5 minutes, also during a charge.

## Features not installed on the Vehicle

From BYD EV Pro 3.0 on, app features can be installed and removed on the car one by one. The car tells Home Assistant which features are installed:

- **Home Assistant removed from the car**: the car stops sending updates. All BYD EV Pro entities show as *unavailable*, and **Settings → Repairs** explains that Home Assistant is not installed on the Vehicle. Installing it again on the Vehicle in **Settings → Modules → Home Assistant** brings everything back with the next update.
- **Other features removed** (for example Telegram or Camera): vehicle readings keep working. The **Installed Features** diagnostic sensor lists what is not installed in its `not_installed` attribute.
- **Car off or out of coverage**: nothing changes. Entities keep their last-known values; they never turn unavailable just because the car is off.
- **Older app versions** do not report their features: everything works as before.

## License

MIT
