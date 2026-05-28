"""
Natugena & Formed supplement database mapped to genetic markers.
Each entry maps a GPS finding to one or more supplement recommendations.
Product names and URLs reference real Natugena / yourEPI shop pages.
"""

NATUGENA = "Natugena"
YOUREPI  = "yourEPI"
FORMED   = "Formed"

# Supplements always shown regardless of genetics (foundational)
BASIS_SUPPLEMENTS = ["omega3", "vitamin_d3k2", "magnesium", "b_komplex"]

SUPPLEMENTS = {

    # ── YOUREPI SPEZIALPRODUKTE ───────────────────────────

    "methyl_modulator": {
        "name": "Methylierungsbalance",
        "brand": YOUREPI,
        "product": "yourEPI Methyl-Modulator",
        "url": "https://natugena.de/shop/marken/yourepi/Methyl-Modulator.aspx",
        "description": "L-Methionin, Betain (TMG), bioaktive B-Vitamine (B3, B6, B9, B12) + Camu-Camu & EGCG",
        "dosage": "5 Kapseln täglich (2 morgens + 3 mittags, 30 min nach dem Essen)",
        "priority": "SEHR HOCH",
        "category": "gezielt",
        "reason": "Genetische Methylierungsvariante — individuelle Balance der Einzel-Kohlenstoff-Übertragung",
        "lab_test": "Homocystein (Zielwert < 7 µmol/l), Methylhistamin",
    },

    "di_tox_modulator": {
        "name": "Entgiftungsunterstützung",
        "brand": YOUREPI,
        "product": "yourEPI Di-II-Tox-Modulator",
        "url": "https://natugena.de/shop/marken/yourepi/Di-II-Tox-Modulator.aspx",
        "description": "NAC (N-Acetyl-Cystein), Quercetin & MSM — Phase-II-Entgiftung aktivieren",
        "dosage": "Nach Packungsangabe (typisch 2–3 Kapseln täglich)",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Hohe Umweltgift-Empfindlichkeit — Entgiftungskapazität gezielt stärken",
        "lab_test": "8-OHdG im Urin, MDA (oxidativer Stress)",
    },

    "nukleotid_modulator": {
        "name": "Zellenenergie & Antioxidantien",
        "brand": YOUREPI,
        "product": "yourEPI Nukleotid-Modulator",
        "url": "https://natugena.de/shop/marken/yourepi/Nukleotid-Modulator.aspx",
        "description": "5 Nukleotide, reduziertes Glutathion & Coenzym Q10 — Mitochondrien und DNA-Schutz",
        "dosage": "Nach Packungsangabe",
        "priority": "MITTEL",
        "category": "gezielt",
        "reason": "Mitochondrielle Effizienz unterstützen, antioxidativer DNA-Schutz",
        "lab_test": None,
    },

    "life_base_pro": {
        "name": "Stoffwechsel & Blutzucker",
        "brand": YOUREPI,
        "product": "yourEPI Life-Base-Pro",
        "url": "https://natugena.de/shop/marken/yourepi/Life-Base-Pro.aspx",
        "description": "Berberin, PQQ (MGCPQQ®) & SAMe — Blutzucker, Mitochondrien und Zellschutz",
        "dosage": "3 Kapseln täglich, 30 min vor oder 90 min nach dem Essen",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Ungünstige genetische Reaktion auf Kohlenhydrate — Blutzucker- und Insulinregulation",
        "lab_test": "Nüchternblutzucker (< 85 mg/dl), HbA1c (< 5,5%), Nüchterninsulin, HOMA-IR (< 1,5)",
    },

    "horm_one_regulator": {
        "name": "Hormon- & Stressbalance",
        "brand": YOUREPI,
        "product": "yourEPI Horm-ONE-Regulator",
        "url": "https://natugena.de/shop/marken/yourepi/Horm-ONE-Regulator.aspx",
        "description": "Safran-Extrakt, SOD (Superoxid-Dismutase) & Basilikum — HPA-Achse und Cortisolbalance",
        "dosage": "Nach Packungsangabe",
        "priority": "MITTEL",
        "category": "gezielt",
        "reason": "Genetisch geringere Cortisolproduktion — Stressantwort sanft unterstützen",
        "lab_test": "Cortisol-Tagesprofil (Speichel, Zielwert morgens 6–18 nmol/l), DHEAS",
    },

    # ── ANTIOXIDANTIEN & DETOX ────────────────────────────

    "glutathion_aktivator": {
        "name": "Glutathion & Antioxidantien",
        "brand": NATUGENA,
        "product": "Glutathion-Aktivator",
        "url": "https://natugena.de/shop/Glutathion-Aktivator.aspx",
        "description": "Reduziertes Glutathion + R-Alpha-Liponsäure + MSM + B-Vitamine + Vitamin C + Selen + Zink",
        "dosage": "5 Kapseln täglich",
        "priority": "SEHR HOCH",
        "category": "gezielt",
        "reason": "Hohe Umweltgift-Empfindlichkeit — antioxidatives Schutzsystem umfassend stärken",
        "lab_test": "Glutathion im Vollblut (GSH/GSSG-Ratio), Selen (> 120 µg/l)",
    },

    # ── SCHLAF & STRESS ───────────────────────────────────

    "melatonin": {
        "name": "Melatonin (liposomal)",
        "brand": NATUGENA,
        "product": "Melatonin NanoSpray (1 mg)",
        "url": "https://natugena.de/shop/anwendungen/schlaf-entspannung/Melatonin.aspx",
        "description": "1 mg Melatonin pro Sprühstoß, liposomal für bessere Aufnahme",
        "dosage": "1 Sprühstoß (1 mg) abends, 30–60 min vor gewünschter Schlafzeit",
        "priority": "SITUATIV",
        "category": "gezielt",
        "reason": "Bei Einschlafstörungen oder schlechter Schlafqualität — genetischer Abendtyp begünstigt spätes Einschlafen",
        "lab_test": None,
    },

    "magnesium_l_threonat": {
        "name": "Magnesium-L-Threonat",
        "brand": NATUGENA,
        "product": "Magtein® Magnesium-L-Threonat",
        "url": "https://natugena.de/productdetails.aspx?WPParams=50C9D4C6C5D2E6BDA5A98194A397",
        "description": "Einzige Magnesiumform, die die Blut-Hirn-Schranke überquert — verbessert Schlaftiefe",
        "dosage": "2–3 Kapseln abends",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Verbessert neurologisch bedingte schlechte Schlafqualität",
        "lab_test": None,
    },

    "ashwagandha": {
        "name": "Ashwagandha (KSM-66®)",
        "brand": NATUGENA,
        "product": "Ashwagandha KSM-66",
        "url": "https://natugena.de/shop/Ashwagandha.aspx",
        "description": "600 mg Ashwagandha-Extrakt (KSM-66®) pro Kapsel, 5% Withanolide",
        "dosage": "1 Kapsel täglich",
        "priority": "MITTEL",
        "category": "gezielt",
        "reason": "Stressresilienz bei geringerer Cortisolproduktion — HPA-Achse stabilisieren",
        "lab_test": None,
    },

    # ── MIKRONÄHRSTOFFE ──────────────────────────────────

    "b_komplex": {
        "name": "Vitamin B-Komplex (bioaktiv)",
        "brand": NATUGENA,
        "product": "Bioaktiver B-Komplex",
        "url": "https://natugena.de/artikeldetails/Bioaktiver-B-Komplex.aspx",
        "description": "7 bioaktive B-Vitamine: B1, B2 (R5P), B3, B5, B6 (P5P), Folat (5-MTHF), B12 (Hydroxycobalamin) + NADH",
        "dosage": "1 Kapsel täglich (30 min vor dem Essen)",
        "priority": "STANDARD",
        "category": "basis",
        "reason": "Basisversorgung mit bioaktiven B-Vitaminen — bei genetisch erhöhtem Bedarf besonders wichtig",
        "lab_test": "Holotranscobalamin (> 50 pmol/l), Homocystein (< 7 µmol/l)",
    },

    "vitamin_a": {
        "name": "Vitamin A (Retinol)",
        "brand": NATUGENA,
        "product": "Vitamin A (Tropfen)",
        "url": "https://natugena.de/artikeldetails/Vitamin-A.aspx",
        "description": "Retinol-Palmitat in Tropfenform — direkt bioverfügbares Vitamin A, kein Beta-Carotin",
        "dosage": "3 Tropfen täglich (= 900 µg / 3.000 IE)",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Genetisch reduzierte Beta-Carotin-Umwandlung — praformierts Retinol notwendig",
        "lab_test": "Retinol im Serum (Zielwert 1,5–2,5 µmol/l)",
    },

    "vitamin_d3k2": {
        "name": "Vitamin D3 + K2",
        "brand": NATUGENA,
        "product": "Vitamin D3 & K2 Tropfen",
        "url": "https://natugena.de/shop/inhaltsstoffe/vitamin-a-d-e-k/Vitamin-D3-K2.aspx",
        "description": "1.000 IE Vitamin D3 + 20 µg K2 (MK-7 all-trans) in MCT-Kokosöl, 1 Tropfen pro Dosis",
        "dosage": "2–4 Tropfen täglich (= 2.000–4.000 IE D3)",
        "priority": "STANDARD",
        "category": "basis",
        "reason": "Basisversorgung essenziell — Zielwert 60–80 ng/ml (25-OH-D3)",
        "lab_test": "25-OH-Vitamin D3 im Serum (Zielwert 60–80 ng/ml)",
    },

    "vitamin_b12": {
        "name": "Vitamin B12",
        "brand": NATUGENA,
        "product": "Methylcobalamin / Hydroxocobalamin",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/",
        "description": "Bioaktives B12 — Form je nach Methylierungsstatus wählen",
        "dosage": "1 Kapsel täglich",
        "priority": "STANDARD",
        "category": "gezielt",
        "reason": "Basisversorgung sicherstellen — Holotranscobalamin messen, nicht Serum-B12",
        "lab_test": "Holotranscobalamin (Holo-TC, Zielwert > 50 pmol/l) — NICHT Serum-B12",
    },

    "vitamin_c": {
        "name": "Vitamin C (gepuffert)",
        "brand": NATUGENA,
        "product": "Ester-C Komplex",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/",
        "description": "Magnesiumascorbat + Bioflavonoide, magenfreundlich",
        "dosage": "1–2 Kapseln täglich",
        "priority": "STANDARD",
        "category": "gezielt",
        "reason": "Antioxidativer Schutz, Kollagensynthese, Immunsystem",
        "lab_test": None,
    },

    "selen": {
        "name": "Selen (organisch)",
        "brand": NATUGENA,
        "product": "Selenmethionin",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/",
        "description": "Organisches Selenomethionin — höchste Bioverfügbarkeit für antioxidativen Schutz",
        "dosage": "1 Kapsel täglich (100–200 µg)",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Genetisch erhöhter Selenbedarf (GPX-Genvariante) — Schilddrüse und Immunschutz",
        "lab_test": "Selen im Vollblut (Zielwert > 120 µg/l)",
    },

    "magnesium": {
        "name": "Magnesium",
        "brand": NATUGENA,
        "product": "Magnesium-Glycinat",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/Magnesium-Glycinat.aspx",
        "description": "Chelatiertes Magnesiumbisglycinat — gut verträglich, für Nerven, Schlaf, Muskeln",
        "dosage": "2–3 Kapseln täglich, abends",
        "priority": "STANDARD",
        "category": "basis",
        "reason": "Basisversorgung: Stressregulation, Schlaf, Muskel- und Nervenfunktion",
        "lab_test": "Magnesium im Vollblut (Zielwert 0,85–1,0 mmol/l) — NICHT Serum",
    },

    "omega3": {
        "name": "Omega-3 (EPA/DHA)",
        "brand": NATUGENA,
        "product": "Omega-3 Kapseln",
        "url": "https://natugena.de/productdetails.aspx?WPParams=50C9D4C6C5D2E6BDA5A98998AA",
        "description": "Hochkonzentriertes Fischöl mit EPA und DHA in triglyzeridgebundener Form",
        "dosage": "2–3 Kapseln täglich",
        "priority": "STANDARD",
        "category": "basis",
        "reason": "Basisversorgung: Entzündungsregulation, Herzgesundheit, Gehirnfunktion",
        "lab_test": "Omega-3-Index im Vollblut (Zielwert > 8%)",
    },

    "eisen": {
        "name": "Eisen (cheliert)",
        "brand": NATUGENA,
        "product": "Eisenbisglycinat",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/",
        "description": "Magenschonendes Eisenglycinat, keine Verstopfung — nur bei nachgewiesenem Mangel",
        "dosage": "1 Kapsel täglich (nur bei Labornachweis eines Mangels)",
        "priority": "HOCH",
        "category": "gezielt",
        "reason": "Genetisch erhöhter Eisenbedarf — regelmäßiges Monitoring notwendig",
        "lab_test": "Ferritin (Zielwert 70–150 ng/ml), Transferrinsättigung, Hämoglobin, sTfR",
    },

    "probiotikum": {
        "name": "Probiotikum",
        "brand": NATUGENA,
        "product": "Pro30 Multi-Strain Probiotikum",
        "url": "https://natugena.de/vitamine-mineralstoffe-spurenelemente/",
        "description": "30 Milliarden lebende Kulturen, 10+ Stämme, mit Prebiotika",
        "dosage": "1 Kapsel morgens auf nüchternem Magen",
        "priority": "MITTEL",
        "category": "gezielt",
        "reason": "Erhöhtes Weizen-/Getreideverträglichkeitsproblem — Darmschleimhaut und Mikrobiom stärken",
        "lab_test": "Zonulin im Stuhl, sIgA (Darmimmunität)",
    },

    # ── SPEZIELLE ENZYME ──────────────────────────────────

    "catalase": {
        "name": "Katalase-Enzym",
        "brand": FORMED,
        "product": "Catalase 10.000",
        "url": "https://www.amazon.de/s?k=catalase+10000+IU",
        "description": "Hochdosiertes Katalase-Enzym (10.000 IU/Kapsel) — bei Natugena nicht erhältlich",
        "dosage": "1–2 Kapseln täglich zu den Mahlzeiten",
        "priority": "SITUATIV",
        "category": "gezielt",
        "reason": "Genetisch reduzierte Katalase-Aktivität — Abbau von oxidativem Wasserstoffperoxid",
        "lab_test": "Katalase-Aktivität im Blut (Speziallabor, bei Bedarf)",
    },
}


# ─────────────────────────────────────────────────────────
# MAPPING: GPS-Befund → Supplement-Keys
# ─────────────────────────────────────────────────────────

GPS_TO_SUPPLEMENTS = {
    # Ernährung — Mikronährstoffe (nur bei genetischem Handlungsbedarf)
    "vitamin_b1_erhoehter_bedarf":      ["b_komplex"],
    "vitamin_b9_erhoehter_bedarf":      ["b_komplex"],   # B9/Folat auch im B-Komplex
    "vitamin_a_umwandlung_vermindert":  ["vitamin_a"],
    "vitamin_a_verminderter_bedarf":    ["vitamin_a"],   # Parser-Variante
    "selen_erhoehter_bedarf":           ["selen"],
    "selen_verminderter_bedarf":        ["selen"],       # Genetisch reduzierte Aufnahme
    "eisen_erhoehter_bedarf":           ["eisen"],

    # Ernährung — Makronährstoffe
    "kohlenhydrate_ungueinstige_reaktion": ["life_base_pro"],

    # Unverträglichkeiten
    "getreidesensitivitaet_erhoehtes_risiko": ["probiotikum"],

    # Detox
    "umweltgifte_hohe_sensitivitaet":   ["glutathion_aktivator", "di_tox_modulator"],
    "uebermethylierung":                ["methyl_modulator"],
    "mitochondrien_hoehere_effizienz":  ["nukleotid_modulator"],
    "glutathion_normal":                ["glutathion_aktivator"],

    # Lebensstil — Schlaf
    "schlafqualitaet_gering":           ["melatonin", "magnesium_l_threonat"],
    "abendtyp":                         ["melatonin"],

    # Hormone
    "cortisol_geringere_produktion":    ["ashwagandha", "horm_one_regulator"],

    # CAT-Gen
    "cat_gen_variante":                 ["catalase"],
}


# ─────────────────────────────────────────────────────────
# LABORWERTE mit Zielwerten
# ─────────────────────────────────────────────────────────

LAB_TESTS = {
    "basis": {
        "title": "Basis-Blutbild (immer empfohlen)",
        "priority": "HOCH",
        "tests": [
            {"name": "Großes Blutbild", "reason": "Basischeck auf Anämie und stille Entzündung"},
            {"name": "CRP (hochsensitiv)", "reason": "Entzündungsmarker — Zielwert: < 1 mg/l"},
            {"name": "HbA1c + Nüchternblutzucker",
             "reason": "Blutzuckerkontrolle bei ungünstiger Kohlenhydrat-Reaktion — Zielwert: HbA1c < 5,5%, Nüchternblutzucker < 85 mg/dl"},
            {"name": "Nüchterninsulin + HOMA-IR",
             "reason": "Insulinempfindlichkeit bestimmen — Zielwert: Insulin < 5 µIU/ml, HOMA-IR < 1,5"},
            {"name": "Lipidprofil (LDL, HDL, TG, non-HDL)",
             "reason": "APOE e3/e3 — durchschnittliches Risiko, jährliche Kontrolle sinnvoll"},
        ]
    },
    "mikro": {
        "title": "Mikronährstoffe (genetisch priorisiert)",
        "priority": "SEHR HOCH",
        "tests": [
            {"name": "Selen im Vollblut",
             "reason": "Genetisch erhöhter Bedarf — Zielwert: > 120 µg/l"},
            {"name": "Ferritin + Transferrinsättigung + sTfR",
             "reason": "Genetisch erhöhter Eisenbedarf — Zielwert Ferritin: 70–150 ng/ml (Frauen)"},
            {"name": "Retinol (Vitamin A) im Serum",
             "reason": "Verminderte Beta-Carotin-Umwandlung — Zielwert: 1,5–2,5 µmol/l"},
            {"name": "Vitamin D3 (25-OH)",
             "reason": "Basisversorgung — Zielwert: 60–80 ng/ml"},
            {"name": "Thiamin im Vollblut (Vitamin B1)",
             "reason": "Genetisch erhöhter Bedarf — Erythrozyten-Transketolase-Aktivität messen"},
            {"name": "Omega-3-Index (EPA+DHA %)",
             "reason": "Tägliche Zufuhr kontrollieren — Zielwert: > 8%"},
            {"name": "Magnesium im Vollblut",
             "reason": "Schlaf- und Stressrelevanz — Zielwert: 0,85–1,0 mmol/l (nicht Serum!)"},
            {"name": "Holotranscobalamin (aktives B12)",
             "reason": "Funktioneller B12-Status — Zielwert: > 50 pmol/l. Wichtig: NICHT Serum-B12 messen (zu ungenau)"},
            {"name": "Homocystein",
             "reason": "Marker für Methylierungsstatus und kardiovaskuläres Risiko — Zielwert: < 7 µmol/l"},
        ]
    },
    "detox_oxidativer_stress": {
        "title": "Entgiftung & Oxidativer Stress",
        "priority": "HOCH",
        "tests": [
            {"name": "Glutathion im Vollblut (reduziert/oxidiert)",
             "reason": "Hohe Umweltgift-Empfindlichkeit — GSH/GSSG-Verhältnis zeigt antioxidative Reserve"},
            {"name": "8-OHdG im Urin",
             "reason": "DNA-Oxidationsmarker — zeigt oxidativen Zellstress"},
            {"name": "Malondialdehyd (MDA)",
             "reason": "Fettperoxidation — Marker für oxidativen Stress im Gewebe"},
            {"name": "Schwermetallpanel (Haar- oder Blutanalyse)",
             "reason": "Bei hoher Umweltgift-Empfindlichkeit sinnvoller Basischeck"},
        ]
    },
    "hormone": {
        "title": "Hormonstatus",
        "priority": "MITTEL",
        "tests": [
            {"name": "Cortisol-Tagesprofil (Speichel, 4 Zeitpunkte)",
             "reason": "Genetisch geringere Cortisolproduktion — Tagesschwankungen prüfen (Zielwert morgens: 6–18 nmol/l)"},
            {"name": "DHEAS",
             "reason": "Nebennierenreserve und adrenale Leistungsfähigkeit"},
            {"name": "TSH + fT3 + fT4",
             "reason": "Schilddrüse: normale genetische Funktion bestätigen"},
            {"name": "Testosteron (gesamt + frei) + SHBG",
             "reason": "Normaler genetischer Wert — Basiswert für spätere Verlaufskontrollen"},
        ]
    },
    "schlaf_neuro": {
        "title": "Schlaf & Neurotransmitter",
        "priority": "HOCH",
        "tests": [
            {"name": "Neurotransmitterprofil im Urin (Serotonin, Dopamin, GABA)",
             "reason": "Schlafarchitektur und Stimmungsregulation — relevant bei schlechter Schlafqualität"},
        ]
    },
    "entzuendung_darm": {
        "title": "Darm & Entzündung",
        "priority": "MITTEL",
        "tests": [
            {"name": "Zonulin im Stuhl",
             "reason": "Darmpermeabilität (\"Leaky Gut\") bei erhöhter Getreideverträglichkeitsproblem"},
            {"name": "Sekretorisches IgA (sIgA)",
             "reason": "Darmimmunität — erste Abwehrlinie der Schleimhaut"},
            {"name": "Calprotectin im Stuhl",
             "reason": "Entzündungsmarker der Darmschleimhaut"},
            {"name": "Mikrobiomanalyse",
             "reason": "Getreideverträglichkeitsproblem - Dysbiose-Risiko prüfen"},
        ]
    },
}
