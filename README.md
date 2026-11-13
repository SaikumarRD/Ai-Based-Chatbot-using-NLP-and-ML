# 🤖 AI-Based NLP & ML Chatbot

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

An intelligent, intent-based conversational agent built with **Natural Language Processing (NLP)** and **Machine Learning**. Initially designed as an automated College Admission Assistant, the underlying engine is modular and can be adapted to **any domain** (Customer Support, E-commerce, FAQs, Healthcare, and more) simply by updating the intents dataset.

---

## 📌 Project Overview

This project implements a hybrid conversational pipeline combining:
1. **Keyword-First Matching**: Rapid deterministic matching for high-frequency short queries.
2. **Machine Learning Classifier**: **TF-IDF Vectorization** + **Multinomial Naive Bayes** to predict user intent from variations in phrasing.
3. **Confidence Fallback Mechanism**: Filters out low-confidence predictions to prevent inaccurate responses.
4. **Interactive Interfaces**: 
   - Interactive conversational UI built with **Streamlit** (featuring real-time typing simulation).
   - Modern, futuristic **3D Minimalist Web Frontend** powered by Three.js and a Flask REST API.

---

## 🏗️ Architecture & Pipeline

```mermaid
flowchart TD
    A["👤 User Input Query"] --> B["Preprocessing (Lowercasing, Tokenization)"]
    B --> C{"Direct Keyword Match?"}
    C -- "Yes" --> D["Fetch Tag Response"]
    C -- "No" --> E["TF-IDF Vectorizer (Unigram + Bigram)"]
    E --> F["Multinomial Naive Bayes Classifier"]
    F --> G{"Confidence Score >= 0.5?"}
    G -- "Yes" --> D
    G -- "No" --> H["Fallback Message ('Sorry, I didn't understand...')"]
    D --> I["💬 Simulated Typing / Streamlit / 3D Web UI"]
    H --> I
```

### Why this approach?
- **TF-IDF (Term Frequency - Inverse Document Frequency)**: Gives higher weights to informative keywords while minimizing common stop words.
- **Multinomial Naive Bayes**: Highly efficient, lightweight, and effective for text classification on small-to-medium conversational datasets.
- **Hybrid Matching**: Catches quick single-word inputs instantly while delegating complex phrases to the probabilistic model.

---

## 📁 Repository Structure

```plaintext
Ai-Based-Chatbot-using-NLP-and-ML/
│
├── app/
│   ├── app.py                      # Original Streamlit chatbot application
│   └── intents.json                # Intent dataset copy for the Streamlit app
│
├── core/
│   └── chatbot_engine.py           # Domain-agnostic, reusable NLP & ML engine
│
├── dataset/
│   ├── intents.json                # Default admission intents dataset
│   └── domains/                    # Multi-domain templates (E-commerce, Support, etc.)
│
├── frontend/                       # Minimalist 3D Web UI (Three.js + Vanilla JS)
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── backend/
│   └── server.py                   # Lightweight Flask REST API for the 3D Web UI
│
├── AI-Based College Admission Chatbot using NLP and Machine Learning.ipynb
├── requirements.txt                # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/Ai-Based-Chatbot-using-NLP-and-ML.git
cd Ai-Based-Chatbot-using-NLP-and-ML
```

### 2. Set Up a Virtual Environment (Optional but Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Chatbot

#### Option A: Streamlit Interface
```bash
streamlit run app/app.py
```
*Opens automatically at `http://localhost:8501`.*

#### Option B: Minimalist 3D Web Interface
```bash
python backend/server.py
```
*Visit `http://localhost:5000` to interact with the responsive 3D animated assistant.*

---

## 🎯 How to Customize for Any Domain

You can easily adapt this chatbot to any use case without touching the ML code!

### Step 1: Prepare your `intents.json`
Structure your data with tags, sample query patterns, and candidate responses:

```json
{
  "intents": [
    {
      "tag": "shipping_policy",
      "patterns": [
        "How long does shipping take?",
        "When will my order arrive?",
        "Do you offer express delivery?",
        "Track package"
      ],
      "responses": [
        "Standard delivery takes 3-5 business days. Express delivery takes 24-48 hours.",
        "Orders are typically delivered within 3 to 5 business days."
      ]
    }
  ]
}
```

### Step 2: Load Your Custom Dataset
- In `app/app.py`: Point the file path to your custom `intents.json`.
- In the 3D Frontend: Use the domain switcher dropdown or upload your custom JSON directly in the interface.

---

## 🛠️ Tech Stack

- **Language**: Python 3.9+
- **Machine Learning & NLP**: `scikit-learn`, `pandas`, `numpy`
- **User Interface**: `Streamlit`, HTML5 / CSS3 / JavaScript
- **3D Graphics & Animations**: `Three.js`
- **Backend API**: `Flask`

---

## 🔮 Future Enhancements

- [x] Decouple domain data from the core ML pipeline.
- [x] Modern 3D interactive frontend with visual feedback.
- [ ] Speech-to-Text and Text-to-Speech voice interactions.
- [ ] Integration with Transformer-based models (BERT / LLM APIs) for zero-shot query understanding.
- [ ] Database persistence for conversation analytics and intent re-training.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE). Feel free to use, modify, and distribute it for personal, academic, or commercial projects.

