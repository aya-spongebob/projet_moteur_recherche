from flask import Flask, render_template, request
from datetime import datetime

from Corpus import Corpus
from SearchEngine import SearchEngine
from SourceComparison import SourceComparison

app = Flask(__name__)

FULL_CORPUS = Corpus("Corpus")
FULL_CORPUS.load("data/corpus.csv")

def parse_date(s):
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except:
        return None

def get_doc_type(doc):
    t = str(doc.getType()).strip().lower()
    if "reddit" in t:
        return "reddit"
    if "arxiv" in t:
        return "arxiv"
    return "other"

def build_filtered_corpus(source_filter="all", author_filter="all", date_from="", date_to=""):
    df = parse_date(date_from) if date_from else None
    dt = parse_date(date_to) if date_to else None

    temp = Corpus("Filtre")
    for _, doc in FULL_CORPUS.id2doc.items():
        t = get_doc_type(doc)
        if source_filter != "all" and t != source_filter:
            continue

        a = str(doc.auteur)
        if author_filter != "all" and a != author_filter:
            continue

        d = parse_date(str(doc.date))
        if df and d and d < df:
            continue
        if dt and d and d > dt:
            continue
        if df and not d:
            continue
        if dt and not d:
            continue

        temp.add_document(doc)

    return temp

def trend_by_year(corpus, word):
    word = (word or "").strip().lower()
    if word == "":
        return [], [], []

    years = {}
    years_r = {}
    years_a = {}

    for _, doc in corpus.id2doc.items():
        d = parse_date(str(doc.date))
        if not d:
            continue
        y = d.year
        text = corpus.nettoyer_texte(doc.texte)
        c = text.split().count(word)

        years[y] = years.get(y, 0) + c
        t = get_doc_type(doc)
        if t == "reddit":
            years_r[y] = years_r.get(y, 0) + c
        elif t == "arxiv":
            years_a[y] = years_a.get(y, 0) + c

    ys = sorted(set(list(years.keys()) + list(years_r.keys()) + list(years_a.keys())))
    global_rows = [(y, years.get(y, 0)) for y in ys]
    reddit_rows = [(y, years_r.get(y, 0)) for y in ys]
    arxiv_rows = [(y, years_a.get(y, 0)) for y in ys]
    return global_rows, reddit_rows, arxiv_rows

@app.route("/", methods=["GET", "POST"])
def index():
    authors_list = sorted(list(FULL_CORPUS.authors.keys()))

    source_filter = request.form.get("source_filter", "all")
    author_filter = request.form.get("author_filter", "all")
    date_from = request.form.get("date_from", "")
    date_to = request.form.get("date_to", "")

    top_n = request.form.get("top_n", "10")
    try:
        top_n = int(top_n)
    except:
        top_n = 10
    if top_n < 1:
        top_n = 1
    if top_n > 50:
        top_n = 50

    query = request.form.get("query", "").strip()
    topk = request.form.get("topk", "5")
    try:
        topk = int(topk)
    except:
        topk = 5
    if topk < 1:
        topk = 1
    if topk > 200:
        topk = 200

    trend_word = request.form.get("trend_word", "").strip()

    filtered = build_filtered_corpus(source_filter, author_filter, date_from, date_to)

    count_total = filtered.ndoc
    count_reddit = sum(1 for _, d in filtered.id2doc.items() if get_doc_type(d) == "reddit")
    count_arxiv = sum(1 for _, d in filtered.id2doc.items() if get_doc_type(d) == "arxiv")

    comparison = SourceComparison(filtered)
    common_words, reddit_words, arxiv_words = comparison.compare(top_n=top_n)

    engine = SearchEngine(filtered)
    results = None
    if query != "":
        results = engine.search(query, top_k=topk)

    global_trend, reddit_trend, arxiv_trend = trend_by_year(filtered, trend_word)

    return render_template(
        "index.html",
        authors_list=authors_list,
        source_filter=source_filter,
        author_filter=author_filter,
        date_from=date_from,
        date_to=date_to,
        top_n=top_n,
        topk=topk,
        query=query,
        trend_word=trend_word,
        count_total=count_total,
        count_reddit=count_reddit,
        count_arxiv=count_arxiv,
        common_words=common_words.head(top_n),
        reddit_words=reddit_words.head(top_n),
        arxiv_words=arxiv_words.head(top_n),
        results=results,
        global_trend=global_trend,
        reddit_trend=reddit_trend,
        arxiv_trend=arxiv_trend
    )

if __name__ == "__main__":
    app.run(debug=True)
