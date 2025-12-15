# Corpus.py
import re
import pandas as pd

class Corpus:
    def __init__(self, nom):
        self.nom = nom
        self.authors = {}
        self.id2doc = {}
        self.ndoc = 0
        self.naut = 0

        # cache pour TD6 (chaine concaténée construite une seule fois)
        self._full_text = None

        # tableau de fréquences (optionnel, construit par stats)
        self.freq = None

    def add_document(self, document):
        self.id2doc[self.ndoc] = document

        auteur = document.auteur
        if auteur not in self.authors:
            from Author import Author
            self.authors[auteur] = Author(auteur)
            self.naut += 1

        self.authors[auteur].add(self.ndoc, document)
        self.ndoc += 1

        # si on ajoute un doc, il faut invalider le cache texte
        self._full_text = None

    def __repr__(self):
        return f"Corpus {self.nom} : {self.ndoc} documents, {self.naut} auteurs"

    # ---------- TD3/TD4 : save / load ----------
    def save(self, filepath):
        data = []
        for i, doc in self.id2doc.items():
            data.append([i, doc.titre, doc.auteur, doc.date, doc.url, doc.texte, doc.getType()])
        df = pd.DataFrame(data, columns=["id", "titre", "auteur", "date", "url", "texte", "type"])
        df.to_csv(filepath, sep="\t", index=False)

    def load(self, filepath):
        df = pd.read_csv(filepath, sep="\t")
        return df

    # ---------- TD6 : outils texte ----------
    def _build_full_text_once(self):
    
        if self._full_text is None:
            textes = []
            for _, doc in self.id2doc.items():
                if doc.texte:
                    textes.append(doc.texte.replace("\n", " "))
            self._full_text = " ".join(textes)
        return self._full_text

    def search(self, keyword):

        text = self._build_full_text_once()
        if not keyword or not keyword.strip():
            return []

        # on cherche le keyword en "mot" (limites) sans être trop strict
        pattern = re.compile(rf".{{0,40}}\b{re.escape(keyword)}\b.{{0,40}}", re.IGNORECASE)
        return pattern.findall(text)

    def concorde(self, expression, context_size=30):

        text = self._build_full_text_once()
        if not expression or not expression.strip():
            return pd.DataFrame(columns=["contexte_gauche", "motif", "contexte_droit"])

        pattern = re.compile(rf"{re.escape(expression)}", re.IGNORECASE)

        rows = []
        for m in pattern.finditer(text):
            start = max(0, m.start() - context_size)
            end = min(len(text), m.end() + context_size)

            left = text[start:m.start()]
            motif = text[m.start():m.end()]
            right = text[m.end():end]

            rows.append([left, motif, right])

        return pd.DataFrame(rows, columns=["contexte_gauche", "motif", "contexte_droit"])

    def nettoyer_texte(self, s):
 
        if s is None:
            return ""

        s = s.lower()
        s = s.replace("\n", " ")
        s = re.sub(r"\d+", " ", s)               # enlever chiffres
        s = re.sub(r"[^a-z\s]", " ", s)          # garder lettres a-z + espaces (anglais)
        s = re.sub(r"\s+", " ", s).strip()       # espaces multiples
        return s

    def stats(self, top_n=10):

        tf = {}   # term frequency (occurrences)
        df = {}   # document frequency (#docs contenant le mot)

        for _, doc in self.id2doc.items():
            cleaned = self.nettoyer_texte(doc.texte)
            words = cleaned.split()

            # pour TF
            for w in words:
                tf[w] = tf.get(w, 0) + 1

            # pour DF : compter une seule fois par doc
            seen = set(words)
            for w in seen:
                df[w] = df.get(w, 0) + 1

        vocab_size = len(tf)

        # DataFrame freq
        data = []
        for w, occ in tf.items():
            data.append([w, occ, df.get(w, 0)])
        self.freq = pd.DataFrame(data, columns=["word", "tf", "df"]).sort_values("tf", ascending=False)

        # afficher
        print(f"Nombre de mots différents (vocabulaire) : {vocab_size}")
        print(f"Top {top_n} mots les plus fréquents :")
        print(self.freq.head(top_n).to_string(index=False))

        return self.freq

    # ---------- Moteur simple (v2) ----------
    def moteur_recherche_simple(self, query, top_k=5):
   
        q = self.nettoyer_texte(query)
        q_words = q.split()
        if not q_words:
            return []

        results = []
        for doc_id, doc in self.id2doc.items():
            text = self.nettoyer_texte(doc.texte)
            score = 0
            for w in q_words:
                score += text.split().count(w)
            if score > 0:
                results.append((doc_id, score, doc))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]