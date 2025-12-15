import numpy as np
import pandas as pd
from math import log, sqrt

class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.vocab = {}
        self.mat_tf = None
        self.mat_tfidf = None

        self.build_vocab()
        self.build_tf_matrix()
        self.build_tfidf_matrix()

    def build_vocab(self):
        vocab_set = set()

        for _, doc in self.corpus.id2doc.items():
            words = self.corpus.nettoyer_texte(doc.texte).split()
            vocab_set.update(words)

        vocab_list = sorted(vocab_set)

        for i, w in enumerate(vocab_list):
            self.vocab[w] = {"id": i, "tf_total": 0, "df": 0}

    def build_tf_matrix(self):
        n_docs = self.corpus.ndoc
        n_words = len(self.vocab)

        self.mat_tf = np.zeros((n_docs, n_words))

        for doc_id, doc in self.corpus.id2doc.items():
            words = self.corpus.nettoyer_texte(doc.texte).split()
            seen = set()

            for w in words:
                if w in self.vocab:
                    j = self.vocab[w]["id"]
                    self.mat_tf[doc_id, j] += 1
                    self.vocab[w]["tf_total"] += 1
                    seen.add(w)

            for w in seen:
                self.vocab[w]["df"] += 1

    def build_tfidf_matrix(self):
        n_docs = self.corpus.ndoc
        n_words = len(self.vocab)

        self.mat_tfidf = np.zeros((n_docs, n_words))

        for w, info in self.vocab.items():
            j = info["id"]
            df = info["df"]

            if df > 0:
                idf = log(n_docs / df)
                for i in range(n_docs):
                    self.mat_tfidf[i, j] = self.mat_tf[i, j] * idf

    def cosine_similarity(self, v1, v2):
        num = np.dot(v1, v2)
        den = sqrt(np.dot(v1, v1)) * sqrt(np.dot(v2, v2))
        if den == 0:
            return 0
        return num / den

    def search(self, query, top_k=5):
        q_vec = np.zeros(len(self.vocab))
        words = self.corpus.nettoyer_texte(query).split()

        for w in words:
            if w in self.vocab:
                q_vec[self.vocab[w]["id"]] += 1

        scores = []
        for doc_id in range(self.corpus.ndoc):
            score = self.cosine_similarity(q_vec, self.mat_tfidf[doc_id])
            scores.append((doc_id, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        scores = scores[:top_k]

        data = []
        for doc_id, score in scores:
            doc = self.corpus.id2doc[doc_id]
            data.append([doc_id, doc.titre, doc.getType(), score])

        return pd.DataFrame(data, columns=["doc_id", "titre", "source", "score"])
