# PetitionIQ – AI-Powered Petition Triage Engine

PetitionIQ is an AI-powered petition triage system designed to help government departments efficiently process and prioritize citizen grievances. It automatically classifies petitions by department, identifies urgency levels, detects duplicate complaints, and supports multilingual citizen submissions.

## 🚀 Key Features

- **Department Classification:** Automatically categorizes petitions into relevant departments such as Water, Roads, Electricity, Sanitation, Health, and Police.
- **Urgency Detection:** Identifies the urgency of complaints using machine learning and safety-related keyword rules.
- **Duplicate Detection:** Detects similar or repeated petitions using text similarity techniques.
- **Multilingual Support:** Supports English, Tamil, Hindi, and Telugu through multilingual embeddings and a bilingual civic glossary.
- **Voice Input:** Supports offline speech-to-text using Whisper Tiny for microphone input and WAV file uploads.
- **Citizen Portal:** Allows citizens to submit petitions and track their status.
- **Clerk Dashboard:** Helps officials review, prioritize, and process incoming petitions.

## 🛠️ Tech Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **Machine Learning:** Scikit-learn
- **NLP:** TF-IDF, Logistic Regression, multilingual MiniLM embeddings
- **Voice Recognition:** OpenAI Whisper Tiny
- **Data Storage:** CSV / SQLite (depending on the configured application version)

## 📊 Model Evaluation

| Component | Evaluation Result |
|---|---:|
| Urgency Classification Accuracy | 96.2% |
| Urgency Classification F1-score | 0.967 |
| Duplicate Detection F1-score | 0.80 |
| Duplicate Detection Precision | 93.3% |
| Duplicate Detection Recall | 70.0% |
| Zero-shot Multilingual Department Accuracy | 68.2% |

*Note: Multilingual department accuracy represents zero-shot evaluation on Tamil, Hindi, and Telugu petitions using a model trained on English data.*

## ⚠️ Limitations and Future Improvements

PetitionIQ may misclassify complaints when similar terms appear across departments. For example, a community sump-cleaning complaint belonging to the Water Department was predicted as Sanitation.

Future improvements include:
- Adding mixed-language training samples.
- Improving context-aware department classification.
- Flagging low-confidence predictions for manual review.
- Benchmarking voice transcription accuracy using real recordings.
- Integrating IndicTrans2 and IndicBERT for enhanced multilingual processing.
- Adding external SMS and email notifications.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd petition-triage-engine
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📁 Project Structure

```text
petition-triage-engine/
│
├── app.py
├── src/
│   ├── engine.py
│   ├── generate_data.py
│   ├── train_eval.py
│   ├── predict.py
│   ├── voice.py
│   └── multilingual.py
│
├── data/
│   └── petitions.csv
│
├── results/
│   ├── metrics.json
│   ├── errors/
│   └── confusion_matrix/
│
├── tests/
│   └── test_basic.py
│
├── requirements.txt
└── README.md
```

## 🧪 Run Tests

```bash
pytest
```

## 🎯 Impact

PetitionIQ aims to reduce manual petition sorting, identify urgent citizen grievances, highlight repeated complaints, and support faster and more organized grievance redressal.

**Built for HackNorth – Polar Edition | Problem Statement 1.3**