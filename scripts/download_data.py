import urllib.request
import json
import hashlib
import sys
from pathlib import Path



def main():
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

    manifest_path = Path("data/manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}



    for name in names:
        pdf_url = f"https://raw.githubusercontent.com/patronus-ai/financebench/main/pdfs/{name}.pdf"
        pdf_dest = f"data/raw/{name}.pdf"
        if Path(pdf_dest).exists() and manifest.get(f"{name}.pdf") == sha256_file(pdf_dest):
            print("skip", pdf_dest)
            continue
        urllib.request.urlretrieve(pdf_url, pdf_dest)
        print("downloaded", pdf_dest)

    if manifest_path.exists():
        check_manifest()
    else:
        write_manifest()





def sha256_file(path: Path) -> str:
    """Return the SHA-256 hash of the file at path as a lowercase hex string."""
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def write_manifest() -> None:
    """Hash every file in data/raw and save the results to data/manifest.json."""
    raw_dir = Path("data/raw")
    manifest = {}
    for path in sorted(raw_dir.iterdir()):
        if path.is_file():
            manifest[path.name] = sha256_file(path)

    with open("data/manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def check_manifest() -> None:
    """Verify every file in data/manifest.json against its stored SHA-256 hash."""
    with open("data/manifest.json", encoding="utf-8") as f:
        manifest = json.load(f)

    bad = []
    for filename, expected_hash in manifest.items():
        path = Path("data/raw") / filename
        if not path.is_file():
            bad.append(f"{filename}: missing")
            continue
        actual_hash = sha256_file(path)
        if actual_hash != expected_hash:
            bad.append(f"{filename}: hash mismatch")

    if bad:
        for entry in bad:
            print(entry)
        sys.exit(1)

    print("all checksums OK")


if __name__ == "__main__":
    main()
