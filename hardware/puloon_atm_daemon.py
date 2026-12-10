#!/usr/bin/env python3
"""
Nouns Money Physical ATM Daemon (Raspberry Pi 5 <-> Puloon LCDM-1000/2000 + Epson TM-T20III)
============================================================================================
Drives a real physical Main Street Nouns Money ATM directly from our browser kiosk (`atm.html`)!

Hardware Wiring:
  1. Puloon LCDM-1000 (1-cassette) or LCDM-2000 (2-cassette) Bill Dispenser:
     - Power: MeanWell LRS-120-24 (+24V DC motor rail, GND) + +12V logic (or internal 24V->12V per rev).
     - Data: FTDI USB-to-RS232 (/dev/ttyUSB0) at 9600 baud, 8 data bits, EVEN parity, 1 stop bit (9600 8E1).
     - Paper Loaded: 156.0 x 66.3 mm (6.14" x 2.61") grain-long 32 lb. 100% Cotton or 95 gsm Yupo synthetic
       (0.10-0.12 mm caliper — dead-center inside LCDM's 62-78 x 100-162 x 0.06-0.16 mm spec!).
  2. Epson TM-T20III 80mm USB Auto-Cut Thermal Receipt Printer (/dev/usb/lp0 or pyusb ESC/POS).
  3. Waveshare 10.1" Capacitive Touchscreen running Chromium in kiosk mode:
     `chromium-browser --kiosk "http://127.0.0.1:8787/atm"`

Puloon LCDM RS-232 Frame Protocol (9600 8E1):
  Host -> Dispenser: [EOT=0x04] [ID=0x30] [STX=0x02] [CMD] [DATA...] [ETX=0x03] [BCC]
  where BCC = XOR of all bytes from EOT through ETX inclusive!
  - Purge / Reset Rollers : CMD = 0x44 ('D')
  - Status Check          : CMD = 0x46 ('F')
  - Dispense Upper (1-cas): CMD = 0x45 ('E'), DATA = ASCII 2-digit count e.g. b'01' (0x30, 0x31)
  - Dispense Dual (2-cas) : CMD = 0x56 ('V'), DATA = [upper_tens, upper_ones, lower_tens, lower_ones]
  Dispenser -> Host: ACK (0x06) -> executes -> response frame -> Host replies ACK (0x06).
"""
import argparse
import datetime
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

EOT = 0x04
SOH = 0x01
STX = 0x02
ETX = 0x03
ACK = 0x06
NAK = 0x15
LCDM_ID = 0x30  # Default Puloon unit ID '0'


def build_puloon_frame(cmd_byte: int, data_bytes: bytes = b"") -> bytes:
    body = bytes([EOT, LCDM_ID, STX, cmd_byte]) + data_bytes + bytes([ETX])
    bcc = 0
    for b in body:
        bcc ^= b
    return body + bytes([bcc])


class PuloonDispenser:
    def __init__(self, port="/dev/ttyUSB0", dry_run=False):
        self.port = port
        self.dry_run = dry_run or not os.path.exists(port)
        self.ser = None
        if not self.dry_run:
            import serial  # pip install pyserial
            self.ser = serial.Serial(
                port=self.port,
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_EVEN,
                stopbits=serial.STOPBITS_ONE,
                timeout=8.0,
            )

    def send_command(self, cmd_byte: int, data_bytes: bytes = b"") -> dict:
        frame = build_puloon_frame(cmd_byte, data_bytes)
        hex_str = frame.hex(" ").upper()
        if self.dry_run:
            return {"ok": True, "mode": "dry-run-simulation", "tx_hex": hex_str}

        self.ser.reset_input_buffer()
        self.ser.write(frame)
        ack = self.ser.read(1)
        if ack != bytes([ACK]):
            return {"ok": False, "error": f"Expected ACK (0x06), got {ack.hex()}", "tx_hex": hex_str}

        # Read response until ETX + BCC
        buf = bytearray()
        while True:
            ch = self.ser.read(1)
            if not ch:
                break
            buf.extend(ch)
            if ch[0] == ETX:
                buf.extend(self.ser.read(1))  # BCC byte
                break
        self.ser.write(bytes([ACK]))
        return {"ok": True, "mode": "hardware-rs232", "tx_hex": hex_str, "rx_hex": bytes(buf).hex(" ").upper()}

    def purge(self) -> dict:
        return self.send_command(0x44)

    def status(self) -> dict:
        return self.send_command(0x46)

    def dispense(self, cassette: int = 1, count: int = 1, dual_model: bool = False) -> dict:
        count = max(1, min(20, int(count)))
        if not dual_model:
            return self.send_command(0x45, f"{count:02d}".encode("ascii"))
        upper = count if cassette == 1 else 0
        lower = count if cassette == 2 else 0
        return self.send_command(0x56, f"{upper:02d}{lower:02d}".encode("ascii"))


def format_escpos_receipt(payload: dict) -> bytes:
    """Formats an 80mm Epson TM-T20III ESC/POS thermal receipt with clean auto-cut."""
    ESC = b"\x1b"
    GS = b"\x1d"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        ESC + b"@",                  # Initialize printer
        ESC + b"a\x01",              # Center align
        ESC + b"E\x01",              # Bold ON
        b"NOUNS MONEY MAIN ST. ATM\n",
        ESC + b"E\x00",              # Bold OFF
        b"EL SEGUNDO, CA  *  @NOUNSMONEYXYZ\n",
        b"------------------------------------------\n",
        ESC + b"a\x00",              # Left align
        f"DATE   : {now}\n".encode("ascii", "replace"),
        f"NOTE   : {payload.get('title', 'Nouns Money Note')}\n".encode("ascii", "replace"),
        f"BACK   : {payload.get('back', 'Sanctuary Reverse')}\n".encode("ascii", "replace"),
        f"FOR    : {payload.get('recipient', 'BEARER')}\n".encode("ascii", "replace"),
        f"MEMO   : {payload.get('memo', 'Main St')}\n".encode("ascii", "replace"),
        f"SERIAL : {payload.get('serial', 'NM-ATM-0001')}\n".encode("ascii", "replace"),
        f"TEZOS  : {payload.get('tezos_contract', 'FA2 NMONEY')}\n".encode("ascii", "replace"),
        b"------------------------------------------\n",
        ESC + b"a\x01",
        b"NOT LEGAL TENDER. JUST TENDER.\n",
        b"A note is finished when someone\nnames who it's for.\n\n\n\n",
        GS + b"V\x00",               # Full guillotine auto-cut!
    ]
    return b"".join(lines)


def print_thermal_receipt(payload: dict, device="/dev/usb/lp0") -> dict:
    raw = format_escpos_receipt(payload)
    if os.path.exists(device):
        with open(device, "wb") as f:
            f.write(raw)
        return {"printed": True, "device": device, "bytes": len(raw)}
    return {"printed": False, "mode": "dry-run-escpos", "bytes": len(raw)}


def run_server(host="127.0.0.1", port=8787, serial_port="/dev/ttyUSB0", dual=True):
    dispenser = PuloonDispenser(port=serial_port)

    class Handler(BaseHTTPRequestHandler):
        def _cors(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_GET(self):
            if self.path == "/health":
                st = dispenser.status()
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"service": "nouns-money-puloon-atm", "dispenser": st}).encode())
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            if self.path == "/dispense":
                ln = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(ln) or b"{}")
                cas = int(body.get("cassette", 1))
                qty = int(body.get("quantity", 1))
                disp_res = dispenser.dispense(cassette=cas, count=qty, dual_model=dual)
                rcpt_res = print_thermal_receipt(body)
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"ok": True, "puloon": disp_res, "epson_tmt20": rcpt_res}).encode())
                return
            self.send_response(404)
            self.end_headers()

    print(f"[Nouns Money Physical ATM Daemon] Listening on http://{host}:{port} (serial={serial_port}, dry_run={dispenser.dry_run})")
    HTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--serial", default="/dev/ttyUSB0")
    ap.add_argument("--single-cassette", action="store_true")
    ap.add_argument("--test-frame", action="store_true", help="Print sample Puloon RS-232 hex packets & exit")
    args = ap.parse_args()
    if args.test_frame:
        print("LCDM-1000 Dispense 1 note :", build_puloon_frame(0x45, b"01").hex(" ").upper())
        print("LCDM-2000 Upper 1, Lower 0:", build_puloon_frame(0x56, b"0100").hex(" ").upper())
        print("LCDM Status Check (0x46)  :", build_puloon_frame(0x46).hex(" ").upper())
    else:
        run_server(args.host, args.port, args.serial, dual=not args.single_cassette)
