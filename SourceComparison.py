import pandas as pd
from math import log

class SourceComparison:
    def __init__(self, corpus):
        self.corpus = corpus

    def count_words(self, documents):
        counts = {}
        total = 0
        for doc in documents:
            words = self.corpus.nettoyer_texte(doc.texte).split()
            total += len(words)
            for w in words:
                counts[w] = counts.get(w, 0) + 1
        return counts, total

    def compare(self, top_n=20, min_tf=2):
        reddit_docs = []
        arxiv_docs = []

        for _, doc in self.corpus.id2doc.items():
            if doc.getType().lower() == "reddit":
                reddit_docs.append(doc)
            elif doc.getType().lower() == "arxiv":
                arxiv_docs.append(doc)

        counts_r, total_r = self.count_words(reddit_docs)
        counts_a, total_a = self.count_words(arxiv_docs)

        vocab = set(counts_r.keys()) | set(counts_a.keys())
        eps = 1e-9

        rows = []
        for w in vocab:
            tf_r = counts_r.get(w, 0)
            tf_a = counts_a.get(w, 0)

            if tf_r + tf_a < min_tf:
                continue

            p_r = tf_r / (total_r + eps)
            p_a = tf_a / (total_a + eps)

            score_r = log((p_r + eps) / (p_a + eps))
            score_a = log((p_a + eps) / (p_r + eps))

            rows.append([w, tf_r, tf_a, score_r, score_a])

        df = pd.DataFrame(
            rows,
            columns=["word", "tf_reddit", "tf_arxiv", "score_reddit", "score_arxiv"]
        )

        common = df.sort_values(by=["tf_reddit", "tf_arxiv"], ascending=False).head(top_n)
        reddit_specific = df.sort_values(by="score_reddit", ascending=False).head(top_n)
        arxiv_specific = df.sort_values(by="score_arxiv", ascending=False).head(top_n)

        return common, reddit_specific, arxiv_specific
