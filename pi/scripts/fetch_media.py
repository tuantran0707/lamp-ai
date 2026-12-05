#!/usr/bin/env python3
"""Download the free-licensed sample music, audiobook and videos listed in media/downloads.json
into <dest>/{music,books,videos}/ and write the credits to each folder's catalog.json.

  python3 scripts/fetch_media.py /opt/lamp-ai/media

Files already present are skipped, so it is safe to run again.
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
UA = "lamp-ai-media-fetch/1.0 (educational desk lamp; sample media download)"


def main() -> int:
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "media")
    spec = json.loads((HERE / "media" / "downloads.json").read_text(encoding="utf-8"))
    failed = 0
    for kind in ("music", "books", "videos"):
        folder = dest / kind
        folder.mkdir(parents=True, exist_ok=True)
        cat_path = folder / "catalog.json"
        try:
            catalog = json.loads(cat_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            catalog = {}
        for it in spec.get(kind, []):
            out = folder / it["file"]
            if not out.exists() or out.stat().st_size == 0:
                print(f"  tải {kind}/{it['file']} ...", flush=True)
                try:
                    req = urllib.request.Request(it["url"], headers={"User-Agent": UA})
                    tmp = out.with_suffix(out.suffix + ".part")
                    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as fh:
                        while chunk := r.read(1 << 20):
                            fh.write(chunk)
                    tmp.replace(out)
                except Exception as e:  # keep going: one missing sample should not stop the install
                    print(f"  !! không tải được {it['file']}: {e}", flush=True)
                    failed += 1
                    continue
            catalog[it["file"]] = {k: it[k] for k in ("title", "author", "license", "source")}
        cat_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
    print("xong" + (f", {failed} file lỗi" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
