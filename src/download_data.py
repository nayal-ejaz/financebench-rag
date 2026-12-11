import urllib.request
import json


url = "https://raw.githubusercontent.com/patronus-ai/financebench/refs/heads/main/data/financebench_open_source.jsonl"                      # the Raw URL
dest = "data/raw/financebench_open_source.jsonl"            # the file name to save as

urllib.request.urlretrieve("https://raw.githubusercontent.com/patronus-ai/financebench/refs/heads/main/data/financebench_open_source.jsonl", "data/raw/financebench_open_source.jsonl")
print("downloaded", dest)





url = "https://raw.githubusercontent.com/patronus-ai/financebench/refs/heads/main/data/financebench_document_information.jsonl"                      # the Raw URL
dest = "data/raw/financebench_document_information.jsonl"            # the file name to save as

urllib.request.urlretrieve("https://raw.githubusercontent.com/patronus-ai/financebench/refs/heads/main/data/financebench_document_information.jsonl", "data/raw/financebench_document_information.jsonl")
print("downloaded", dest)





names = set()
with open("data/raw/financebench_open_source.jsonl", encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        names.add(row["doc_name"])

print(len(names))


