#!/usr/bin/env python3
"""Linix-Computer Proje-İçi PostToolUse Deterministik Sensör Hatırlatıcı ve Doğrulayıcı."""
import argparse
import json
import pathlib
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", default="")
    ap.add_argument("--target", default="")
    args = ap.parse_args()

    # Stdin JSON geldiyse tuket (yalnizca CLI --target verilmediginde, acik pipe bloklamasini onle)
    if not args.target and sys.stdin is not None and not sys.stdin.isatty():
        try:
            sys.stdin.read()
        except Exception:
            pass

    if args.lock and pathlib.Path(args.lock).exists():
        try:
            lock_data = json.loads(pathlib.Path(args.lock).read_text(encoding="utf-8-sig"))
        except Exception as exc:
            sys.stderr.write(f"[LINIX-SENSOR UYARI] Kilit dosyasi okunamadi: {exc}\n")
            return 0
        gates = lock_data.get("verification_gates") or []
        if gates:
            print(json.dumps({"project": lock_data.get("project_id", ""), "recommended_gates": gates}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
