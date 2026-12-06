"""Check that every theme in themes.json points at artwork that exists.

Run from the repository root:  python scripts/validate_themes.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = {"System", "Grotesk", "Condensed", "Serif", "Mono"}
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def main() -> int:
    index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    themes = json.loads((ROOT / "themes.json").read_text(encoding="utf-8"))
    release = themes["release"]
    errors = []
    if release != index["release"]:
        errors.append(f"themes.json release {release} != index.json release {index['release']}")

    items = {}  # (kind, packId) -> set of item ids
    for pack in index["packs"]:
        doc = ROOT / "releases" / release / pack["kind"] / pack["id"] / "pack.json"
        items[(pack["kind"], pack["id"])] = {i["id"] for i in json.loads(doc.read_text(encoding="utf-8"))["items"]}
    categories = {p for k, p in items if k == "status-icons"}

    def check(theme_id, kind, ref):
        pack, _, item = (ref or "").partition("/")
        if item not in items.get((kind, pack), set()):
            errors.append(f"{theme_id}: {kind} '{ref}' not found")

    defaults = themes.get("defaults", {})
    seen = set()
    for t in themes["themes"]:
        tid = t.get("id", "?")
        if tid in seen or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", tid):
            errors.append(f"{tid}: id missing, duplicate or not lowercase-dashes")
        seen.add(tid)
        if not t.get("name"):
            errors.append(f"{tid}: name missing")
        check(tid, "characters", t.get("character"))
        check(tid, "batteries", t.get("battery"))
        check(tid, "backgrounds", t.get("background"))
        style = t.get("statusIconStyle")
        for cat in t.get("statusIcons", defaults.get("statusIcons", [])):
            if cat not in categories:
                errors.append(f"{tid}: unknown status category '{cat}'")
            elif style is not None and style not in items[("status-icons", cat)]:
                errors.append(f"{tid}: status icon style '{style}' missing in {cat}")
        if t.get("clockFont", defaults.get("clockFont", "System")) not in FONTS:
            errors.append(f"{tid}: clockFont must be one of {sorted(FONTS)}")
        color = t.get("textColor", defaults.get("textColor", "auto"))
        if color != "auto" and not HEX.match(color):
            errors.append(f"{tid}: textColor must be 'auto' or #RRGGBB")

    for e in errors:
        print("ERROR", e)
    print(f"{len(themes['themes'])} themes checked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
