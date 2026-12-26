import os
import sys
import time

import numpy as np

from app import BATCH_SIZE, build_doc_text, model, read_collection, read_tsv

CHUNK_SIZE = 5000


def embed_docs(collection_path, expansion_path, output_folder):
    if not os.path.exists(expansion_path):
        print("Expansion file not found:", expansion_path)
        return

    os.makedirs(output_folder, exist_ok=True)
    docs = read_collection(collection_path)
    expansions = read_tsv(expansion_path)
    print(f"{len(docs)} documents, {len(expansions)} expansions")

    start_time = time.time()
    written = 0
    for start in range(0, len(docs), CHUNK_SIZE):
        path = os.path.join(output_folder, f"vectors_{start:07d}.npz")
        if os.path.exists(path):
            continue

        ids = []
        texts = []
        for doc_id, title, description in docs[start:start + CHUNK_SIZE]:
            ids.append(doc_id)
            texts.append(build_doc_text(title, description, expansions.get(doc_id, "")))

        vectors = model.encode(texts, batch_size=BATCH_SIZE)
        if not np.isfinite(vectors).all():
            print("Broken vectors in chunk", start)
            return

        temp_path = os.path.join(output_folder, "temp.npz")
        np.savez(temp_path, ids=np.array(ids), vectors=vectors.astype("float16"))
        os.replace(temp_path, path)

        written += len(ids)
        speed = written / (time.time() - start_time)
        hours_left = (len(docs) - start - len(ids)) / speed / 3600
        print(f"{start + len(ids)}/{len(docs)} documents, {speed:.1f} docs/s, "
              f"about {hours_left:.1f} h left", flush=True)

    print("All documents are embedded.")


if __name__ == "__main__":
    embed_docs(sys.argv[1], sys.argv[2], sys.argv[3])
