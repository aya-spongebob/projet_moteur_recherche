# main.py
from Document import RedditDocument, ArxivDocument
from Corpus import Corpus
from SearchEngine import SearchEngine

corpus = Corpus("Mon premier corpus")

doc1 = RedditDocument(
    titre="Climate change discussion",
    auteur="user123",
    date="2024-01-01",
    url="https://reddit.com",
    texte="Climate change is a global issue.\nPeople discuss climate policies.",
    nb_comments=15
)

doc2 = ArxivDocument(
    titre="Climate models",
    auteurs=["Smith", "Johnson"],
    date="2023-10-10",
    url="https://arxiv.org",
    texte="This paper studies climate models and climate predictions."
)

corpus.add_document(doc1)
corpus.add_document(doc2)

print(corpus)

# TD6 - search
print("\n--- TD6 search('climate') ---")
print(corpus.search("climate"))

# TD6 - concorde
print("\n--- TD6 concorde('climate', context_size=20) ---")
df_conc = corpus.concorde("climate", context_size=20)
print(df_conc.head(10).to_string(index=False))

# TD6 - stats
print("\n--- TD6 stats(top_n=5) ---")
corpus.stats(top_n=5)

# moteur simple
print("\n--- Moteur simple: query='climate models' ---")
res = corpus.moteur_recherche_simple("climate models", top_k=5)
for doc_id, score, doc in res:
    print(doc_id, score, doc, doc.getType())

# sauvegarde
corpus.save("data/corpus.csv")

# TD7 - engine


engine = SearchEngine(corpus)

requete = input("Entrez votre requête : ")
resultats = engine.search(requete, top_k=5)

print("\nRésultats de la recherche :")
print(resultats.to_string(index=False))

from SourceComparison import SourceComparison

comparison = SourceComparison(corpus)

common_words, reddit_words, arxiv_words = comparison.compare(top_n=10)

print("\n--- Mots fréquents dans les deux sources ---")
print(common_words.to_string(index=False))

print("\n--- Mots spécifiques Reddit ---")
print(reddit_words.to_string(index=False))

print("\n--- Mots spécifiques Arxiv ---")
print(arxiv_words.to_string(index=False))
