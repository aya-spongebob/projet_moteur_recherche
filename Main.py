# main.py
from Document import RedditDocument, ArxivDocument
from Corpus import Corpus

corpus = Corpus("Mon premier corpus")

doc1 = RedditDocument(
    titre="Climate change discussion",
    auteur="user123",
    date="2024-01-01",
    url="https://reddit.com",
    texte="Climate change is a global issue.",
    nb_comments=15
)

doc2 = ArxivDocument(
    titre="Climate models",
    auteurs=["Smith", "Johnson"],
    date="2023-10-10",
    url="https://arxiv.org",
    texte="This paper studies climate models."
)

corpus.add_document(doc1)
corpus.add_document(doc2)

print(corpus)

for doc_id, doc in corpus.id2doc.items():
    print(doc_id, doc, doc.getType())

corpus.save("data/corpus.csv")
