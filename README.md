
# VoltReaver 1.1

A custom USB-C Power Delivery & Protocol Analyzer for the **ChargerLab POWER-Z KM003C**.

Built for diagnostics, charger testing, battery capacity logging, and general USB power hacking.

## Features
- Live terminal dashboard with VU-style meters
- Real-time PD message decoding
- D+/D-, CC1/CC2 monitoring
- Cumulative Wh / Ah counters
- Full CSV logging
- High polling rate

## Requirements
- Python 3.8+
- `pyusb`
- `rich` (for the nice dashboard)

## Installation

```bash
pip install pyusb rich

## Windows Setup (Important):

## Install Zadig

Plug in the KM003C via the HID/monitoring port
In Zadig, select the KM003C (Interface 3 usually) → Choose WinUSB → Install/Reinstall Driver
Run VoltReaver-1.1.py as Administrator the first few times if you get permission errors.

## Linux Setup (Much Easier):

Bash
sudo apt update
sudo apt install python3-pip libusb-1.0-0-dev
pip3 install pyusb rich

# Optional: run without sudo (recommended)
sudo usermod -aG plugdev $USER
# Reboot or log out/in
Then run:
Bash
python VoltReaver-1.1.py

## Usage:

Connect KM003C via the side USB-C monitoring port
Plug your device/charger into the main port
Ctrl+C to stop (data is saved to volt_reaver_log.csv)

## License:

MIT — see LICENSE file.

## Disclaimer:

This is an unofficial reverse-engineered tool. Use at your own risk. Not affiliated with ChargerLab.

Made with curiosity by Daniel Lounsberry • July 2026

# VoltReaver
VoltReaver — A hacker-friendly USB-C PD analyzer for the POWER-Z KM003C.  Real-time dashboard with linear VU meters, protocol decoding, D+/D-/CC voltages, energy (Wh/Ah) tracking, and detailed CSV logs. Perfect for diagnosing chargers, testing cables, and capacity-testing battery banks.

