#!/usr/bin/env python3
"""Plan or record a file-by-file sync for one book.

The artifact (claude.ai) is the master. sync/state.json keeps, per book folder,
the artifact version and the sha256 of every artifact file last copied here.

  python3 sync/plan.py <folder> <list_files.json>           -> prints what to copy / delete / handle by hand
  python3 sync/plan.py <folder> <list_files.json> --record  -> after copying, saves the new state

<list_files.json> is the Artifact tool's list_files result saved as JSON ({"version":..., "files":[{path,size,sha256}]}).
A file with no sha256 (single-file artifacts) is copied whenever the artifact version changed.
Changed files over 4 MB cannot be copied by an unattended run: they are listed under "manual".
"""
import json, sys, os

LIMIT = 4 * 1024 * 1024
here = os.path.dirname(os.path.abspath(__file__))
state_path = os.path.join(here, "state.json")
folder, listing_path = sys.argv[1], sys.argv[2]
record = "--record" in sys.argv

listing = json.load(open(listing_path))
state = json.load(open(state_path))
book = state.setdefault(folder, {"version": None, "files": {}})
old = book["files"]
version_changed = listing.get("version") != book.get("version")

copy, manual = [], []
new_files = {}
for f in listing["files"]:
    if f.get("of_type"):
        continue
    p, sha, size = f["path"], f.get("sha256"), f.get("size") or 0
    new_files[p] = sha
    changed = (sha is None and version_changed) or (sha is not None and old.get(p) != sha) or p not in old
    if changed:
        (manual if size > LIMIT else copy).append({"path": p, "size": size})
delete = sorted(set(old) - set(new_files))

if record:
    book["version"] = listing.get("version")
    book["files"] = new_files
    json.dump(state, open(state_path, "w"), indent=1, sort_keys=True)
    print(f"{folder}: state recorded at version {book['version']}")
else:
    batches, cur, total = [], [], 0
    for f in copy:
        if cur and total + f["size"] > LIMIT:
            batches.append(cur); cur, total = [], 0
        cur.append(f["path"]); total += f["size"]
    if cur: batches.append(cur)
    print(json.dumps({"folder": folder, "version_changed": version_changed,
                      "copy_batches": batches, "delete": delete,
                      "manual": [m["path"] for m in manual]}, indent=1))
