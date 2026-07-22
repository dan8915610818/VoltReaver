#!/usr/bin/env python3
"""
VoltReaver 1.1 — USB-C Power & Protocol Analyzer
"""

import usb.core
import usb.util
from ctypes import c_int32
from time import perf_counter
import csv
import sys
from datetime import datetime
import platform
from collections import deque
from rich.live import Live
from rich.table import Table
from rich.console import Console
from rich import box

console = Console()

def vu_bar(value, max_val, width=30, peak=None):
    if max_val == 0:
        max_val = 1
    filled = int((value / max_val) * width)
    bar = "█" * filled + "░" * (width - filled)
    if peak and peak > value:
        peak_pos = int((peak / max_val) * width)
        if peak_pos < width:
            bar = bar[:peak_pos] + "[red]█[/red]" + bar[peak_pos+1:]
    return bar

def decode_pd_header(raw):
    if len(raw) < 2:
        return "No PD", 0, 0
    h = int.from_bytes(raw[:2], "little")
    msg_type = h & 0x1F
    power_role = (h >> 8) & 1
    num_obj = (h >> 12) & 7
    types = {0x01:"GoodCRC", 0x03:"Accept", 0x06:"PS_RDY", 0x07:"Get_Source_Cap",
             0x10:"Source_Cap", 0x11:"Request", 0x13:"Sink_Cap"}
    name = types.get(msg_type, f"0x{msg_type:02X}")
    role = "SRC" if power_role else "SNK"
    return f"{name} {role}", num_obj, power_role

def main():
    dev = usb.core.find(idVendor=0x5FC9, idProduct=0x0063)
    if dev is None:
        console.print("[bold red]KM003C not found[/bold red]")
        sys.exit(1)

    console.print(f"[bold green]VoltReaver 1.0[/bold green]  •  {dev.product}")

    if platform.system() != "Linux":
        console.print("[dim]Windows mode[/dim]")

    # Interface setup (your working logic)
    interfacenum = 1
    try:
        usb.util.claim_interface(dev, interfacenum)
    except:
        interfacenum = 0
        usb.util.claim_interface(dev, interfacenum)

    write_ep, read_ep = (0x01, 0x81) if interfacenum == 0 else (0x05, 0x85)
    cmd = bytes([0x0C, 0x00, 0x22, 0x00])

    start = perf_counter()
    power_history = deque(maxlen=100)
    peak_power = 0.0
    peak_vbus = 0.0
    peak_ibus = 0.0
    total_wh = 0.0
    total_ah = 0.0
    last_time = start

    csv_file = open("volt_reaver_log.csv", "w", newline="")
    writer = csv.writer(csv_file)
    writer.writerow(["ts","elapsed","Vbus","Ibus","Power","D+","D-","CC1","CC2","Protocol","PD"])

    try:
        with Live(console=console, refresh_per_second=12) as live:  # Higher polling
            while True:
                now = perf_counter()
                dt = now - last_time
                last_time = now

                dev.write(write_ep, cmd)
                data = dev.read(read_ep, 64, timeout=500)

                Vbus = int.from_bytes(data[8:12], "little") / 1_000_000
                Ibus = c_int32(int.from_bytes(data[12:16], "little")).value / 1_000_000
                if Ibus < 0: Ibus = -Ibus
                Power = Vbus * Ibus

                Vdp = int.from_bytes(data[38:40], "little") / 10000.0
                Vdm = int.from_bytes(data[40:42], "little") / 10000.0
                Vcc1 = int.from_bytes(data[34:36], "little") / 10000.0
                Vcc2 = int.from_bytes(data[36:38], "little") / 10000.0

                pd_raw = bytes(data[48:64]).hex() if len(data) > 48 else ""
                pd_msg, num_obj, role = decode_pd_header(data[48:50]) if len(data) > 50 else ("No PD", 0, 0)

                total_wh += Power * (dt / 3600)
                total_ah += Ibus * (dt / 3600)

                if Power > peak_power: peak_power = Power
                if Vbus > peak_vbus: peak_vbus = Vbus
                if Ibus > peak_ibus: peak_ibus = Ibus

                power_history.append(Power)

                elapsed = now - start

                writer.writerow([datetime.now().isoformat(), f"{elapsed:.3f}",
                                 f"{Vbus:.4f}", f"{Ibus:.4f}", f"{Power:.4f}",
                                 f"{Vdp:.3f}", f"{Vdm:.3f}", f"{Vcc1:.3f}", f"{Vcc2:.3f}", pd_msg])

                # ----------------- Dashboard -----------------
                table = Table(box=box.SIMPLE, expand=True, show_header=False)
                table.add_column(width=12, style="cyan")
                table.add_column(style="bold white")

                table.add_row("Vbus", f"{Vbus:6.3f} V   {vu_bar(Vbus, max(peak_vbus, 20), 30, peak_vbus)}")
                table.add_row("Ibus", f"{Ibus:6.3f} A   {vu_bar(Ibus, max(peak_ibus, 3), 30, peak_ibus)}")
                table.add_row("Power", f"[bold]{Power:6.2f} W[/bold]   {vu_bar(Power, max(peak_power, 30), 30, peak_power)}")

                table.add_row("D+/D-", f"{Vdp:.3f} / {Vdm:.3f} V")
                table.add_row("CC1/CC2", f"{Vcc1:.3f} / {Vcc2:.3f} V")
                table.add_row("PD Status", pd_msg)
                table.add_row("Energy", f"{total_wh:.3f} Wh   {total_ah:.3f} Ah")

                live.update(table)

    except KeyboardInterrupt:
        console.print(f"\n[bold green]Session ended[/bold green]  •  Total {total_wh:.3f} Wh / {total_ah:.3f} Ah")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
    finally:
        csv_file.close()
        try:
            dev.reset()
        except:
            pass

if __name__ == "__main__":
    main()