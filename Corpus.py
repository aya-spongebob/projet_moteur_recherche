# Corpus.py
import pandas as pd

class Corpus:
    def __init__(self, nom):
        self.nom = nom
        self.authors = {}
        self.id2doc = {}
        self.ndoc = 0
        self.naut = 0

    def add_document(self, document):
        self.id2doc[self.ndoc] = document

        auteur = document.auteur
        if auteur not in self.authors:
            from Author import Author
            self.authors[auteur] = Author(auteur)
            self.naut += 1

        self.authors[auteur].add(self.ndoc, document)
        self.ndoc += 1

    def __repr__(self):
        return f"Corpus {self.nom} : {self.ndoc} documents, {self.naut} auteurs"

    def save(self, filepath):
        data = []
        for i, doc in self.id2doc.items():
            data.append([i, doc.titre, doc.auteur, doc.date, doc.url, doc.texte, doc.getType()])
        df = pd.DataFrame(data, columns=["id", "titre", "auteur", "date", "url", "texte", "type"])
        df.to_csv(filepath, sep="\t", index=False)

    def load(self, filepath):
        df = pd.read_csv(filepath, sep="\t")
        return df
