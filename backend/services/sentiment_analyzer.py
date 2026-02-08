"""
Sentiment Analysis Service (rule-based)
French financial sentiment analysis with phrase-by-phrase scoring
"""

from typing import List, Dict
import pandas as pd
import re
import unicodedata


class SentimentAnalyzer:
    """
    Rule-based Sentiment Analyzer for French Financial News
    """

    def __init__(
        self,
        model_name: str = "rule-based",
        max_length: int = 256,
        batch_size: int = 16
    ):
        """Initialize rule-based lexicons"""
        self.model_name = model_name
        self.max_length = max_length
        self.batch_size = batch_size

        # Core lexicons (accent-stripped, lowercase)
        self.positive_terms = set([
            "hausse", "augmentation", "croissance", "progression", "gain",
            "benefice", "profit", "succes", "amelioration", "record",
            "positif", "optimiste", "fort", "solide", "robuste",
            "developpement", "expansion", "opportunite", "excellence",
            "dividende", "recompense", "distinction", "partenariat",
            "acquisition", "lancement", "financement", "soutien", "investissement"
        ])

        self.negative_terms = set([
            "baisse", "chute", "diminution", "perte", "deficit",
            "crise", "probleme", "difficulte", "risque", "inquietude",
            "negatif", "pessimiste", "faible", "recul", "declin",
            "echec", "menace", "tension", "incertitude", "retard",
            "litige", "sanction", "amende", "fraude", "dette",
            "degradation", "deterioration", "suspension", "gel", "arret",
            "fermeture"
        ])

        self.positive_phrases = [
            "resultats en hausse",
            "benefice net",
            "chiffre d affaires en hausse",
            "bonne performance",
            "forte croissance",
            "accord de financement",
            "financement obtenu"
        ]

        self.negative_phrases = [
            "mise en demeure",
            "resultats en baisse",
            "baisse du chiffre d affaires",
            "forte baisse",
            "avertissement sur resultats",
            "perte nette"
        ]

        self.negations = set([
            "ne", "pas", "jamais", "aucun", "sans", "ni"
        ])

        self.intensifiers = set([
            "tres", "fortement", "nettement", "significativement",
            "largement", "forte", "fort", "considere", "important"
        ])

        self.diminishers = set([
            "peu", "legerement", "faiblement", "moderement", "relativement"
        ])

    def _normalize_text(self, text: str) -> str:
        """Lowercase and strip accents for robust matching"""
        text = text.lower().strip()
        text = unicodedata.normalize("NFD", text)
        text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
        return text

    def split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences for phrase-by-phrase analysis"""
        if not text or pd.isna(text):
            return []

        # Simple sentence splitter for French text
        # Split on . ! ? followed by space or end
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        return [s.strip() for s in sentences if s.strip()]

    def _predict_batch(self, texts: List[str]) -> List[Dict]:
        """Rule-based scoring for a batch of texts"""
        return [self.analyze_text(text) for text in texts]

    def _predict(self, texts: List[str]) -> List[Dict]:
        """Run batched inference for a list of texts"""
        results: List[Dict] = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            results.extend(self._predict_batch(batch))
        return results

    def analyze_text(self, text: str) -> Dict:
        """
        Analyze sentiment using rule-based lexicon
        Returns: {
            "label": "positive|neutral|negative",
            "score": float (confidence),
            "scores": {"positive": float, "neutral": float, "negative": float}
        }
        """
        if not text or pd.isna(text):
            return {
                "label": "neutral",
                "score": 1.0,
                "scores": {"positive": 0.0, "neutral": 1.0, "negative": 0.0}
            }

        normalized = self._normalize_text(text)

        pos = 0.0
        neg = 0.0

        # Phrase-level patterns
        for phrase in self.positive_phrases:
            if phrase in normalized:
                pos += 1.5
        for phrase in self.negative_phrases:
            if phrase in normalized:
                neg += 1.5

        tokens = re.findall(r"[a-z0-9]+", normalized)
        for i, tok in enumerate(tokens):
            if tok not in self.positive_terms and tok not in self.negative_terms:
                continue

            weight = 1.0
            window = tokens[max(0, i - 3):i]
            if any(w in self.intensifiers for w in window):
                weight *= 1.5
            if any(w in self.diminishers for w in window):
                weight *= 0.6
            if any(w in self.negations for w in window):
                weight *= -1.0

            if tok in self.positive_terms:
                if weight >= 0:
                    pos += weight
                else:
                    neg += -weight
            else:
                if weight >= 0:
                    neg += weight
                else:
                    pos += -weight

        total = pos + neg
        if total <= 0:
            score = 0.0
        else:
            score = (pos - neg) / total

        if score > 0.2:
            label = "positive"
        elif score < -0.2:
            label = "negative"
        else:
            label = "neutral"

        scores = {
            "positive": max(score, 0.0),
            "negative": max(-score, 0.0),
            "neutral": 1.0 - abs(score)
        }

        confidence = max(scores.values())

        return {
            "label": label,
            "score": float(round(confidence, 4)),
            "scores": {
                "negative": float(round(scores["negative"], 4)),
                "neutral": float(round(scores["neutral"], 4)),
                "positive": float(round(scores["positive"], 4))
            }
        }

    def analyze_phrases(self, text: str) -> List[Dict]:
        """
        Analyze text phrase by phrase
        Returns list of {
            "phrase": str,
            "sentiment": str,
            "score": float,
            "scores": dict
        }
        """
        sentences = self.split_into_sentences(text)
        if not sentences:
            return []

        filtered = [s for s in sentences if len(s) >= 5]
        if not filtered:
            return []

        sentiments = self._predict(filtered)
        results = []
        for sentence, sentiment in zip(filtered, sentiments):
            results.append({
                "phrase": sentence,
                "sentiment": sentiment["label"],
                "score": sentiment["score"],
                "scores": sentiment["scores"]
            })

        return results

    def analyze_article(self, article_data: Dict) -> Dict:
        """
        Comprehensive article analysis with phrase-by-phrase and overall sentiment

        Args:
            article_data: Dict with keys like title, description, snippet, etc.

        Returns:
            {
                "phrases": List[Dict],  # phrase-by-phrase analysis
                "overall_sentiment": {
                    "label": str,
                    "score": float,
                    "scores": dict,
                    "weighted_score": float  # -1 to +1
                },
                "metadata": {
                    "total_phrases": int,
                    "positive_phrases": int,
                    "neutral_phrases": int,
                    "negative_phrases": int
                }
            }
        """
        # Combine all text fields
        text_parts = []

        # Priority order: title, description, snippet
        for field in ['title', 'description', 'snippet']:
            if field in article_data and article_data[field] and not pd.isna(article_data[field]):
                text_parts.append(str(article_data[field]))

        full_text = " ".join(text_parts)

        if not full_text.strip():
            return {
                "phrases": [],
                "overall_sentiment": {
                    "label": "neutral",
                    "score": 1.0,
                    "scores": {"positive": 0.0, "neutral": 1.0, "negative": 0.0},
                    "weighted_score": 0.0
                },
                "metadata": {
                    "total_phrases": 0,
                    "positive_phrases": 0,
                    "neutral_phrases": 0,
                    "negative_phrases": 0
                }
            }

        # Phrase-by-phrase analysis
        phrases = self.analyze_phrases(full_text)

        # Overall sentiment (analyze full text)
        overall = self.analyze_text(full_text)

        # Calculate weighted score (-1 to +1)
        weighted_score = (
            overall["scores"]["positive"] - overall["scores"]["negative"]
        )
        overall["weighted_score"] = weighted_score

        # Metadata
        metadata = {
            "total_phrases": len(phrases),
            "positive_phrases": sum(1 for p in phrases if p["sentiment"] == "positive"),
            "neutral_phrases": sum(1 for p in phrases if p["sentiment"] == "neutral"),
            "negative_phrases": sum(1 for p in phrases if p["sentiment"] == "negative")
        }

        return {
            "phrases": phrases,
            "overall_sentiment": overall,
            "metadata": metadata
        }

    def compute_daily_sentiment_score(
        self,
        articles: List[Dict],
        company_name: str,
        date: str
    ) -> Dict:
        """
        Compute aggregated daily sentiment score for a company

        Args:
            articles: List of article sentiment results for a specific company and date
            company_name: Name of the company
            date: Date string (YYYY-MM-DD)

        Returns:
            {
                "company": str,
                "date": str,
                "article_count": int,
                "average_sentiment": float,  # -1 to +1
                "sentiment_distribution": {
                    "positive": int,
                    "neutral": int,
                    "negative": int
                },
                "confidence": float
            }
        """
        if not articles:
            return {
                "company": company_name,
                "date": date,
                "article_count": 0,
                "average_sentiment": 0.0,
                "sentiment_distribution": {
                    "positive": 0,
                    "neutral": 0,
                    "negative": 0
                },
                "confidence": 0.0
            }

        # Calculate average weighted score
        weighted_scores = [a["overall_sentiment"]["weighted_score"] for a in articles]
        average_sentiment = sum(weighted_scores) / len(weighted_scores)

        # Count sentiment distribution
        distribution = {
            "positive": sum(1 for a in articles if a["overall_sentiment"]["label"] == "positive"),
            "neutral": sum(1 for a in articles if a["overall_sentiment"]["label"] == "neutral"),
            "negative": sum(1 for a in articles if a["overall_sentiment"]["label"] == "negative")
        }

        # Calculate confidence (average of all confidence scores)
        confidence_scores = [a["overall_sentiment"]["score"] for a in articles]
        average_confidence = sum(confidence_scores) / len(confidence_scores)

        return {
            "company": company_name,
            "date": date,
            "article_count": len(articles),
            "average_sentiment": round(average_sentiment, 4),
            "sentiment_distribution": distribution,
            "confidence": round(average_confidence, 4)
        }


# Global instance (singleton pattern)
_sentiment_analyzer = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get or create the global sentiment analyzer instance"""
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer
