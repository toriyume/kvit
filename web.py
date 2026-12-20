"""Package complete self-hosted web fonts after the static build."""
from pathlib import Path
from shutil import copyfile

from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData

from check import BUILD, DOCS, STYLES, check_family, require

WEB = BUILD.parent / "web"


def package(style, weight):
    stem = f"Kvit-{style}"
    target = WEB / f"{stem}.woff2"
    with TTFont(BUILD / f"{stem}.ttf", recalcTimestamp=False) as font:
        font.flavor = "woff2"
        # Compress without rewriting outlines or dropping overlap flags.
        font.flavorData = WOFF2FlavorData(transformedTables=set())
        font.save(target)
        with TTFont(target) as web:
            require(web.getBestCmap() == font.getBestCmap(), f"{stem} Unicode coverage")
            require(set(font.reader.keys()) == set(web.reader.keys()), f"{stem} tables")
            for tag in font.reader.keys():
                if tag != "head":  # WOFF2 sets a format flag and adjusts the checksum.
                    require(font.reader[tag] == web.reader[tag], f"{stem} changed {tag}")
            print(target.name, len(web.getBestCmap()), "code points")
    return f"""@font-face {{
  font-family: "Kvit";
  font-style: normal;
  font-weight: {weight};
  font-display: swap;
  src: url("./{target.name}") format("woff2");
}}
"""


if __name__ == "__main__":
    check_family()
    WEB.mkdir(parents=True, exist_ok=True)
    css = "\n".join(package(style, weight) for style, weight in STYLES.items())
    (WEB / "kvit.css").write_text(css, encoding="utf-8")
    for name in DOCS:
        copyfile(BUILD / name, WEB / name)
    expected = DOCS | {"kvit.css"} | {f"Kvit-{style}.woff2" for style in STYLES}
    require({p.name for p in WEB.iterdir()} == expected, "Unexpected web package contents")
