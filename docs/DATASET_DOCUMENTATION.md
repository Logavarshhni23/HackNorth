# Dataset Documentation — Synthetic Civic Grievances

## Overview
All data in this project is **100% synthetic** (no real citizen PII), generated deterministically with `SEED = 42` via [`dataset/generate_dataset.py`](../dataset/generate_dataset.py).

## Composition
1. **English-first Corpus (`petitions_all.json`)**: **334 petitions**
   - **312 varied civic petitions** across 6 departments (`Water`, `Roads`, `Electricity`, `Sanitation`, `Health`, `Police`) and 4 urgency levels (`Critical`, `High`, `Medium`, `Low`), grounded in 12 Chennai/Chengalpattu wards with realistic latitude/longitude coordinates.
   - **22 paraphrased duplicate petitions** organized into **8 semantic duplicate clusters** (`DUP-WATER-01`, `DUP-ROADS-01`, `DUP-ELEC-01`, `DUP-SANI-01`, `DUP-HLTH-01`, `DUP-POL-01`, `DUP-ELEC-02`, `DUP-WATER-02`).
2. **Leakage-Free Splits (`train.json`, `val.json`, `test.json`)**:
   - Split using `cluster_id` grouping (`70% / 15% / 15%`).
   - All variants of a duplicate cluster are placed in the **same** split, guaranteeing **zero duplicate leakage** across train, validation, and test sets.
3. **Multilingual & Code-Mixed Evaluation Set (`multilingual_test.json`)**:
   - **22 petitions** covering **Tamil (`ta`)**, **Hindi (`hi`)**, **Telugu (`te`)**, **Tanglish (`mixed-ta-en`)**, and **Hinglish (`mixed-hi-en`)** across all 6 departments.
4. **Duplicate Pairs Evaluation Set (`duplicate_pairs_test.json`)**:
   - Labeled positive pairs (paraphrases from the same `cluster_id`) and hard-negative pairs (different clusters, often same department) for Precision/Recall/F1 threshold calibration.

## Regenerating the Dataset
```bash
python dataset/generate_dataset.py
```
