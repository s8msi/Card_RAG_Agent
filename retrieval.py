import os
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def load_chunks():
    chunks = []
    for filename in sorted(os.listdir(DATA_DIR)):
        if not filename.endswith(".md"):
            continue
        filepath = os.path.join(DATA_DIR, filename)
        with open(filepath, "r", encoding='utf-8') as f:
            content = f.read()

        sections = re.split(r"\n(?=## )", content)
        for section in sections:
            section = section.strip()
            if not section or section.startswith("# "):
                continue
            heading_match = re.match(r"## (.+)", section)
            heading = heading_match.group(1) if heading_match else "Untitled section"
            
            chunks.append({
                "source": filename,
                "heading": heading,
                "text": section
            })
    
    return chunks

class Retriever:
    def __init__(self):
        self.chunks = load_chunks()
        self.texts = [c["text"] for c in self.chunks]

        self.vectorizer = TfidfVectorizer(stop_words = "english", ngram_range = (1,2))
        self.chunk_vectors = self.vectorizer.fit_transform(self.texts)

    def search(self, query, k = 3):
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.chunk_vectors)[0]
        top_indices = np.argsort(similarities)[::-1][:k]
        results = []
        for idx in top_indices:
            results.append({
                "source": self.chunks[idx]["source"],
                "heading": self.chunks[idx]["heading"],
                "text": self.chunks[idx]["text"],
                "score": round(float(similarities[idx]), 3)
            })
        return results

if __name__ == "__main__":
    retriever = Retriever()
    query = "what happens if I miss a payment"
    print(f"Query: {query}\n")
    for r in retriever.search(query, k=3):
        print(f"[{r['score']}] {r['heading']}")