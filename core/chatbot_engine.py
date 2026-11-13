"""
Core Modular Chatbot Engine
Domain-Agnostic Natural Language Processing & Machine Learning Intent Classifier
"""

import json
import random
import re
from collections import defaultdict
from typing import Dict, Any, List, Optional
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB


class ChatbotEngine:
    """
    A lightweight, domain-agnostic intent classification engine.
    Combines intelligent keyword extraction with TF-IDF Vectorization and Multinomial Naive Bayes.
    """

    DEFAULT_STOP_WORDS = {
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", 
        "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being", 
        "below", "between", "both", "but", "by", "can", "cannot", "could", "couldn't", 
        "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", 
        "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", 
        "have", "haven't", "having", "he", "her", "here", "hers", "herself", "him", 
        "himself", "his", "how", "i", "if", "in", "into", "is", "isn't", "it", "its", 
        "itself", "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", 
        "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", 
        "ourselves", "out", "over", "own", "same", "she", "should", "shouldn't", "so", 
        "some", "such", "than", "that", "the", "their", "theirs", "them", "themselves", 
        "then", "there", "these", "they", "this", "those", "through", "to", "too", 
        "under", "until", "up", "very", "was", "wasn't", "we", "were", "weren't", 
        "what", "when", "where", "which", "while", "who", "whom", "why", "with", "won't", 
        "would", "wouldn't", "you", "your", "yours", "yourself", "yourselves", "tell", "give", "please"
    }

    def __init__(
        self, 
        intents_source: Optional[Any] = None, 
        confidence_threshold: Optional[float] = None,
        fallback_response: Optional[str] = None
    ):
        self.user_threshold = confidence_threshold
        self.default_fallback = fallback_response or (
            "🤖 I didn't quite catch that. Could you please rephrase or ask about specific topics?"
        )
        self.intents_data: Dict[str, Any] = {"intents": []}
        self.tag_to_responses: Dict[str, List[str]] = {}
        self.exact_patterns: Dict[str, str] = {}
        self.keyword_map: Dict[str, str] = {}
        self.num_classes: int = 0
        
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.model: Optional[MultinomialNB] = None
        self.is_trained: bool = False

        if intents_source:
            self.load_intents(intents_source)

    def load_intents(self, source: Any) -> bool:
        """
        Loads intents from a file path (str) or a Python dictionary.
        Trains the internal classifier automatically upon loading.
        """
        if isinstance(source, str):
            with open(source, "r", encoding="utf-8") as f:
                self.intents_data = json.load(f)
        elif isinstance(source, dict):
            self.intents_data = source
        else:
            raise ValueError("source must be a JSON filepath or a dictionary")

        return self._train()

    def _train(self) -> bool:
        """Trains the vectorizer and Naive Bayes classifier on the loaded dataset."""
        patterns: List[str] = []
        tags: List[str] = []
        self.tag_to_responses = {}
        self.exact_patterns = {}
        self.keyword_map = {}
        word_counts = defaultdict(lambda: defaultdict(int))

        for intent in self.intents_data.get("intents", []):
            tag = intent["tag"]
            responses = intent.get("responses", [])
            pattern_list = intent.get("patterns", [])
            
            self.tag_to_responses[tag] = responses

            # Add exact tag name and singular/plural variants
            clean_tag = re.sub(r'[^a-zA-Z0-9]', '', tag.lower())
            if clean_tag:
                self.keyword_map[clean_tag] = tag

            # Explicit keywords manually defined in intent
            if "keywords" in intent and isinstance(intent["keywords"], list):
                for kw in intent["keywords"]:
                    self.keyword_map[kw.strip().lower()] = tag

            for p in pattern_list:
                cleaned = p.strip().lower()
                if cleaned:
                    patterns.append(cleaned)
                    tags.append(tag)
                    self.exact_patterns[cleaned] = tag

                    tokens = [re.sub(r'[^a-zA-Z0-9]', '', w) for w in cleaned.split()]
                    # Single word patterns map directly to tag
                    if len(tokens) == 1 and tokens[0] not in self.DEFAULT_STOP_WORDS:
                        self.keyword_map[tokens[0]] = tag

                    for token in tokens:
                        if len(token) > 2 and token not in self.DEFAULT_STOP_WORDS:
                            word_counts[token][tag] += 1

        # Dominant word mapping: If a word points to a tag in >= 45% of cases and hasn't been set
        for word, tag_dist in word_counts.items():
            if word not in self.keyword_map:
                total = sum(tag_dist.values())
                top_tag, top_count = max(tag_dist.items(), key=lambda x: x[1])
                if top_count / total >= 0.45:
                    self.keyword_map[word] = top_tag

        unique_tags = list(set(tags))
        self.num_classes = len(unique_tags)

        if not patterns or self.num_classes < 2:
            self.is_trained = False
            return False

        df = pd.DataFrame({"text": patterns, "tag": tags})

        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        X = self.vectorizer.fit_transform(df["text"])
        y = df["tag"]

        self.model = MultinomialNB()
        self.model.fit(X, y)
        self.is_trained = True
        return True

    def get_effective_threshold(self) -> float:
        """Calculates an adaptive threshold based on the number of classes."""
        if self.user_threshold is not None:
            return self.user_threshold
        if self.num_classes > 0:
            # Baseline probability for random guess is 1 / num_classes
            # Require at least 2.0x uniform prior
            return max(0.04, min(0.35, 2.0 / self.num_classes))
        return 0.25

    def predict(self, user_input: str) -> Dict[str, Any]:
        """
        Predicts the intent and returns a response along with metadata (tag, confidence, method).
        """
        if not self.is_trained or not self.model or not self.vectorizer:
            return {
                "response": "Engine is not trained. Please load valid intents data.",
                "tag": "none",
                "confidence": 0.0,
                "method": "untrained"
            }

        cleaned_input = user_input.strip().lower()
        if not cleaned_input:
            return {
                "response": "Please enter a message.",
                "tag": "empty",
                "confidence": 1.0,
                "method": "rule"
            }

        # 1. Exact Pattern Match (Instant match)
        stripped_punct = re.sub(r'[^\w\s]', '', cleaned_input).strip()
        if cleaned_input in self.exact_patterns:
            tag = self.exact_patterns[cleaned_input]
            return {
                "response": random.choice(self.tag_to_responses[tag]),
                "tag": tag,
                "confidence": 1.0,
                "method": "exact"
            }
        if stripped_punct in self.exact_patterns:
            tag = self.exact_patterns[stripped_punct]
            return {
                "response": random.choice(self.tag_to_responses[tag]),
                "tag": tag,
                "confidence": 1.0,
                "method": "exact"
            }

        # 2. Direct Keyword Matching (Deterministic token pass)
        words = [re.sub(r'[^a-zA-Z0-9]', '', w) for w in cleaned_input.split()]
        for w in words:
            if w in self.keyword_map:
                tag = self.keyword_map[w]
                responses = self.tag_to_responses.get(tag, [])
                if responses:
                    return {
                        "response": random.choice(responses),
                        "tag": tag,
                        "confidence": 0.99,
                        "method": "keyword"
                    }

        # 3. Machine Learning Intent Classification
        input_vec = self.vectorizer.transform([cleaned_input])
        probs = self.model.predict_proba(input_vec)
        max_prob = float(probs.max())
        pred_tag = str(self.model.predict(input_vec)[0])

        threshold = self.get_effective_threshold()

        # 4. Fallback when probability is below confidence threshold
        if max_prob < threshold:
            return {
                "response": self.default_fallback,
                "tag": "fallback",
                "confidence": round(max_prob, 3),
                "method": "fallback"
            }

        responses = self.tag_to_responses.get(pred_tag, [])
        selected_response = random.choice(responses) if responses else self.default_fallback

        return {
            "response": selected_response,
            "tag": pred_tag,
            "confidence": round(max_prob, 3),
            "method": "ml"
        }
