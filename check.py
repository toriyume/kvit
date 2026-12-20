"""Check the built family and, optionally, a Fontspector JSON report."""
from collections import Counter
import json
from pathlib import Path
import string
import sys

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build/kvit"
REFERENCE = ROOT / "fonts/ttf"
STYLES = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}
FILES = {f"Kvit-{style}.ttf" for style in STYLES}
DOCS = {"OFL.txt", "AUTHORS.txt"}
UK = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
REQUIRED = set(map(ord, UK + UK.upper() + string.ascii_letters + string.digits + "₴№®©™’«»ĬŎŬĭŏŭʻ\u2028\u2029"))


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_family():
    for folder, expected in [(BUILD, FILES | DOCS), (REFERENCE, FILES)]:
        actual = {p.name for p in folder.iterdir()}
        require(actual == expected, f"{folder} unexpected or missing: {actual ^ expected}")
    for name in DOCS:
        require((BUILD / name).read_bytes() == (ROOT / name).read_bytes(), name)
    maps, versions = [], set()
    for style, weight in STYLES.items():
        name = f"Kvit-{style}.ttf"
        path = BUILD / name
        require(path.read_bytes() == (REFERENCE / name).read_bytes(), f"{name} differs from fonts/ttf")
        with TTFont(path, checkChecksums=2) as font:
            font.ensureDecompiled()
            names = font["name"]
            require(names.getBestFamilyName() == "Kvit" and names.getBestSubFamilyName() == style, name)
            require(font["OS/2"].usWeightClass == weight, f"{name} weight")
            require(names.getDebugName(0) == (ROOT / "OFL.txt").read_text().splitlines()[0], name)
            versions.add(names.getDebugName(5))
            cmap = font.getBestCmap()
            require(cmap.get(32) == "space", f"{name} space glyph")
            require(all(font["hmtx"][cmap[cp]][0] == 0 and
                        font["glyf"][cmap[cp]].numberOfContours == 0
                        for cp in (0x2028, 0x2029)), f"{name} separator metrics")
            widths = {font["hmtx"][cmap[ord(ch)]][0] for ch in "+−±×÷=≠<>≤≥≈¬"}
            require(len(widths) == 1, f"{name} operator widths")
            axes = {a.AxisTag for a in font["STAT"].table.DesignAxisRecord.Axis}
            require({"ital", "wght"} <= axes, f"{name} STAT axes")
            maps.append(set(cmap))
            require(len(cmap) >= 475 and REQUIRED <= set(cmap), f"{name} coverage")
            require(len(font.getGlyphOrder()) >= 478, f"{name} glyph count")
            for cp, glyph in cmap.items():
                if not chr(cp).isspace():
                    require(font["glyf"][glyph].numberOfContours != 0, f"{name} empty U+{cp:04X}")
            for table, required in [("GPOS", {"kern", "mark", "mkmk"}), ("GSUB", {"ccmp", "calt"})]:
                tags = {r.FeatureTag for r in font[table].table.FeatureList.FeatureRecord}
                require(required <= tags, f"{name} missing {required - tags}")
            print(name, weight, len(cmap), "code points, binary match")
    require(all(m == maps[0] for m in maps) and len(versions) == 1, "Inconsistent family")
    return versions.pop()


def check_report(path, version):
    report = json.loads(Path(path).read_text())
    counts = report["summary"]
    print("Fontspector", counts)
    require(counts.get("PASS", 0) > 0, "Empty report")
    checks = [c for family in report["results"].values() for group in family.values() for c in group]
    actual = Counter(s["severity"] for c in checks for s in c["subresults"])
    require(actual == Counter(counts), "Summary differs from report details")
    fixed = {"opentype/STAT/ital_axis", "alt_caron", "math_signs_width",
             "valid_glyphnames", "googlefonts/separator_glyphs", "overlaps_bit"}
    for c in checks:
        if c["check_id"] in fixed:
            require(c["worst_status"] != "WARN", f"Regression in {c['check_id']}")
        if c["check_id"] == "googlefonts/glyphsets/shape_languages":
            for result in c["subresults"]:
                if result["severity"] == "WARN":
                    message = result.get("message", "")
                    require("en_Latn" not in message and "uk_Cyrl" not in message,
                            "English or Ukrainian shaping regression")
    seen = set()
    known = set()
    for c in checks:
        if c["check_id"] == "googlefonts/name/version_format":
            seen.add(Path(c["filename"]).name)
        if c["worst_status"] in {"FAIL", "ERROR", "FATAL"}:
            name = Path(c["filename"]).name
            require(c["check_id"] == "googlefonts/name/version_format" and
                    c["worst_status"] == "FAIL" and version == "Version 0.363" and
                    name in FILES and c["subresults"] and
                    all(s["code"] == "bad-version-strings" and f'"{version}"' in s["message"]
                        for s in c["subresults"]), f"Unexpected failure {name} {c['check_id']}")
            known.add(name)
    require(seen == FILES, "Incomplete Google Fonts report")
    require(not counts.get("ERROR") and not counts.get("FATAL") and
            counts.get("FAIL", 0) == len(known), "Unaccounted findings")
    if known:
        print(f"::warning::{len(known)} pre-release version failures. Not ready for submission.")


if __name__ == "__main__":
    require(len(sys.argv) in (1, 2), "Usage: python check.py [report.json]")
    version = check_family()
    if len(sys.argv) == 2:
        check_report(sys.argv[1], version)
