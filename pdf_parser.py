"""
Parser for YourEpi DNA-Analysis PDFs.
Extracts GPS scores, genotypes and section results.
"""

import re
import pdfplumber


# ─────────────────────────────────────────────────────────
# GPS result labels → internal keys
# ─────────────────────────────────────────────────────────

RESULT_MAP = {
    # ── Nutrition ──
    "gute kontrolle": ("sattigung_hunger", "Gute Kontrolle"),
    "schlechte kontrolle": ("sattigung_hunger", "Schlechte Kontrolle"),

    "geringes risiko": {  # context-dependent — handled below
        "milchprodukte": ("milchprodukte", "Geringes Risiko"),
    },
    "vermindertes risiko": ("glutensensitivitaet", "Vermindertes Risiko"),
    "erhöhtes risiko": ("getreidesensitivitaet", "Erhöhtes Risiko"),
    "normale sensitivität": ("histamin", "Normale Sensitivität"),

    "apo-ε3/ε3": ("apoe", "Apo-ε3/ε3"),
    "apo-ε3/ε4": ("apoe", "Apo-ε3/ε4"),
    "apo-ε4/ε4": ("apoe", "Apo-ε4/ε4"),

    "normale reaktion": ("gesaettigte_fette", "Normale Reaktion"),
    "gute reaktion": ("eufs", "Gute Reaktion"),
    "geringeres entzündungsrisiko": ("mufs", "Geringeres Entzündungsrisiko"),
    "höheres entzündungsrisiko": ("mufs", "Höheres Entzündungsrisiko"),

    "normaler bedarf": None,  # generic — handled by section context
    "erhöhter bedarf": None,
    "verminderter bedarf": None,

    "ungünstige reaktion": ("kohlenhydrate", "Ungünstige Reaktion"),
    "sensitiver": ("insulin", "Sensitiver Insulinstoffwechsel"),
    "geringerer proteinbedarf": ("protein", "Geringerer Bedarf"),
    # ── Lifestyle ──
    "hoher stoffwechsel": ("stoffwechsel", "Hoher Stoffwechsel"),
    "langsamer stoffwechsel": ("stoffwechsel", "Langsamer Stoffwechsel"),
    "schneller koffeinstoffwechsel": ("koffein", "Schneller Stoffwechsel"),
    "langsamer koffeinstoffwechsel": ("koffein", "Langsamer Stoffwechsel"),
    "abendtyp": ("chronotyp", "Abendtyp"),
    "morgentyp": ("chronotyp", "Morgentyp"),
    "kürzere schlafdauer": ("schlafdauer", "Kürzere Schlafdauer"),
    "längere schlafdauer": ("schlafdauer", "Längere Schlafdauer"),
    "geringe schlafqualität": ("schlafqualitaet", "Geringe Schlafqualität"),
    "gute schlafqualität": ("schlafqualitaet", "Gute Schlafqualität"),

    # ── Detox ──
    "übermethylierer": ("methylierung", "Übermethylierer"),
    "untermethylierer": ("methylierung", "Untermethylierer"),
    "normale entgiftungseffizienz": ("phase1_detox", "Normale Effizienz"),
    "normale acetylierung": ("acetylierung", "Normale Acetylierung"),
    "normales glutathionprofil": ("glutathion", "Normales Profil"),
    "höhere mitochondrieneffizienz": ("mitochondrien", "Höhere Effizienz"),
    "hohe sensitivität": ("umweltgifte", "Hohe Sensitivität"),
    "effiziente verarbeitung von schwermetallen": ("schwermetalle", "Effiziente Verarbeitung"),

    # ── Hormones ──
    "normale schilddrüsenfunktion": ("schilddruese", "Normale Funktion"),
    "geringere produktion": ("cortisol", "Geringere Produktion"),
    "geschützter östrogenstoffwechsel": ("oestrogen", "Geschützter Stoffwechsel"),
    "normaler testosteronspiegel": ("testosteron", "Normaler Spiegel"),

    # ── Athletics ──
    "optimales vo2max-potenzial": ("vo2max", "Optimales Potenzial"),
    "normale muskelkraft": ("kraft", "Normale Muskelkraft"),
    "normales potenzial": ("hypertrophie", "Normales Potenzial"),
    "normale veranlagung": ("ausdauer", "Normale Veranlagung"),
    "höhere veranlagung für schnellkraft": ("schnellkraft", "Höhere Schnellkraft-Veranlagung"),
    "normale erholung": ("erholung", "Normale Erholung"),
}

# Section-specific nutrient results
NUTRIENT_SECTIONS = {
    "vitamin b1": "vitamin_b1",
    "vitamin b4": "vitamin_b4",
    "vitamin b6": "vitamin_b6",
    "vitamin b9": "vitamin_b9",
    "vitamin b12": "vitamin_b12",
    "vitamin c": "vitamin_c",
    "vitamin a": "vitamin_a",
    "vitamin e": "vitamin_e",
    "vitamin d": "vitamin_d",
    "vitamin k": "vitamin_k",
    "selen": "selen",
    "magnesium": "magnesium",
    "kupfer": "kupfer",
    "zink": "zink",
    "eisen": "eisen",
    "stickstoffmonoxid": "stickstoffmonoxid",
    "natrium": "natrium",
}

NUTRIENT_RESULT_WORDS = {
    "erhöhter bedarf": "erhoehter_bedarf",
    "verminderter bedarf": "verminderter_bedarf",
    "normaler bedarf": "normaler_bedarf",
    "weniger effiziente umwandlung": "verminderte_umwandlung",
    "höherer spiegel": "hoeherer_spiegel",
    "erhöhter spiegel": "hoeherer_spiegel",
}


def extract_text(pdf_path: str) -> list[str]:
    """Return list of page texts from the PDF."""
    with pdfplumber.open(pdf_path) as pdf:
        return [p.extract_text() or "" for p in pdf.pages]


def clean(text: str) -> str:
    """Remove font encoding artifacts and normalise whitespace."""
    # Remove (cid:NN) sequences
    text = re.sub(r'\(cid:\d+\)', '', text)
    # Normalise whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()


def parse_genetic_test(pdf_path: str) -> dict:
    """
    Parse a YourEpi PDF and return a structured dict with:
      - client_name
      - results: { section_key: { result, label } }
      - nutrients: { nutrient_key: result_key }
      - genotypes: list of { gene, snp, wildtype, variant, genotype }
    """
    pages = extract_text(pdf_path)

    result = {
        "client_name": "Kunde/Kundin",
        "results": {},
        "nutrients": {},
        "genotypes": [],
        "raw_pages": len(pages),
    }

    # Extract client name — search first 5 pages (page 0 may be an image-only cover)
    for i in range(min(5, len(pages))):
        page_text = pages[i]
        name_match = re.search(r'Liebe\(r\)\s+([^\n]+)', page_text)
        if not name_match:
            name_match = re.search(r'Liebe[rs]?\s+([A-ZÄÖÜ][a-zäöüß]+)', page_text)
        if name_match:
            result["client_name"] = name_match.group(1).strip()
            break

    full_text = "\n".join(pages)
    full_lower = clean(full_text).lower()

    # ── Per-page GPS result extraction ──
    # Each section detail page contains: [section header]\n...[GPS result label]\n
    # GPS result labels appear as standalone lines after the description text.
    # We parse each page to extract the GPS result for its section.

    PAGE_SECTION_MAP = [
        # (keyword in page text, result_key, [possible result labels])
        ("getreidesensitivität", "getreidesensitivitaet",
         ["Erhöhtes Risiko", "Geringes Risiko", "Vermindertes Risiko"]),
        ("schlafstörungen", "schlafqualitaet",
         ["Geringe Schlafqualität", "Gute Schlafqualität"]),
        ("milchprodukte", "milchprodukte",
         ["Geringes Risiko", "Erhöhtes Risiko", "Vermindertes Risiko"]),
        ("glutensensitivität", "glutensensitivitaet",
         ["Vermindertes Risiko", "Erhöhtes Risiko", "Geringes Risiko"]),
        ("histamin", "histamin",
         ["Normale Sensitivität", "Erhöhte Sensitivität"]),
        ("schlafdauer", "schlafdauer",
         ["Kürzere Schlafdauer", "Längere Schlafdauer", "Normale Schlafdauer"]),
        ("chronotypen", "chronotyp",
         ["Abendtyp", "Morgentyp"]),
        ("stoffwechsel", "stoffwechsel",
         ["Hoher Stoffwechsel", "Langsamer Stoffwechsel", "Normaler Stoffwechsel"]),
        ("methylierung", "methylierung",
         ["Übermethylierer", "Untermethylierer", "Normale Methylierung"]),
        ("glutathion", "glutathion",
         ["Normales Glutathionprofil", "Normales Profil", "Vermindertes Profil"]),
        ("mitochondrien", "mitochondrien",
         ["Höhere Mitochondrieneffizienz", "Höhere Effizienz", "Normale Effizienz"]),
        ("umweltgifte", "umweltgifte",
         ["Hohe Sensitivität", "Normale Sensitivität", "Niedrige Sensitivität"]),
        ("schwermetalle", "schwermetalle",
         ["Effiziente Verarbeitung von Schwermetallen", "Effiziente Verarbeitung",
          "Eingeschränkte Verarbeitung"]),
        ("phase-1-detox", "phase1_detox",
         ["Normale Entgiftungseffizienz", "Normale Effizienz",
          "Verringerte Entgiftungseffizienz"]),
        ("acetylierung", "acetylierung",
         ["Normale Acetylierung", "Schnelle Acetylierung", "Langsame Acetylierung"]),
        ("schilddrüsenhormon", "schilddruese",
         ["Normale Schilddrüsenfunktion", "Normale Funktion",
          "Eingeschränkte Schilddrüsenfunktion"]),
        ("cortisol", "cortisol",
         ["Geringere Produktion", "Normale Produktion", "Erhöhte Produktion"]),
        ("östrogen", "oestrogen",
         ["Geschützter Östrogenstoffwechsel", "Geschützter Stoffwechsel",
          "Ungünstiger Stoffwechsel"]),
        ("testosteron", "testosteron",
         ["Normaler Testosteronspiegel", "Normaler Spiegel",
          "Niedriger Testosteronspiegel"]),
    ]

    for page_text in pages:
        page_lower = clean(page_text).lower()
        for (keyword, result_key, possible_results) in PAGE_SECTION_MAP:
            if keyword.lower() in page_lower:
                # Look for GPS result label within this page
                for label in possible_results:
                    if label.lower() in page_lower:
                        # Prefer labels that appear after "Genomic Potential Score" or "Ergebnis"
                        if "genomic potential score" in page_lower or "ergebnis" in page_lower:
                            _set_result(result, result_key, label)
                            break
                        # Fallback: accept any match on this page
                        _set_result(result, result_key, label)
                        break

    # ── Normalise some multi-word results ──
    if result["results"].get("glutathion") == "Normales Glutathionprofil":
        result["results"]["glutathion"] = "Normales Profil"
    if result["results"].get("mitochondrien") == "Höhere Mitochondrieneffizienz":
        result["results"]["mitochondrien"] = "Höhere Effizienz"
    if result["results"].get("schwermetalle") == "Effiziente Verarbeitung von Schwermetallen":
        result["results"]["schwermetalle"] = "Effiziente Verarbeitung"
    if result["results"].get("schilddruese") == "Normale Schilddrüsenfunktion":
        result["results"]["schilddruese"] = "Normale Funktion"
    if result["results"].get("oestrogen") == "Geschützter Östrogenstoffwechsel":
        result["results"]["oestrogen"] = "Geschützter Stoffwechsel"
    if result["results"].get("testosteron") == "Normaler Testosteronspiegel":
        result["results"]["testosteron"] = "Normaler Spiegel"

    # ── Global pattern matches (overview pages — reliable for these) ──
    global_patterns = [
        (r'wahrnehmung von sättigung.*?gute kontrolle', "sattigung_hunger", "Gute Kontrolle"),
        (r'wahrnehmung von sättigung.*?schlechte kontrolle', "sattigung_hunger", "Schlechte Kontrolle"),
        (r'(apo-ε[34]/ε[34])', "apoe", None),  # captures group 1
        (r'ungünstige reaktion auf kohlenhydrate|kohlenhydrate.*?ungünstige reaktion',
         "kohlenhydrate", "Ungünstige Reaktion"),
    ]

    for pattern, key, fixed_val in global_patterns:
        m = re.search(pattern, full_lower, re.IGNORECASE | re.DOTALL)
        if m:
            val = fixed_val if fixed_val else (m.group(1) if m.lastindex else m.group(0))
            _set_result(result, key, val.strip() if val else "")

    # ── Parse nutrient section results ──
    for nutrient, key in NUTRIENT_SECTIONS.items():
        pattern = rf'{re.escape(nutrient)}\s*\n.*?(erhöhter bedarf|verminderter bedarf|normaler bedarf|weniger eff.?iziente umwandlung|höherer spiegel)'
        m = re.search(pattern, full_lower, re.IGNORECASE | re.DOTALL)
        if m:
            result_text = m.group(1).strip()
            mapped = next((v for k, v in NUTRIENT_RESULT_WORDS.items()
                           if k in result_text), "normaler_bedarf")
            result["nutrients"][key] = mapped

    # ── Parse genotype table ──
    # Pattern: GENE  rs12345  WILDTYPE  VARIANT  GENOTYPE
    geno_pattern = r'([A-Z][A-Z0-9]+(?:\d+)?)\s+(rs\d+)\s+([ACGT]+)\s+([ACGT]+)\s+([ACGT]{2})'
    for m in re.finditer(geno_pattern, full_text):
        result["genotypes"].append({
            "gene": m.group(1),
            "snp": m.group(2),
            "wildtype": m.group(3),
            "variant": m.group(4),
            "genotype": m.group(5),
        })

    # Check for CAT gene variant
    cat_entries = [g for g in result["genotypes"] if g["gene"] == "CAT"]
    for cat in cat_entries:
        if cat["genotype"] != cat["wildtype"] * 2:  # not homozygous wildtype
            result["results"]["cat_variant"] = True

    return result


def _set_result(result_dict: dict, key: str, value: str):
    result_dict["results"][key] = value


def build_recommendations(parsed: dict) -> dict:
    """
    Convert parsed genetic test into actionable recommendations.
    Returns dict with keys: supplements, lab_tests, context
    """
    from supplement_db import GPS_TO_SUPPLEMENTS, SUPPLEMENTS, LAB_TESTS, BASIS_SUPPLEMENTS

    results = parsed["results"]
    nutrients = parsed["nutrients"]

    supplement_keys = set()

    # Map GPS results
    mapping = {
        "getreidesensitivitaet": "Erhöhtes Risiko",
        "kohlenhydrate": "Ungünstige Reaktion",
        "methylierung": "Übermethylierer",
        "umweltgifte": "Hohe Sensitivität",
        "mitochondrien": "Höhere Effizienz",
        "schlafqualitaet": "Geringe Schlafqualität",
        "chronotyp": "Abendtyp",
        "cortisol": "Geringere Produktion",
    }

    gps_supplement_map = {
        "getreidesensitivitaet:Erhöhtes Risiko": "getreidesensitivitaet_erhoehtes_risiko",
        "kohlenhydrate:Ungünstige Reaktion": "kohlenhydrate_ungueinstige_reaktion",
        "methylierung:Übermethylierer": "uebermethylierung",
        "umweltgifte:Hohe Sensitivität": "umweltgifte_hohe_sensitivitaet",
        "mitochondrien:Höhere Effizienz": "mitochondrien_hoehere_effizienz",
        "schlafqualitaet:Geringe Schlafqualität": "schlafqualitaet_gering",
        "chronotyp:Abendtyp": "abendtyp",
        "cortisol:Geringere Produktion": "cortisol_geringere_produktion",
    }

    for section, result_val in results.items():
        lookup = f"{section}:{result_val}"
        if lookup in gps_supplement_map:
            db_key = gps_supplement_map[lookup]
            supplement_keys.update(GPS_TO_SUPPLEMENTS.get(db_key, []))

    # Map nutrients — only where a genetic finding warrants supplementation
    nutrient_supplement_map = {
        "selen:erhoehter_bedarf":           "selen_erhoehter_bedarf",
        "selen:verminderter_bedarf":        "selen_verminderter_bedarf",
        "eisen:erhoehter_bedarf":           "eisen_erhoehter_bedarf",
        "vitamin_b1:erhoehter_bedarf":      "vitamin_b1_erhoehter_bedarf",
        "vitamin_b9:erhoehter_bedarf":      "vitamin_b9_erhoehter_bedarf",
        "vitamin_a:verminderte_umwandlung": "vitamin_a_umwandlung_vermindert",
        "vitamin_a:verminderter_bedarf":    "vitamin_a_verminderter_bedarf",
    }

    for nut_key, nut_result in nutrients.items():
        lookup = f"{nut_key}:{nut_result}"
        if lookup in nutrient_supplement_map:
            db_key = nutrient_supplement_map[lookup]
            supplement_keys.update(GPS_TO_SUPPLEMENTS.get(db_key, []))

    # CAT gene
    if results.get("cat_variant"):
        supplement_keys.add("catalase")

    # Build ordered supplement list
    priority_order = ["SEHR HOCH", "HOCH", "MITTEL", "STANDARD", "NIEDRIG", "SITUATIV"]

    # Always start with basis supplements (Omega-3, D3K2, Magnesium, B-Komplex)
    basis_list = []
    for key in BASIS_SUPPLEMENTS:
        if key in SUPPLEMENTS:
            s = dict(SUPPLEMENTS[key])
            s["key"] = key
            basis_list.append(s)

    # Genetically triggered supplements (skip any already in basis)
    gezielt_list = []
    for key in supplement_keys:
        if key in SUPPLEMENTS and key not in BASIS_SUPPLEMENTS:
            s = dict(SUPPLEMENTS[key])
            s["key"] = key
            gezielt_list.append(s)

    gezielt_list.sort(key=lambda x: priority_order.index(x.get("priority", "STANDARD")))
    supplements = basis_list + gezielt_list

    # Lab tests — always include relevant ones
    lab_sections = ["basis", "mikro", "detox_oxidativer_stress"]
    if results.get("cortisol") or results.get("schilddruese"):
        lab_sections.append("hormone")
    if results.get("schlafqualitaet") == "Geringe Schlafqualität":
        lab_sections.append("schlaf_neuro")
    if results.get("getreidesensitivitaet") == "Erhöhtes Risiko":
        lab_sections.append("entzuendung_darm")

    selected_labs = {k: LAB_TESTS[k] for k in lab_sections if k in LAB_TESTS}

    return {
        "supplements": supplements,
        "lab_tests": selected_labs,
        "parsed": parsed,
    }
