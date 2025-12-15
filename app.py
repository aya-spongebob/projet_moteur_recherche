import pandas as pd
from flask import Flask, render_template, request

from Corpus import Corpus
from Document import RedditDocument, ArxivDocument
from SearchEngine import SearchEngine

app = Flask(__name__)

def build_corpus_from_csv(path="data/corpus.csv"):
    corpus = Corpus("Corpus")
    df = pd.read_csv(path, sep="\t")

    for _, row in df.iterrows():
        doc_type = str(row["type"]).strip().lower()

        titre = str(row["titre"])
        auteur = str(row["auteur"])
        date = str(row["date"])
        url = str(row["url"])
        texte = str(row["texte"])

        if doc_type == "reddit":
            doc = RedditDocument(
                titre=titre,
                auteur=auteur,
                date=date,
                url=url,
                texte=texte,
                nb_comments=0
            )
        else:
            doc = ArxivDocument(
                titre=titre,
                auteurs=[auteur],
                date=date,
                url=url,
                texte=texte
            )

        corpus.add_document(doc)

    return corpus

corpus = build_corpus_from_csv("data/corpus.csv")
engine = SearchEngine(corpus)

@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        topk = int(request.form.get("topk", 5))

        if query != "":
            results = engine.search(query, top_k=topk)

    return render_template("index.html", results=results)

if __name__ == "__main__":
    app.run(debug=True)
