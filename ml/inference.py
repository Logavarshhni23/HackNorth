"""
Real-time ML Inference Engine for Petition Triage.

Performs:
1. Text cleaning & language detection (English, Tamil, Hindi, Telugu, Tanglish, Hinglish)
2. Multilingual sentence embedding (paraphrase-multilingual-MiniLM-L12-v2)
3. Department classification (6 civic departments) with calibrated confidence
4. Urgency classification (Critical/High/Medium/Low) + evidence-based reason
5. Factual one-line extractive summarization
6. Semantic duplicate detection (cosine similarity + location/department awareness)
7. Human-review flagging for low confidence, critical cases, or unsupported languages

Includes an honest, clearly labeled deterministic fallback if ML artifacts fail to load.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from ml.preprocessing import LanguageDetectionResult, clean_petition_text, detect_language

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"

# Evidence cues for transparent urgency explanation (multilingual + English)
CRITICAL_CUES = [
    ("electrocution / live wire", r"\b(live wire|11kv|snapped|sparks|sparking|shock|electrocution|transformer fire|burning oil|கரண்ட்|बिजली का तार|चिंगारियां|వైర్లు తెగి)\b"),
    ("contaminated drinking water", r"\b(sewage|toxic|foul-smelling|vomiting|stomach infection|கழிவுநீர்|गंदा नाले|मुరుగునీరు|మురుగునీరు)\b"),
    ("active injury / crash / collapse", r"\b(sinkhole|collapsed|fractures|crashes|hospitalized|head injuries|knife|armed|extortion|விபத்து|चाकू|प्रमाद)\b"),
    ("disease outbreak / medical emergency", r"\b(dengue|outbreak|food poisoning|cardiac arrest|ambulance|dehydration|டெங்கு|डेंगू)\b"),
    ("raw sewage / biohazard", r"\b(raw human waste|biomedical waste|syringes|blood-stained)\b"),
]

HIGH_CUES = [
    ("prolonged multi-day outage", r"\b(\d+\s*days|\d+\s*hours|blackout|no water|no municipal water|uncollected|पांच दिनों|మూడు நாட்களாக|నాలుగు రోజులుగా)\b"),
    ("vulnerable population affected", r"\b(elderly|children|school|hospital|oxygen|pregnant|patient|முதியவர்கள்|बच्चे|రోగులు)\b"),
    ("public safety / crime risk", r"\b(stolen|theft|drunk driving|bike racing|fraud|dog bite|bitten|leaning electric pole|நகை பறிப்பு|దొంగతనాలు)\b"),
    ("essential medicine or traffic obstruction", r"\b(insulin|antibiotics|medicine|traffic signal|waterlogging|stalled ambulances|मందులు|एम्बुलेंस)\b"),
]

MEDIUM_CUES = [
    ("recurring service inconvenience", r"\b(irregular|streetlight|potholes|dustbin|public toilet|loudspeaker|parking|tripping|fans)\b"),
]

# Deterministic fallback keyword map (used ONLY if ML model fails to load)
FALLBACK_DEPT_KEYWORDS = {
    "Water": ["water", "tap", "pipeline", "tanker", "sump", "handpump", "sewage mixing", "குடிநீர்", "पानी", "నీరు"],
    "Roads": ["road", "pothole", "sinkhole", "footpath", "bridge", "culvert", "traffic signal", "trench", "சாலை", "सड़क", "రోడ్డు"],
    "Electricity": ["electric", "power", "wire", "transformer", "streetlight", "voltage", "blackout", "pole", "மின்சாரம்", "बिजली", "విద్యుత్"],
    "Sanitation": ["garbage", "waste", "drain", "sewer", "dustbin", "toilet", "stench", "carcass", "குப்பை", "कचरा", "చెత్త"],
    "Health": ["dengue", "hospital", "phc", "clinic", "doctor", "ambulance", "medicine", "mosquito", "fever", "சுகாதார", "डेंगू", "ఆసుపత్రి"],
    "Police": ["police", "theft", "stolen", "snatching", "brawl", "knife", "fraud", "drunk", "racing", "noise", "காவல்துறை", "पुलिस", "పోలీసు"],
}


@dataclass
class DuplicateCandidate:
    petition_id: str
    summary: str
    location: str
    department: str
    status: str
    raw_similarity: float
    adjusted_score: float
    same_location: bool
    same_department: bool


@dataclass
class TriageResult:
    cleaned_text: str
    detected_language: str
    language_name: str
    language_confidence: float
    is_supported_language: bool
    department: str
    department_confidence: float
    department_probabilities: dict[str, float]
    urgency: str
    urgency_confidence: float
    urgency_reason: str
    summary: str
    needs_human_review: bool
    review_reasons: list[str]
    model_mode: str  # "ml" or "fallback"
    embedding: list[float]
    duplicates: list[DuplicateCandidate] = field(default_factory=list)


class PetitionTriageEngine:
    def __init__(self, artifacts_dir: Path = ARTIFACTS_DIR) -> None:
        self.artifacts_dir = artifacts_dir
        self.embedder = None
        self.dept_clf = None
        self.urgency_clf = None
        self.metadata: dict[str, Any] = {}
        self.model_mode = "uninitialized"
        self.load_error: str | None = None
        self._load()

    def _load(self) -> None:
        try:
            meta_path = self.artifacts_dir / "model_metadata.json"
            dept_path = self.artifacts_dir / "dept_clf.joblib"
            urg_path = self.artifacts_dir / "urgency_clf.joblib"
            if not (meta_path.exists() and dept_path.exists() and urg_path.exists()):
                raise FileNotFoundError(f"Missing trained model artifacts in {self.artifacts_dir}")

            self.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
            from sentence_transformers import SentenceTransformer

            self.embedder = SentenceTransformer(self.metadata["embedding_model"])
            self.dept_clf = joblib.load(dept_path)
            self.urgency_clf = joblib.load(urg_path)
            self.model_mode = "ml"
            self.load_error = None
        except Exception as exc:
            self.model_mode = "fallback"
            self.load_error = str(exc)

    def _extract_urgency_reason(self, text: str, urgency: str, confidence: float) -> str:
        lowered = text.lower()
        matched_cues: list[str] = []

        for label, pattern in CRITICAL_CUES:
            if re.search(pattern, lowered, flags=re.IGNORECASE):
                matched_cues.append(label)
        if not matched_cues:
            for label, pattern in HIGH_CUES:
                if re.search(pattern, lowered, flags=re.IGNORECASE):
                    matched_cues.append(label)
        if not matched_cues:
            for label, pattern in MEDIUM_CUES:
                if re.search(pattern, lowered, flags=re.IGNORECASE):
                    matched_cues.append(label)

        conf_pct = int(round(confidence * 100))
        if matched_cues:
            cue_str = "; ".join(matched_cues[:2])
            return f"Classified as {urgency} ({conf_pct}% confidence) based on detected severity cues: {cue_str}."

        if urgency == "Critical":
            return f"Classified as Critical ({conf_pct}% confidence) due to high semantic similarity to emergency civic hazards."
        if urgency == "High":
            return f"Classified as High ({conf_pct}% confidence) due to significant service disruption or safety risk."
        if urgency == "Medium":
            return f"Classified as Medium ({conf_pct}% confidence) as a localized civic maintenance or service issue."
        return f"Classified as Low ({conf_pct}% confidence) as a routine administrative, billing, or preventive request."

    def _summarize_one_line(self, cleaned_text: str, location: str, department: str, lang_res: LanguageDetectionResult) -> str:
        # Remove polite salutations
        stripped = re.sub(
            r"^(Respected Sir/Madam,|Urgent Civic Complaint:|To the Municipal Commissioner,|Public Grievance Notice:|On behalf of our residents welfare association,)\s*",
            "",
            cleaned_text,
            flags=re.IGNORECASE,
        ).strip()

        # Take first meaningful sentence/clause
        parts = re.split(r"(?<=[.!?।])\s+", stripped)
        core = parts[0].strip() if parts else stripped
        core = re.sub(r"\s+", " ", core).rstrip(" .")

        if len(core) > 115:
            core = core[:112].rsplit(" ", 1)[0] + "..."

        loc_short = location.split(",")[0].strip() if location else ""
        if loc_short and loc_short.lower() not in core.lower():
            summary = f"{core} ({loc_short})"
        else:
            summary = core

        if lang_res.language_code != "en" and lang_res.language_code != "unknown":
            summary = f"[{lang_res.language_name} | {department}] {summary}"

        return summary if summary.endswith(".") or summary.endswith("...") else f"{summary}."

    def _fallback_predict(self, cleaned_text: str) -> tuple[str, float, dict[str, float], str, float]:
        lowered = cleaned_text.lower()
        scores = {dept: 0 for dept in FALLBACK_DEPT_KEYWORDS}
        for dept, kws in FALLBACK_DEPT_KEYWORDS.items():
            for kw in kws:
                if kw in lowered:
                    scores[dept] += 1
        best_dept = max(scores, key=lambda d: scores[d])
        total = sum(scores.values())
        if total == 0:
            best_dept = "Water"
            dept_conf = 0.25
            dept_probs = {d: round(1.0 / len(scores), 3) for d in scores}
        else:
            dept_conf = min(0.75, 0.40 + 0.12 * scores[best_dept])
            dept_probs = {d: round((scores[d] + 0.2) / (total + 0.2 * len(scores)), 3) for d in scores}

        if any(re.search(p, lowered) for _, p in CRITICAL_CUES):
            urg, urg_conf = "Critical", 0.72
        elif any(re.search(p, lowered) for _, p in HIGH_CUES):
            urg, urg_conf = "High", 0.65
        elif any(re.search(p, lowered) for _, p in MEDIUM_CUES):
            urg, urg_conf = "Medium", 0.60
        else:
            urg, urg_conf = "Low", 0.50

        return best_dept, dept_conf, dept_probs, urg, urg_conf

    def find_duplicates(
        self,
        embedding: list[float],
        location: str,
        department: str,
        existing_petitions: list[dict[str, Any]],
        threshold: float | None = None,
        top_k: int = 5,
    ) -> list[DuplicateCandidate]:
        if not existing_petitions or not embedding:
            return []

        thresh = threshold if threshold is not None else float(self.metadata.get("default_duplicate_threshold", 0.72))
        q_vec = np.array(embedding, dtype=np.float32)
        q_norm = np.linalg.norm(q_vec)
        if q_norm == 0:
            return []
        q_vec = q_vec / q_norm

        q_loc_head = location.split(",")[0].strip().lower() if location else ""
        candidates: list[DuplicateCandidate] = []

        for item in existing_petitions:
            other_emb = item.get("embedding")
            if not other_emb:
                continue
            o_vec = np.array(other_emb, dtype=np.float32)
            o_norm = np.linalg.norm(o_vec)
            if o_norm == 0:
                continue
            raw_sim = float(np.dot(q_vec, o_vec / o_norm))

            other_loc = item.get("location", "")
            other_loc_head = other_loc.split(",")[0].strip().lower() if other_loc else ""
            same_loc = bool(q_loc_head and other_loc_head and q_loc_head == other_loc_head)
            same_dept = item.get("department") == department

            boost = (0.04 if same_loc else 0.0) + (0.02 if same_dept else 0.0)
            adj_score = min(1.0, raw_sim + boost)

            if adj_score >= thresh:
                candidates.append(
                    DuplicateCandidate(
                        petition_id=item["petition_id"],
                        summary=item.get("summary", ""),
                        location=other_loc,
                        department=item.get("department", ""),
                        status=item.get("status", "Submitted"),
                        raw_similarity=round(raw_sim, 4),
                        adjusted_score=round(adj_score, 4),
                        same_location=same_loc,
                        same_department=same_dept,
                    )
                )

        candidates.sort(key=lambda c: c.adjusted_score, reverse=True)
        return candidates[:top_k]

    def triage_petition(
        self,
        text: str,
        location: str = "",
        language_hint: str | None = None,
        existing_petitions: list[dict[str, Any]] | None = None,
        dup_threshold: float | None = None,
    ) -> TriageResult:
        cleaned = clean_petition_text(text)
        lang_res = detect_language(cleaned, language_hint=language_hint)

        if self.model_mode == "ml" and self.embedder is not None:
            vec = self.embedder.encode([cleaned], normalize_embeddings=True, show_progress_bar=False)[0]
            embedding_list = [float(x) for x in vec]

            dept_probs_arr = self.dept_clf.predict_proba([vec])[0]
            dept_classes = list(self.dept_clf.classes_)
            best_dept_idx = int(np.argmax(dept_probs_arr))
            department = str(dept_classes[best_dept_idx])
            dept_conf = round(float(dept_probs_arr[best_dept_idx]), 4)
            dept_probs = {str(c): round(float(p), 4) for c, p in zip(dept_classes, dept_probs_arr)}

            urg_probs_arr = self.urgency_clf.predict_proba([vec])[0]
            urg_classes = list(self.urgency_clf.classes_)
            best_urg_idx = int(np.argmax(urg_probs_arr))
            urgency = str(urg_classes[best_urg_idx])
            urg_conf = round(float(urg_probs_arr[best_urg_idx]), 4)
        else:
            department, dept_conf, dept_probs, urgency, urg_conf = self._fallback_predict(cleaned)
            embedding_list = []

        urgency_reason = self._extract_urgency_reason(cleaned, urgency, urg_conf)
        summary = self._summarize_one_line(cleaned, location, department, lang_res)

        review_reasons: list[str] = []
        dept_rev_thresh = float(self.metadata.get("dept_confidence_review_threshold", 0.60))
        urg_rev_thresh = float(self.metadata.get("urgency_confidence_review_threshold", 0.55))

        if dept_conf < dept_rev_thresh:
            review_reasons.append(f"Low department confidence ({int(dept_conf * 100)}% < {int(dept_rev_thresh * 100)}%)")
        if urg_conf < urg_rev_thresh:
            review_reasons.append(f"Low urgency confidence ({int(urg_conf * 100)}% < {int(urg_rev_thresh * 100)}%)")
        if urgency == "Critical":
            review_reasons.append("Critical urgency requires immediate clerk verification")
        if not lang_res.is_supported:
            review_reasons.append(f"Unsupported or uncertain language detected ({lang_res.language_code})")
        if self.model_mode != "ml":
            review_reasons.append("Processed via deterministic fallback (ML model unavailable)")

        duplicates = self.find_duplicates(
            embedding=embedding_list,
            location=location,
            department=department,
            existing_petitions=existing_petitions or [],
            threshold=dup_threshold,
        )

        return TriageResult(
            cleaned_text=cleaned,
            detected_language=lang_res.language_code,
            language_name=lang_res.language_name,
            language_confidence=lang_res.confidence,
            is_supported_language=lang_res.is_supported,
            department=department,
            department_confidence=dept_conf,
            department_probabilities=dept_probs,
            urgency=urgency,
            urgency_confidence=urg_conf,
            urgency_reason=urgency_reason,
            summary=summary,
            needs_human_review=len(review_reasons) > 0,
            review_reasons=review_reasons,
            model_mode=self.model_mode,
            embedding=embedding_list,
            duplicates=duplicates,
        )
