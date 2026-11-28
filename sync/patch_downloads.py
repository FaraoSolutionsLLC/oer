#!/usr/bin/env python3
"""Make a book's PDF/Word download buttons work outside Claude.

Inside Claude, the books save files through claude.use('downloads').
On GitHub Pages that API does not exist, so the buttons stay hidden.
This swaps in a plain browser download when the API is missing.
Safe to run more than once. Usage: python3 sync/patch_downloads.py <book>/index.html
"""
import sys

FALLBACK = ("{save:function(o){var a=document.createElement('a');a.href=URL.createObjectURL(o.data);"
            "a.download=o.filename;document.body.appendChild(a);a.click();"
            "setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},1000);return Promise.resolve()}}")
OLD = "window.claude&&window.claude.use){window.claude.use('downloads')"
NEW = ("true){(window.claude&&window.claude.use?window.claude.use('downloads'):Promise.resolve("
       + FALLBACK + "))")

# Pattern used by Introduction to Animal Science (reader with a Word button and a PDF link).
OLD2 = 'try { if (window.claude && claude.use) claude.use("downloads").then(function (d) { dl = d; }, function () {}); } catch (e) {}'
NEW2 = OLD2 + " if (!(window.claude && window.claude.use)) dl = " + FALLBACK + ";"

path = sys.argv[1]
text = open(path, encoding="utf-8").read()
if NEW in text or NEW2 in text:
    print(f"{path}: already patched")
elif OLD in text:
    open(path, "w", encoding="utf-8").write(text.replace(OLD, NEW, 1))
    print(f"{path}: patched")
elif OLD2 in text:
    open(path, "w", encoding="utf-8").write(text.replace(OLD2, NEW2, 1))
    print(f"{path}: patched")
else:
    print(f"{path}: no Claude download code found (nothing to patch)")
