import random

NUM_QUERIES = 50
EXTRA_DOC_RATE = 0.002

random.seed(42)

qrels = {}
with open("data/dev.qrels") as file:
    for line in file:
        query_id, _, doc_id, grade = line.split()
        if query_id not in qrels:
            qrels[query_id] = {}
        qrels[query_id][doc_id] = int(grade)

queries = {}
with open("data/queries.tsv") as file:
    for line in file:
        query_id, text = line.rstrip("\n").split("\t", 1)
        queries[query_id] = text

candidates = []
for query_id in qrels:
    if query_id in queries and 3 in qrels[query_id].values():
        candidates.append(query_id)
candidates.sort()
sample_ids = random.sample(candidates, NUM_QUERIES)

judged_docs = set()
with open("data/sample_queries.tsv", "w") as file:
    for query_id in sample_ids:
        file.write(query_id + "\t" + queries[query_id] + "\n")

with open("data/sample.qrels", "w") as file:
    for query_id in sample_ids:
        for doc_id, grade in qrels[query_id].items():
            file.write(f"{query_id} 0 {doc_id} {grade}\n")
            judged_docs.add(doc_id)

count = 0
with open("data/collection.trec") as file, open("data/sample_collection.trec", "w") as out:
    for line in file:
        doc_id = line.split("\t", 1)[0]
        if doc_id in judged_docs or random.random() < EXTRA_DOC_RATE:
            out.write(line)
            count += 1

print(f"{NUM_QUERIES} queries, {len(judged_docs)} judged docs, {count} docs in sample")
