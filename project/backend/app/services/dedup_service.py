import hashlib
import re
import numpy as np
from typing import List, Dict, Optional
from app.config import settings


class ScriptDeduplicator:
    def __init__(self, threshold: float = None):
        self.threshold = threshold or settings.DEDUP_SIMILARITY_THRESHOLD

    @staticmethod
    def compute_content_hash(content: str) -> str:
        normalized = content.strip().lower()
        normalized = re.sub(r'\s+', '', normalized)
        return hashlib.sha256(normalized.encode('utf-8')).hexdigest()

    @staticmethod
    def _chinese_tokenize(text: str) -> List[str]:
        try:
            import jieba
            text = re.sub(r'[|:\-\s\|\+\*\#]+', ' ', text)
            text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', ' ', text)
            words = list(jieba.cut(text))
            return [w for w in words if len(w.strip()) > 1]
        except ImportError:
            text = re.sub(r'[|:\-\s\|\+\*\#\n\r]+', ' ', text)
            text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', ' ', text)
            return [w for w in text.split() if len(w.strip()) > 1]

    def compute_similarity(self, new_content: str, historical_contents: List[str]) -> Dict:
        if not historical_contents:
            return {"max_similarity": 0.0, "is_duplicate": False, "similar_scripts": []}

        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity

            all_texts = [new_content] + historical_contents
            vectorizer = TfidfVectorizer(tokenizer=self._chinese_tokenize, lowercase=True)
            tfidf_matrix = vectorizer.fit_transform(all_texts)

            if tfidf_matrix.shape[1] == 0:
                return {"max_similarity": 0.0, "is_duplicate": False, "similar_scripts": []}

            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]
            max_sim = float(np.max(similarities)) if len(similarities) > 0 else 0.0

            similar_items = []
            for idx, sim in enumerate(similarities):
                if sim >= self.threshold * 0.8:
                    similar_items.append({"index": idx, "similarity": round(float(sim), 4)})

            similar_items.sort(key=lambda x: x["similarity"], reverse=True)

            return {
                "max_similarity": round(max_sim, 4),
                "is_duplicate": max_sim >= self.threshold,
                "similar_scripts": similar_items[:3]
            }
        except Exception as e:
            return {
                "max_similarity": 0.0,
                "is_duplicate": False,
                "similar_scripts": [],
                "error": str(e)
            }


dedup_service = ScriptDeduplicator()
