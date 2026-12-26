import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.environ.get("LLM_MODEL", "mistralai-mistral-small-4-119b-2603")
DOC_BATCH_SIZE = 15
QUERY_BATCH_SIZE = 25
MAX_DESCRIPTION_WORDS = 100
WORKERS = 2
CLEAN_DESCRIPTION = os.environ.get("CLEAN_DESCRIPTION", "false") == "true"

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at", "by",
    "for", "with", "from", "as", "is", "are", "was", "were", "be", "been",
    "it", "its", "this", "that", "these", "those", "you", "your", "our", "we",
    "they", "their", "will", "can", "has", "have", "had", "so", "if", "than",
    "then", "also", "into", "very", "just", "all", "any", "each", "more",
    "most", "such", "which", "who", "what", "when", "where", "how", "while",
    "about", "up", "out", "there", "here", "do", "does", "make", "makes",
}

client = OpenAI(base_url=os.environ["LLM_API_URL"], api_key=os.environ["LLM_API_KEY"])

DOC_PROMPT = """You help an online shop search engine.
For each product below, write one or two short sentences that describe:
what kind of product it is, who would buy it, what it is used for,
and other words a customer might type to search for it.
Answer only with a JSON object that maps each product id to its text.

Products:
"""

def clean_text(text):
    words = []
    for word in text.split():
        word = word.strip(".,;:!?()[]{}\"'*•|")
        if word and word.lower() not in STOP_WORDS:
            words.append(word)
    return " ".join(words)


def prepare_description(description, max_words):
    if CLEAN_DESCRIPTION:
        description = clean_text(description)
    return " ".join(description.split()[:max_words])


DOC_PROMPT_SHORT = """You help an online shop search engine.
For each product below, write a short text of at most 40 words.
Start with the product type in simple words.
Then add other names and search words a customer might use,
and what the product is used for.
Keep brand, size and model details from the title, but do not invent facts.
Answer only with a JSON object that maps each product id to its text.

Products:
"""

DOC_PROMPT_KEYWORDS = """You help an online shop search engine.
For each product below, write only keywords and short phrases, separated by commas.
No full sentences and no filler words. At most 30 words.
Start with the product type in simple words.
Then add other names, search words a customer might use, and uses of the product.
Do not repeat words from the title and do not invent facts.
Answer only with a JSON object that maps each product id to its text.

Products:
"""

if os.environ.get("DOC_PROMPT_VERSION", "1") == "2":
    DOC_PROMPT = DOC_PROMPT_SHORT
if os.environ.get("DOC_PROMPT_VERSION", "1") == "3":
    DOC_PROMPT = DOC_PROMPT_KEYWORDS

QUERY_PROMPT = """You help an online shop search engine.
For each search query below, write one short sentence that describes
the product the customer is most likely looking for, using typical product words.
Answer only with a JSON object that maps each query id to its text.

Queries:
"""

QUERY_PROMPT_LONG = """You help an online shop search engine.
For each search query below, write a short product listing for the product
the customer is most likely looking for: a product title, then one or two sentences
with typical product words, then other words a customer might use. At most 50 words.
Fix spelling mistakes and write out short forms of brand names.
Keep every brand, size and model number from the query.
Answer only with a JSON object that maps each query id to its text.

Queries:
"""

QUERY_PROMPT_FIXED = """You help an online shop search engine.
For each search query below, first correct possible spelling mistakes
and write out short forms of brand names.
Then write one short sentence that describes the product the customer
is most likely looking for, using typical product words.
Start the sentence with the corrected query.
Keep every brand, size and model number from the query, and do not add a brand
the customer did not name.
Answer only with a JSON object that maps each query id to its text.

Queries:
"""

QUERY_PROMPT_LISTING = """You help an online shop search engine.
For each search query below, write one text of 30 to 50 words.
The text has three parts:
1. The query with spelling mistakes corrected and short brand names written out.
2. One or two sentences that describe the product the customer is most likely
looking for, using typical product words.
3. Other words a customer might use to search for it.
Keep every brand, size and model number from the query, and do not add a brand
the customer did not name.
Example for the query "bluetoth speker waterproof":
"Bluetooth speaker waterproof. A portable wireless speaker that is waterproof,
for the beach, pool or shower. Also search for outdoor speaker, shower speaker,
portable speaker."
Answer only with a JSON object that maps each query id to its text.

Queries:
"""

if os.environ.get("QUERY_PROMPT_VERSION", "1") == "2":
    QUERY_PROMPT = QUERY_PROMPT_LONG
if os.environ.get("QUERY_PROMPT_VERSION", "1") == "3":
    QUERY_PROMPT = QUERY_PROMPT_FIXED
if os.environ.get("QUERY_PROMPT_VERSION", "1") == "4":
    QUERY_PROMPT = QUERY_PROMPT_LISTING


def ask_llm(prompt):
    for attempt in range(5):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)
        except Exception as error:
            print("Request failed:", error)
            time.sleep(10 * (attempt + 1))
    return {}


def expand_docs_batch(batch):
    prompt = DOC_PROMPT
    for doc_id, title, description in batch:
        short_description = prepare_description(description, MAX_DESCRIPTION_WORDS)
        prompt += f"\nid: {doc_id}\ntitle: {title}\ndescription: {short_description}\n"
    return ask_llm(prompt)


def expand_queries_batch(batch, prompt=None):
    if prompt is None:
        prompt = QUERY_PROMPT
    for query_id, text in batch:
        prompt += f"\nid: {query_id}\nquery: {text}\n"
    return ask_llm(prompt)


def expand_queries_listing_batch(batch):
    return expand_queries_batch(batch, QUERY_PROMPT_LISTING)


def repair_file(path):
    if not os.path.exists(path):
        return
    with open(path, "rb") as file:
        data = file.read()
    if data and not data.endswith(b"\n"):
        data = data[:data.rfind(b"\n") + 1]
        with open(path, "wb") as file:
            file.write(data)
        print("Removed a broken last line from", path)


def read_done_ids(path):
    done = set()
    if os.path.exists(path):
        with open(path) as file:
            for line in file:
                done.add(line.split("\t", 1)[0])
    return done


def make_batches(items, size):
    batches = []
    for start in range(0, len(items), size):
        batches.append(items[start:start + size])
    return batches


def run_once(items, batch_size, expand_function, output_path):
    repair_file(output_path)
    done = read_done_ids(output_path)
    todo = []
    for item in items:
        if item[0] not in done:
            todo.append(item)
    batches = make_batches(todo, batch_size)
    print(f"{len(todo)} items left, {len(batches)} requests")

    start = time.time()
    written = 0
    with open(output_path, "a") as out, ThreadPoolExecutor(WORKERS) as pool:
        for number, (batch, result) in enumerate(zip(batches, pool.map(expand_function, batches)), 1):
            batch_ids = set()
            for item in batch:
                batch_ids.add(item[0])
            for item_id, text in result.items():
                text = " ".join(str(text).split())
                if item_id in batch_ids and item_id not in done and text:
                    out.write(f"{item_id}\t{text}\n")
                    done.add(item_id)
                    written += 1
            out.flush()
            if number % 20 == 0 or number == len(batches):
                seconds = time.time() - start
                speed = written / seconds
                hours_left = (len(todo) - written) / speed / 3600 if speed > 0 else 0
                print(f"{number}/{len(batches)} requests, {written} items, "
                      f"{speed:.2f} items/s, about {hours_left:.1f} h left", flush=True)
    return len(todo), written


def run(items, batch_size, expand_function, output_path):
    for round_number in range(1, 11):
        print("Round", round_number)
        left, written = run_once(items, batch_size, expand_function, output_path)
        if left == 0:
            print("All items are done.")
            return
        if written == 0:
            print("No progress in this round, waiting 5 minutes.")
            time.sleep(300)
    print("Stopped after 10 rounds. Start the script again to continue.")


def expand_docs(collection_path, output_path, limit=None):
    docs = []
    with open(collection_path) as file:
        for line in file:
            parts = line.rstrip("\n").split("\t")
            description = " ".join(parts[2].split()[:MAX_DESCRIPTION_WORDS * 2])
            docs.append((parts[0], parts[1], description))
    if limit:
        docs = docs[:limit]
    run(docs, DOC_BATCH_SIZE, expand_docs_batch, output_path)


def expand_queries(query_path, output_path):
    queries = []
    with open(query_path) as file:
        for line in file:
            query_id, text = line.rstrip("\n").split("\t", 1)
            queries.append((query_id, text))
    run(queries, QUERY_BATCH_SIZE, expand_queries_batch, output_path)


if __name__ == "__main__":
    if sys.argv[1] == "docs":
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
        expand_docs(sys.argv[2], sys.argv[3], limit)
    else:
        expand_queries(sys.argv[2], sys.argv[3])
