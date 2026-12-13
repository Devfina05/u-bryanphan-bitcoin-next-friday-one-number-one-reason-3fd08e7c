#!/usr/bin/env python3
"""Entry generator: one exact BTC USD number for Friday 18 Dec 2026 + one reason.

The prediction is anchored to a concrete, dated market event: Deribit's
weekly options expiry on that Friday. Large expiries tend to pull spot
toward the max-pain strike as dealers hedge/unwind, so the forecast sits
below max pain rather than exactly on it -- hedging flow drags price up
toward the pin, but spot rarely lands precisely on the strike.
"""

import os
import re
import sys
from pathlib import Path

# Forecast inputs, kept explicit so the reasoning is auditable.
FORECAST_USD = 49_850
FORECAST_DATE_LABEL = "Friday 18 Dec"
EXPIRY_NOTIONAL = "$1.44B"
MAX_PAIN_USD = 52_000
MIN_CHARS = 1
MAX_CHARS = 160


def build_entry() -> str:
    """Compose the single-line entry from the forecast inputs."""
    entry = (
        f"BTC ${FORECAST_USD:,} on {FORECAST_DATE_LABEL}: "
        f"Deribit's {EXPIRY_NOTIONAL} weekly expiry that day pins toward "
        f"${MAX_PAIN_USD:,} max pain, and dealer hedging drags spot up "
        f"but not all the way."
    )
    return entry


def validate(entry: str) -> list[str]:
    """Return a list of validation problems; empty means the entry is valid."""
    problems: list[str] = []
    if not (MIN_CHARS <= len(entry) <= MAX_CHARS):
        problems.append(f"length {len(entry)} outside {MIN_CHARS}-{MAX_CHARS}")
    if "\n" in entry or "\r" in entry:
        problems.append("entry must be a single line")
    if entry != entry.strip():
        problems.append("entry must not have leading/trailing whitespace")
    # Exactly one headline BTC price up front, in $NN,NNN form.
    if not re.match(r"^BTC \$\d{1,3}(,\d{3})* on ", entry):
        problems.append("entry must start with 'BTC $<number> on '")
    # The reason must name the dated catalyst, not be a bare number.
    if "expiry" not in entry or "max pain" not in entry:
        problems.append("entry must state the expiry/max-pain reason")
    # Forecast should sit below max pain (dragged up, not pinned exactly).
    if not (0 < FORECAST_USD < MAX_PAIN_USD):
        problems.append("forecast must be positive and below max pain")
    try:
        entry.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not valid UTF-8")
    return problems


def output_path() -> Path:
    """Resolve the output file, honouring MAKEFUN_OUTPUT_DIR if set."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    base = Path(out_dir) if out_dir else Path("/output")
    return base / "entry.txt"


def write_entry() -> Path:
    entry = build_entry()
    problems = validate(entry)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(entry + "\n", encoding="utf-8")
    return path


def verify() -> int:
    """Self-checks: rebuild the entry, validate it, and confirm determinism."""
    entry = build_entry()
    problems = validate(entry)
    if build_entry() != entry:
        problems.append("build_entry is not deterministic")
    if len(entry.splitlines()) != 1:
        problems.append("entry is not exactly one line")
    if f"${FORECAST_USD:,}" not in entry:
        problems.append("forecast price missing from entry")
    if problems:
        print("FAIL: " + "; ".join(problems))
        return 1
    print(f"entry ({len(entry)} chars): {entry}")
    print("PASS")
    return 0


def main(argv: list[str]) -> int:
    if "--verify" in argv:
        return verify()
    path = write_entry()
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
