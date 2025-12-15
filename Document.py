# Document.py
from datetime import datetime

class Document:
    def __init__(self, titre, auteur, date, url, texte):
        self.titre = titre
        self.auteur = auteur
        self.date = date
        self.url = url
        self.texte = texte
        self.type = "Document"

    def __str__(self):
        return self.titre

    def getType(self):
        return self.type


class RedditDocument(Document):
    def __init__(self, titre, auteur, date, url, texte, nb_comments):
        super().__init__(titre, auteur, date, url, texte)
        self.nb_comments = nb_comments
        self.type = "Reddit"

    def __str__(self):
        return f"[Reddit] {self.titre} ({self.nb_comments} commentaires)"


class ArxivDocument(Document):
    def __init__(self, titre, auteurs, date, url, texte):
        super().__init__(titre, auteurs[0], date, url, texte)
        self.co_auteurs = auteurs
        self.type = "Arxiv"

    def __str__(self):
        return f"[Arxiv] {self.titre} ({len(self.co_auteurs)} auteurs)"
