#!/usr/bin/env python3
"""MediaMTX runOnRead / runOnUnread hook: counts current stream viewers.

Writes /run/lamp-ai/viewers.json; the brain shows "Bố mẹ đang xem" on the screen and
tells the ESP32 to light the privacy LED while someone is watching.
Usage: viewer_hook.py inc|dec
"""
import fcntl
import json
import os
import sys
import time

STATE = os.environ.get("LAMP_VIEWER_STATE", "/run/lamp-ai/viewers.json")


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("inc", "dec"):
        print("usage: viewer_hook.py inc|dec", file=sys.stderr)
        return 2
    delta = 1 if sys.argv[1] == "inc" else -1
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            with open(STATE) as f:
                count = int(json.load(f).get("count", 0))
        except (FileNotFoundError, ValueError):
            count = 0
        count = max(0, count + delta)
        tmp = STATE + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"count": count, "updated": time.time()}, f)
        os.chmod(tmp, 0o644)
        os.replace(tmp, STATE)
    print(f"[viewer_hook] {sys.argv[1]} type={os.environ.get('MTX_READER_TYPE')} -> viewers={count}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
