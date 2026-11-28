# How the GitHub sync works

The claude.ai artifacts are the master copies of the books. This repository is the public mirror on GitHub Pages.
`manifest.json` lists each book's artifact and the artifact version last copied here (`synced_version`).

## Sync procedure (for Claude)

1. Read `sync/manifest.json`.
2. For each book, get the artifact's current version (Artifact tool: get_artifact with `artifact_slug`).
   If it equals `synced_version`, skip the book.
3. For a changed book, list its files (list_files) and copy every file into `<folder>/`, keeping each file's path.
   Copy with read_file `paths` in batches of at most 4 MB per call, then check each copy's sha256 against list_files.
   Remove files from `<folder>/` that the artifact no longer has.
   If any single file is over 4 MB, do not copy that book: report it as needing a manual sync.
4. If `patch_downloads` is true, run `python3 sync/patch_downloads.py <folder>/index.html`.
5. Set that book's `synced_version` to the new version and `last_sync` to today's date.
6. Commit with a message naming the books updated, and push to `main`. GitHub Pages republishes in about a minute.
7. Never publish the excluded items. Never change files outside the book folders, `sync/`, `index.html` and `README.md`.

## Manual sync for a large book (Animal Science)

Open the artifact, choose Share > Export > ZIP, then give Claude the ZIP. Claude unzips it into the book's folder,
runs the patch script, updates `manifest.json`, and pushes.
