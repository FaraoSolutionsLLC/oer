# How the GitHub sync works

The claude.ai artifacts are the master copies of the books. This repository is the public mirror on GitHub Pages.

- `sync/manifest.json`: which artifact feeds which book folder, and which items never go public.
- `sync/state.json`: for each book, the artifact version and the sha256 of every artifact file last copied here.
- `sync/plan.py`: compares an artifact's current file list with `state.json` and says exactly what to copy.
- `sync/patch_downloads.py`: makes a book's PDF/Word buttons work outside Claude. Run it after copying any `index.html`.

Every book syncs the same way, file by file. Only files whose fingerprint changed are copied.

## Sync procedure (for Claude)

For each book in `manifest.json`:

1. get_artifact on `artifact_slug`. If its version equals `state.json[folder].version`, skip the book.
2. list_files on the artifact and save the result as JSON to a scratch file (keep `version` and `files`).
3. `python3 sync/plan.py <folder> <that file>`. It returns `copy_batches`, `delete` and `manual`.
4. For each batch in `copy_batches`, call read_file with `paths` set to that batch (each batch is under 4 MB),
   copy each saved file to `<folder>/<path>`, and check its sha256 against the list. Delete each path in `delete`.
5. If `index.html` was copied, run `python3 sync/patch_downloads.py <folder>/index.html`.
6. If `manual` is empty, run `python3 sync/plan.py <folder> <that file> --record`.
   If `manual` is not empty, do not record: report those files as needing a hand sync (below).
7. Commit the changed books and push to `main`. GitHub Pages republishes in about a minute.

Never publish the manifest's `excluded` items. Never change files outside the book folders, `sync/`, `index.html` and `README.md`.

## Hand sync (only when a file over 4 MB changed)

This happens when a book's PDF or Word download is regenerated. Open the artifact, choose Share > Export > ZIP,
and give Claude the ZIP. Claude copies the changed files from it, runs the patch script, records the state, and pushes.

## Keep books sync-friendly

Every file in a book artifact should stay under 4 MB. Put images in the artifact's `figs/` (or `img/`) folder
and reference them by path, not as data: URIs inside `index.html`.

## Public edition link

Every book artifact has a "Free public edition" link at the end of its top bar, pointing to its folder on
https://faraosolutionsllc.github.io/oer/. A small script in the link removes it when the page is opened on github.io,
so the site copy needs no change. When a new book is added, give its artifact the same link (copy it from any book).
