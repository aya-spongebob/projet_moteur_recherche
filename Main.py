from Document import RedditDocument, ArxivDocument
from Corpus import Corpus
from SearchEngine import SearchEngine
from SourceComparison import SourceComparison

corpus = Corpus("Mon premier corpus")

N = 20

for i in range(N):
    if i % 2 == 0:
        doc = RedditDocument(
            titre=f"Reddit post {i} about climate",
            auteur=f"user{i}",
            date="2024-01-01",
            url="https://reddit.com",
            texte=f"Climate change is a global issue. People discuss climate policies and energy transition. Post number {i}.",
            nb_comments=10 + i
        )
    else:
        doc = ArxivDocument(
            titre=f"Arxiv paper {i} on models",
            auteurs=[f"Author{i}", f"CoAuthor{i}"],
            date="2023-10-10",
            url="https://arxiv.org",
            texte=f"This paper studies climate models and climate predictions with data and simulations. Paper number {i}."
        )

    corpus.add_document(doc)

print(corpus)
print("Nombre d'articles:", corpus.ndoc)

print("\n--- TD6 search('climate') ---")
print(corpus.search("climate")[:5])

print("\n--- TD6 concorde('climate', context_size=20) ---")
df_conc = corpus.concorde("climate", context_size=20)
print(df_conc.head(10).to_string(index=False))

print("\n--- TD6 stats(top_n=5) ---")
corpus.stats(top_n=5)

print("\n--- Moteur simple: query='climate models' ---")
res = corpus.moteur_recherche_simple("climate models", top_k=5)
for doc_id, score, doc in res:
    print(doc_id, score, doc, doc.getType())

corpus.save("data/corpus.csv")
print("\nCSV généré: data/corpus.csv")

engine = SearchEngine(corpus)

requete = input("\nEntrez votre requête : ")
resultats = engine.search(requete, top_k=5)

print("\nRésultats de la recherche :")
print(resultats.to_string(index=False))

comparison = SourceComparison(corpus)

common_words, reddit_words, arxiv_words = comparison.compare(top_n=10)

print("\n--- Mots fréquents dans les deux sources ---")
print(common_words.to_string(index=False))

print("\n--- Mots spécifiques Reddit ---")
print(reddit_words.to_string(index=False))

print("\n--- Mots spécifiques Arxiv ---")
print(arxiv_words.to_string(index=False))
