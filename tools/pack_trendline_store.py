"""Change a private trendline store between its plain and packed forms.

status    count files and bytes; changes nothing
audit     run every layer's integrity audit without numeric replay
migrate   pack superseded history and keep packing after later refreshes
unpack    restore every original file and stop packing (required before an older version reads the store)
logical-sha  print the SHA256 of one artifact's original bytes, plain or packed

migrate and unpack take the store's writer lock. Stop the local service first so
no refresh is waiting for it.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from ai_fc.trendlines import pack_store as P, storage as S


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("status", "audit", "migrate", "unpack", "logical-sha"))
    parser.add_argument("path", nargs="?", type=Path, help="Artifact path, for logical-sha")
    parser.add_argument("--out", type=Path, default=PROJECT / "outputs/trendlines/private-research-view")
    parser.add_argument("--skip-audit", action="store_true",
                        help="Do not audit the store before and after migrate or unpack")
    options = parser.parse_args()
    progress = lambda message: print(message, file=sys.stderr, flush=True)
    try:
        if options.command == "logical-sha":
            if options.path is None:
                parser.error("logical-sha needs an artifact path")
            import hashlib
            print(hashlib.sha256(S.read_bytes(options.path.resolve())).hexdigest())
            return
        root = options.out.resolve()
        if options.command == "status":
            result = P.status(root)
        elif options.command == "audit":
            result = P.audit(root)
        else:
            result = {"before": P.status(root)}
            if not options.skip_audit:
                progress("audit before " + options.command)
                result["audit_before"] = P.audit(root)
                if not result["audit_before"]["ok"]:
                    print(json.dumps(result, ensure_ascii=False, indent=2))
                    parser.exit(1, "저장소 무결성 검사가 실패해 아무것도 바꾸지 않았습니다.\n")
            action = P.migrate if options.command == "migrate" else P.unpack
            result[options.command] = action(root, progress=progress)
            result["after"] = P.status(root)
            if not options.skip_audit:
                progress("audit after " + options.command)
                result["audit_after"] = P.audit(root)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result.get("audit_after", {}).get("ok") is False or result.get("ok") is False:
            sys.exit(1)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, "추세선 저장소 작업 중단: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
