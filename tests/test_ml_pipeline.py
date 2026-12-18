from __future__ import annotations

import json
from pathlib import Path

from ml.inference import PetitionTriageEngine
from ml.preprocessing import clean_petition_text, detect_language

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_dataset_exists_and_has_no_leakage():
    train = json.loads((PROJECT_ROOT / "dataset" / "train.json").read_text(encoding="utf-8"))
    val = json.loads((PROJECT_ROOT / "dataset" / "val.json").read_text(encoding="utf-8"))
    test = json.loads((PROJECT_ROOT / "dataset" / "test.json").read_text(encoding="utf-8"))

    assert len(train) + len(val) + len(test) >= 200
    c_train = {r["cluster_id"] for r in train}
    c_val = {r["cluster_id"] for r in val}
    c_test = {r["cluster_id"] for r in test}
    assert not (c_train & c_val)
    assert not (c_train & c_test)
    assert not (c_val & c_test)


def test_language_detection_multilingual_and_edge_cases():
    assert detect_language("Sewage water is mixing with drinking water in T. Nagar.").language_code == "en"
    assert detect_language("எங்கள் பகுதியில் குடிநீர் குழாயில் கழிவுநீர் கலந்து வருகிறது.").language_code == "ta"
    assert detect_language("हमारे मोहल्ले में पीने के पानी की पाइपलाइन में गंदा पानी आ रहा है।").language_code == "hi"
    assert detect_language("మా వీధిలో తాగునీటి పైపులో మురుగునీరు కలుస్తోంది.").language_code == "te"
    assert detect_language("T. Nagar street la 4 days ah water varala romba problem irukku").language_code == "mixed-ta-en"
    assert detect_language("Anna Nagar mein garbage pickup 5 din se nahi aaya").language_code == "mixed-hi-en"
    assert detect_language("").is_supported is False
    assert clean_petition_text("  Hello   world \x00 ") == "Hello world"


def test_ml_engine_loads_and_predicts_unseen_petitions():
    engine = PetitionTriageEngine()
    assert engine.model_mode == "ml", f"Expected ML mode, got {engine.model_mode}: {engine.load_error}"

    # Unseen English petitions across all 6 departments
    samples = [
        ("Drinking water supply from our municipal pipeline has completely stopped since yesterday.", "Water"),
        ("Huge crater on the main highway near Guindy is causing two-wheeler skids.", "Roads"),
        ("High-voltage pole transformer sparked loudly and blacked out the entire block.", "Electricity"),
        ("Overflowing garbage bin and rotting waste have blocked the lane for five days.", "Sanitation"),
        ("Three children in our street have high dengue fever; we need immediate medical fogging.", "Health"),
        ("Armed snatchers stole a gold chain near the bus terminus tonight.", "Police"),
    ]
    for text, expected_dept in samples:
        res = engine.triage_petition(text=text, location="Guindy, Ward 170, Chennai")
        assert res.department == expected_dept, f"Expected {expected_dept}, got {res.department} for: {text}"
        assert 0.0 <= res.department_confidence <= 1.0
        assert res.urgency in {"Critical", "High", "Medium", "Low"}
        assert len(res.urgency_reason) > 15
        assert len(res.summary) > 10 and len(res.summary) <= 160
        assert len(res.embedding) == 384


def test_semantic_duplicate_detection_paraphrase_and_location():
    engine = PetitionTriageEngine()
    first = engine.triage_petition(
        text="Sewage water is mixing with the drinking water pipeline in T. Nagar, Ward 136, Chennai.",
        location="T. Nagar, Ward 136, Chennai",
    )
    existing = [
        {
            "petition_id": "PTN-2026-00001",
            "summary": first.summary,
            "location": "T. Nagar, Ward 136, Chennai",
            "department": first.department,
            "status": "Submitted",
            "embedding": first.embedding,
        }
    ]

    # Paraphrased duplicate at SAME location -> should match strongly
    paraphrase_same_loc = engine.triage_petition(
        text="Dirty drain water is entering municipal drinking taps in T. Nagar Ward 136.",
        location="T. Nagar, Ward 136, Chennai",
        existing_petitions=existing,
        dup_threshold=0.70,
    )
    assert len(paraphrase_same_loc.duplicates) >= 1
    assert paraphrase_same_loc.duplicates[0].same_location is True

    # Paraphrased complaint at DIFFERENT location -> lower adjusted score than same location
    paraphrase_diff_loc = engine.triage_petition(
        text="Dirty drain water is entering municipal drinking taps in Velachery Ward 179.",
        location="Velachery, Ward 179, Chennai",
        existing_petitions=existing,
        dup_threshold=0.50,
    )
    assert paraphrase_diff_loc.duplicates[0].same_location is False
    assert paraphrase_same_loc.duplicates[0].adjusted_score > paraphrase_diff_loc.duplicates[0].adjusted_score


def test_honest_fallback_mode_when_artifacts_missing(tmp_path: Path):
    fallback_engine = PetitionTriageEngine(artifacts_dir=tmp_path)
    assert fallback_engine.model_mode == "fallback"
    res = fallback_engine.triage_petition("Live electric wire snapped on the road!", location="Adyar")
    assert res.department == "Electricity"
    assert res.needs_human_review is True
    assert any("fallback" in r.lower() for r in res.review_reasons)
