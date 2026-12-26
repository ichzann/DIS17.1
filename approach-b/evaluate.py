import math
import sys

CUTOFF = 100


def read_qrels(path):
    qrels = {}
    with open(path) as file:
        for line in file:
            query_id, _, doc_id, grade = line.split()
            if query_id not in qrels:
                qrels[query_id] = {}
            qrels[query_id][doc_id] = int(grade)
    return qrels


def read_run(path):
    run = {}
    with open(path) as file:
        for line in file:
            query_id, _, doc_id, rank, score, _ = line.split()
            if query_id not in run:
                run[query_id] = []
            run[query_id].append((float(score), doc_id))
    for query_id in run:
        run[query_id].sort(reverse=True)
    return run


def ndcg(ranking, judgments):
    dcg = 0
    for position, doc_id in enumerate(ranking[:CUTOFF]):
        grade = judgments.get(doc_id, 0)
        dcg += (2 ** grade - 1) / math.log2(position + 2)

    best_grades = sorted(judgments.values(), reverse=True)[:CUTOFF]
    ideal_dcg = 0
    for position, grade in enumerate(best_grades):
        ideal_dcg += (2 ** grade - 1) / math.log2(position + 2)

    if ideal_dcg == 0:
        return 0
    return dcg / ideal_dcg


def recall(ranking, judgments):
    relevant = set()
    for doc_id, grade in judgments.items():
        if grade > 0:
            relevant.add(doc_id)
    if len(relevant) == 0:
        return 0
    found = 0
    for doc_id in ranking[:CUTOFF]:
        if doc_id in relevant:
            found += 1
    return found / len(relevant)


qrels = read_qrels(sys.argv[1])
run = read_run(sys.argv[2])

ndcg_scores = []
recall_scores = []
for query_id in qrels:
    ranking = []
    for score, doc_id in run.get(query_id, []):
        ranking.append(doc_id)
    ndcg_scores.append(ndcg(ranking, qrels[query_id]))
    recall_scores.append(recall(ranking, qrels[query_id]))

print(f"queries:    {len(qrels)}")
print(f"NDCG@100:   {sum(ndcg_scores) / len(ndcg_scores):.4f}")
print(f"Recall@100: {sum(recall_scores) / len(recall_scores):.4f}")
