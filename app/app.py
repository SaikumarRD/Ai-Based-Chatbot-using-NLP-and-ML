# ============================================
# AI COLLEGE ADMISSION CHATBOT (FINAL VERSION)
# ============================================

import streamlit as st
import json
import random
import pandas as pd
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

# ============================================
# PAGE CONFIG
# ============================================

st.set_page_config(page_title="College Admission Chatbot", layout="wide")

# ============================================
# LOAD DATA
# ============================================

with open("../dataset/intents.json") as file:
    data = json.load(file)

# ============================================
# PREPROCESS DATA
# ============================================

patterns = []
tags = []

for intent in data["intents"]:
    for pattern in intent["patterns"]:
        patterns.append(pattern.lower())
        tags.append(intent["tag"])

df = pd.DataFrame({
    "text": patterns,
    "tag": tags
})

# ============================================
# NLP MODEL
# ============================================

vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1,2))
X = vectorizer.fit_transform(df["text"])
y = df["tag"]

model = MultinomialNB()
model.fit(X, y)

# ============================================
# KEYWORD FALLBACK (VERY IMPORTANT)
# ============================================

# keyword_map = {
#    "course": "courses",
#    "courses": "courses",
#    "fee": "fees",
#    "fees": "fees",
#    "eligibility": "eligibility",
#    "hostel": "hostel",
#    "facility": "facilities",
#    "facilities": "facilities",
#    "contact": "contact",
#    "number": "contact",
#    "address": "location",
#    "location": "location",
#    "website": "website"
#}

# ============================================

keyword_map = {
    # Basic Interaction
    "hi": "greeting",
    "hello": "greeting",
    "hey": "greeting",
    "morning": "greeting",
    "afternoon": "greeting",
    "evening": "greeting",
    "bye": "goodbye",
    "goodbye": "goodbye",
    "exit": "goodbye",
    "quit": "goodbye",
    "thanks": "thanks",
    "thank": "thanks",
    "help": "help",
    "options": "help",

    # Admissions & Eligibility
    "admission": "admission",
    "apply": "admission",
    "apply": "admission",
    "joining": "admission",
    "eligibility": "eligibility",
    "eligible": "eligibility",
    "criteria": "eligibility",
    "qualification": "eligibility",
    "12th": "eligibility",
    "documents": "admission_documents",
    "certificates": "admission_documents",
    "deadline": "last_date",
    "last": "last_date",
    "age": "age_limit",

    # Courses & Academic
    "course": "courses",
    "courses": "courses",
    "programs": "courses",
    "degree": "courses",
    "bca": "bca_details",
    "bbm": "bbm_details",
    "bcom": "bcom_details",
    "duration": "duration",
    "years": "duration",
    "semester": "semester",
    "semesters": "semester",

    # Fees & Scholarship
    "fee": "fees",
    "fees": "fees",
    "tuition": "fees",
    "payment": "fee_payment",
    "pay": "fee_payment",
    "scholarship": "scholarship",
    "financial": "scholarship",

    # Facilities & Campus Life
    "hostel": "hostel",
    "accommodation": "hostel",
    "stay": "hostel",
    "facility": "facilities",
    "facilities": "facilities",
    "campus": "facilities",
    "library": "library",
    "books": "library",
    "lab": "computer_lab",
    "computer": "computer_lab",
    "wifi": "wifi",
    "internet": "wifi",
    "canteen": "canteen",
    "food": "canteen",
    "transport": "transport",
    "bus": "transport",
    "sports": "sports",
    "games": "sports",
    "events": "events",
    "fest": "events",

    # Exams & Careers
    "exam": "exam",
    "exams": "exam",
    "result": "result",
    "results": "result",
    "placement": "placement",
    "job": "placement",
    "jobs": "placement",
    "internship": "internship",
    "training": "internship",
    "backlog": "backlog",
    "failed": "backlog",

    # Contact & Info
    "contact": "contact",
    "number": "contact",
    "phone": "contact",
    "mobile": "contact",
    "address": "location",
    "location": "location",
    "where": "location",
    "directions": "location",
    "website": "website",
    "site": "website",
    "about": "about_college",
    "info": "about_college",
    "timing": "college_timing",
    "hours": "college_timing",
    "holiday": "holiday",
    "holidays": "holiday",
    
    # Staff & Management
    "principal": "principal",
    "staff": "staff",
    "faculty": "staff",
    "teachers": "staff",
    "university": "university"
}

# ============================================
# CHATBOT FUNCTION
# ============================================

def chatbot_response(user_input):

    user_input = user_input.lower()

    # 🔥 KEYWORD MATCH FIRST
    for word in user_input.split():
        if word in keyword_map:
            tag = keyword_map[word]
            for intent in data["intents"]:
                if intent["tag"] == tag:
                    return random.choice(intent["responses"])

    # 🔥 ML PREDICTION
    input_vec = vectorizer.transform([user_input])
    probs = model.predict_proba(input_vec)
    max_prob = probs.max()

    tag = model.predict(input_vec)[0]

    if max_prob < 0.5:
        return "🤖 Sorry, I didn’t understand. Please ask about courses, fees, eligibility, hostel, or contact details."

    for intent in data["intents"]:
        if intent["tag"] == tag:
            return random.choice(intent["responses"])

    return "Sorry, something went wrong."

# ============================================
# UI
# ============================================

st.title("🎓 College Admission Chatbot")
st.markdown("### Vivekanand Institute of Management Assistant")

# HELP SECTION
st.info("""
🤖 I can help you with:
- Courses offered
- Fee structure
- Eligibility criteria
- Admission process
- Hostel & facilities
- College location
- Contact details
- Website information

👉 Try asking:
"Courses", "Fees", "Eligibility", "Hostel", "Contact number"
""")

# CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# INPUT
user_input = st.chat_input("Ask your question...")

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    response = chatbot_response(user_input)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    # ============================================
    # TYPING ANIMATION
    # ============================================

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_text = ""

        for char in response:
            full_text += char
            placeholder.markdown(full_text + "▌")
            time.sleep(0.01)

        placeholder.markdown(full_text)

# FOOTER
st.markdown("---")
st.markdown("💡 *AI-Based College Admission Chatbot using NLP & Machine Learning*")