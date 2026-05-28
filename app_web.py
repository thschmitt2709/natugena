#!/usr/bin/env python3
"""
Health Buddy Thorsten × Natugena
Epigenetischer Empfehlungsbericht-Generator — Web-Interface

Lokal starten:
  python3 app_web.py

Hugging Face Spaces:
  Dieses Skript als app.py umbenennen (oder direkt hochladen).
"""

import os
import sys
import tempfile
from pathlib import Path

import gradio as gr

# Fonts und Logo liegen im selben Verzeichnis wie dieses Skript
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

LOGO_PATH = str(BASE_DIR / "natugena_logo.png") if (BASE_DIR / "natugena_logo.png").exists() else None


# ─────────────────────────────────────────────────────────────────────────────
# Kern-Funktion
# ─────────────────────────────────────────────────────────────────────────────

def generate_report(uploaded_file) -> tuple[str, str]:
    """
    Nimmt das hochgeladene YourEPI-PDF entgegen,
    parst es, generiert den Bericht und gibt (Status-Text, PDF-Pfad) zurück.
    Gradio 4.x: uploaded_file ist ein str (filepath).
    Gradio 3.x: uploaded_file ist ein File-Objekt mit .name.
    """
    if uploaded_file is None:
        return "Bitte zuerst eine PDF-Datei hochladen.", None

    # Kompatibel mit Gradio 3.x und 4.x
    if isinstance(uploaded_file, str):
        gentest_pdf_path = uploaded_file
    else:
        gentest_pdf_path = uploaded_file.name if hasattr(uploaded_file, "name") else str(uploaded_file)

    try:
        from pdf_parser import parse_genetic_test, build_recommendations
        from pdf_generator import render_report, build_key_findings

        # Parsen
        parsed = parse_genetic_test(gentest_pdf_path)
        client  = parsed.get("client_name", "Klient")
        pages   = parsed.get("raw_pages", 0)
        genos   = len(parsed.get("genotypes", {}))
        results_count = len(parsed.get("results", {}))

        # Empfehlungen aufbauen
        recs = build_recommendations(parsed)
        supps = len(recs.get("supplements", []))
        labs  = len(recs.get("lab_tests", {}))

        # Ausgabe-PDF in temporäres Verzeichnis (Sonderzeichen aus Dateinamen entfernen)
        import re
        safe_name = re.sub(r'[^\w\-]', '_', client)
        out_name = f"{safe_name}_Empfehlung.pdf"
        out_path = str(Path(tempfile.gettempdir()) / out_name)

        # PDF rendern
        render_report(recs, out_path, logo_path=LOGO_PATH)

        # Key findings für Status-Text
        findings = build_key_findings(parsed["results"], parsed["nutrients"])
        findings_text = "\n".join(f"  • {f}" for f in findings) if findings else "  (keine)"

        status = (
            f"Bericht erfolgreich erstellt!\n\n"
            f"Klient/in:          {client}\n"
            f"Seiten gelesen:     {pages}\n"
            f"Genotypen:          {genos}\n"
            f"GPS-Ergebnisse:     {results_count}\n"
            f"Supplements:        {supps}\n"
            f"Labor-Kategorien:   {labs}\n\n"
            f"Wichtigste Handlungsfelder:\n{findings_text}"
        )
        return status, out_path

    except Exception as e:
        import traceback
        return f"Fehler beim Erstellen des Berichts:\n\n{traceback.format_exc()}", None


# ─────────────────────────────────────────────────────────────────────────────
# Gradio Interface
# ─────────────────────────────────────────────────────────────────────────────

CSS = """
#title { text-align: center; margin-bottom: 8px; }
#subtitle { text-align: center; color: #666; margin-bottom: 24px; }
.generate-btn { background-color: #2d5a27 !important; color: white !important; }
"""

with gr.Blocks(css=CSS, title="Natugena Berichts-Generator") as demo:

    gr.Markdown("# Natugena Berichts-Generator", elem_id="title")
    gr.Markdown(
        "YourEPI-Gentest PDF hochladen → personalisierten Empfehlungsbericht erhalten",
        elem_id="subtitle"
    )

    with gr.Row():
        with gr.Column(scale=1):
            pdf_input = gr.File(
                label="YourEPI Gentest PDF",
                file_types=[".pdf"],
            )
            generate_btn = gr.Button(
                "Bericht erstellen",
                variant="primary",
                elem_classes=["generate-btn"],
            )

        with gr.Column(scale=1):
            status_box = gr.Textbox(
                label="Status & Zusammenfassung",
                lines=14,
                interactive=False,
                placeholder="Hier erscheinen die Ergebnisse nach der Verarbeitung...",
            )
            pdf_output = gr.File(
                label="Fertiger Bericht (PDF-Download)",
                interactive=False,
            )

    gr.Markdown(
        "---\n*Health Buddy Thorsten · in Kooperation mit Natugena · "
        "Alle Empfehlungen basieren auf dem YourEPI-Gentest*"
    )

    generate_btn.click(
        fn=generate_report,
        inputs=[pdf_input],
        outputs=[status_box, pdf_output],
    )


# ─────────────────────────────────────────────────────────────────────────────
# Start
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",     # 0.0.0.0 für HF Spaces; 127.0.0.1 für lokal
        server_port=7860,
        share=False,               # True = temporäre öffentliche URL via gradio.live
        show_error=True,
    )
