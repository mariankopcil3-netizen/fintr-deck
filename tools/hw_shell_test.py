#!/usr/bin/env python3
"""Automatic timed hardware test for Fintr Deck (COM port, 115200).

No typing needed: the script prints which key/encoder to use and waits a few
seconds for each one, then prints a PASS/FAIL table.

Usage:
    python tools/hw_shell_test.py              # auto-detect ESP32 port
    python tools/hw_shell_test.py COM7         # explicit port
    python tools/hw_shell_test.py --check      # only connect + read firmware info

FintrDeck.exe must be CLOSED (it keeps the COM port open).
"""
import sys
import time

import serial
from serial.tools import list_ports

VID_PIDS = {(0x1A86, 0x55D4), (0x1A86, 0x7523), (0x10C4, 0xEA60),
            (0x303A, 0x1001), (0x0403, 0x6001)}

KEY_LAYOUT = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
KEY_TIMEOUT = 4.0
ROTATE_SECONDS = 7.0
SWITCH_TIMEOUT = 5.0


def pick_port(arg):
    if arg:
        return arg
    candidates = []
    for p in list_ports.comports():
        if (getattr(p, "vid", None), getattr(p, "pid", None)) in VID_PIDS:
            score = 2 if "CH9102" in (p.description or "").upper() else 1
            candidates.append((score, p.device, p.description))
    if not candidates:
        raise SystemExit("Zadny ESP32 serial port nenalezen. Pripoj desku nebo zadej port rucne.")
    candidates.sort(reverse=True)
    if len(candidates) > 1:
        print("Nalezeno vice portu:", ", ".join("%s (%s)" % (d, desc) for _, d, desc in candidates))
    return candidates[0][1]


def read_line(ser, timeout):
    end = time.time() + timeout
    buf = b""
    while time.time() < end:
        ch = ser.read(1)
        if not ch:
            continue
        if ch == b"\n":
            line = buf.decode("utf-8", "replace").strip()
            buf = b""
            if line:
                return line
            continue
        buf += ch
        if len(buf) > 400:
            buf = buf[-400:]
    return None


def drain(ser, seconds=0.25):
    end = time.time() + seconds
    chunks = []
    while time.time() < end:
        chunk = ser.read(256)
        if chunk:
            chunks.append(chunk)
    return b"".join(chunks).decode("utf-8", "replace")


def reset_board(ser):
    ser.dtr = False
    ser.rts = True
    time.sleep(0.15)
    ser.rts = False
    ser.dtr = False
    time.sleep(0.05)
    ser.reset_input_buffer()
    lines = []
    end = time.time() + 3.0
    while time.time() < end:
        line = read_line(ser, 0.2)
        if line:
            lines.append(line)
            if line.startswith("PROFILE:"):
                break
    return lines


def info(ser):
    ser.reset_input_buffer()
    ser.write(b"?\n")
    end = time.time() + 1.5
    while time.time() < end:
        line = read_line(ser, 0.2)
        if line and line.startswith("VER:"):
            return line
    return None


def main():
    args = sys.argv[1:]
    check_only = "--check" in args
    args = [a for a in args if not a.startswith("--")]
    port = pick_port(args[0] if args else None)
    print("Port:", port)

    try:
        ser = serial.Serial(port, 115200, timeout=0.05)
    except serial.SerialException as exc:
        print("CHYBA: nelze otevrit %s: %s" % (port, exc))
        print("Zavri FintrDeck.exe (drzi COM port) a spust test znovu.")
        return 1
    try:
        print("Resetuji desku...")
        for line in reset_board(ser):
            print("  ", line)
        ver = info(ser)
        print("Firmware:", ver or "NEODPOVEDA (!)")
        if not ver:
            print("CHYBA: ESP neodpovida na '?'. Zkontroluj firmware/port.")
            return 1
        ser.write(b"K\n")
        time.sleep(0.3)
        print("Matice (idle):", drain(ser, 0.4).strip().replace("\r", "").replace("\n", " | "))
        if check_only:
            return 0

        results = []
        print()
        print("=== TEST TLACITEK (12) ===")
        print("Vzdy se objevi vyzva - stiskni danou klavesu behem %d s." % int(KEY_TIMEOUT))
        for idx, label in enumerate(KEY_LAYOUT, 1):
            ser.reset_input_buffer()
            print("\n[%02d/12] STISKNI KLAVESU '%s' (mas %d s)..." % (idx, label, int(KEY_TIMEOUT)))
            received = []
            end = time.time() + KEY_TIMEOUT
            while time.time() < end:
                line = read_line(ser, max(0.05, end - time.time()))
                if line and line.startswith("KEY:"):
                    got = line.split(":", 1)[1].strip()
                    received.append(got)
                    break
            if not received:
                print("   FAIL: zadny KEY event")
                results.append(("key %s" % label, False, "zadny event"))
            else:
                got = received[0]
                ok = got == label
                print("   %s: KEY:%s" % ("PASS" if ok else "JINY ZNAK", got))
                results.append(("key %s" % label, ok, "dostal KEY:%s" % got))
            drain(ser, 0.45)

        print()
        print("=== TEST ENKODERU ===")
        ser.write(b"E\n")
        time.sleep(0.15)
        drain(ser, 0.2)

        def test_encoder(prefix, sw_prefix, label):
            # rotation
            drain(ser, 0.2)
            print("\n[%s] OTACEJ ENKODEREM %s (%d s)..." % (prefix, label, int(ROTATE_SECONDS)))
            changes = 0
            raw_seen = 0
            pos = None
            end = time.time() + ROTATE_SECONDS
            while time.time() < end:
                line = read_line(ser, max(0.05, end - time.time()))
                if not line:
                    continue
                if line.startswith("RAW "):
                    raw_seen += 1
                    continue
                if line.startswith(prefix + ":"):
                    try:
                        new_pos = int(line.split(":", 1)[1])
                    except ValueError:
                        continue
                    if pos is None:
                        pos = new_pos
                    elif new_pos != pos:
                        changes += abs(new_pos - pos)
                        pos = new_pos
                        print("   %s" % line)
            rot_ok = changes >= 2
            print("   %s rotace: %s (zmena %d, RAW prechodu %d)" % (
                prefix, "PASS" if rot_ok else "FAIL", changes, raw_seen))
            results.append(("%s rotace" % prefix, rot_ok, "changes=%d raw=%d" % (changes, raw_seen)))

            # switch
            drain(ser, 0.2)
            print("[%s] STISKNI TLACITKO ENKODERU %s (mas %d s)..." % (prefix, label, int(SWITCH_TIMEOUT)))
            ok = False
            end = time.time() + SWITCH_TIMEOUT
            while time.time() < end:
                line = read_line(ser, max(0.05, end - time.time()))
                if line and line.startswith(sw_prefix):
                    ok = True
                    break
            print("   %s tlacitko: %s" % (prefix, "PASS" if ok else "FAIL"))
            results.append(("%s tlacitko" % prefix, ok, ""))
            drain(ser, 0.3)

        test_encoder("ENC1", "ENC1_SW:", "E1 (CLK=32 DT=33 SW=25)")
        test_encoder("ENC2", "ENC2_SW:", "E2 (CLK=26 DT=27 SW=14)")
        ser.write(b"E\n")
        time.sleep(0.1)

        print()
        print("=== VYSLEDEK ===")
        passed = 0
        for name, ok, note in results:
            print("%-12s %s  %s" % (name, "PASS" if ok else "FAIL", note))
            passed += 1 if ok else 0
        print("Celkem: %d/%d PASS" % (passed, len(results)))
        return 0 if passed == len(results) else 2
    finally:
        try:
            ser.write(b"E\n")
        except Exception:
            pass
        ser.close()


if __name__ == "__main__":
    sys.exit(main())
