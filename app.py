#!/usr/bin/env python3
"""
Health Buddy Thorsten × Natugena
Epigenetischer Empfehlungsbericht-Generator

Verwendung:
  python3 app.py <gentest.pdf> [--logo natugena_logo.png] [--out empfehlung.pdf]

Beispiel:
  python3 app.py "YourEpi _ Epigenes Beispiel.pdf" --out barbara_empfehlung.pdf
"""

import sys
import os
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Generiert epigenetischen Empfehlungsbericht aus YourEpi-Gentest PDF"
    )
    parser.add_argument("gentest_pdf", help="Pfad zum YourEpi Gentest PDF")
    parser.add_argument(
        "--logo", default=None,
        help="Pfad zur Natugena-Logo-Datei (PNG oder JPG)"
    )
    parser.add_argument(
        "--out", default=None,
        help="Ausgabe-Pfad für den PDF-Bericht (Standard: <name>_empfehlung.pdf)"
    )
    args = parser.parse_args()

    # Validate input
    if not os.path.exists(args.gentest_pdf):
        print(f"✗ Datei nicht gefunden: {args.gentest_pdf}")
        sys.exit(1)

    # Set output path
    if args.out:
        output_path = args.out
    else:
        stem = Path(args.gentest_pdf).stem.replace(" ", "_").lower()
        output_path = str(Path(args.gentest_pdf).parent / f"{stem}_empfehlung.pdf")

    # Find logo (auto-detect in same directory)
    logo_path = args.logo
    if not logo_path:
        script_dir = Path(__file__).parent
        for candidate in ["natugena_logo.png", "natugena_logo.jpg",
                          "natugena.png", "natugena.jpg", "logo.png"]:
            p = script_dir / candidate
            if p.exists():
                logo_path = str(p)
                break

    print(f"\n{'='*60}")
    print(f"  Health Buddy Thorsten × Natugena")
    print(f"  Epigenetischer Empfehlungsbericht-Generator")
    print(f"{'='*60}")
    print(f"\n→ Lese Gentest: {args.gentest_pdf}")

    # Import after path validation
    from pdf_parser import parse_genetic_test, build_recommendations
    from pdf_generator import render_report

    # Parse
    parsed = parse_genetic_test(args.gentest_pdf)
    print(f"✓ Klient: {parsed['client_name']}")
    print(f"✓ Seiten gelesen: {parsed['raw_pages']}")
    print(f"✓ Genotypen gefunden: {len(parsed['genotypes'])}")
    print(f"✓ GPS-Ergebnisse: {len(parsed['results'])}")

    # Build recommendations
    recs = build_recommendations(parsed)
    print(f"✓ Supplement-Empfehlungen: {len(recs['supplements'])}")
    print(f"✓ Labor-Kategorien: {len(recs['lab_tests'])}")

    if logo_path:
        print(f"✓ Logo gefunden: {logo_path}")
    else:
        print(f"  (kein Logo gefunden — Textlogo wird verwendet)")

    print(f"\n→ Generiere PDF-Bericht...")

    # Render
    out = render_report(recs, output_path, logo_path=logo_path)

    print(f"\n{'='*60}")
    print(f"  ✓ BERICHT FERTIG: {out}")
    print(f"{'='*60}\n")

    # Show key findings summary
    from pdf_generator import build_key_findings
    findings = build_key_findings(parsed["results"], parsed["nutrients"])
    if findings:
        print("Wichtigste Handlungsfelder:")
        for f in findings:
            print(f"  • {f}")
    print()


if __name__ == "__main__":
    main()
