# Kvit

Kvit is a Ukrainian display typeface by Toriyume. Its Latin and Cyrillic alphabets share a geometric structure, with a distinctive lowercase Ukrainian **а**.

**Development version 0.362** · Regular (400), Medium (500), SemiBold (600) and Bold (700).

## Try Kvit

Download a static TrueType font from [fonts/ttf](fonts/ttf). Each weight contains 468 glyphs.

> Мистецька Україна · Кераміка, льон і дерево<br>
> Ukrainian craft fair · 12–15 September

## Edit and build

The four editable UFO 3 sources in [sources](sources) were reconstructed from the project's static 0.358 fonts and subsequently revised. Each weight is independent. Preserve quadratic curves, contour direction, anchors and the custom org.kvit keys when editing.

With Python 3.12 in a virtual environment, run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python build.py
```

The build writes four static fonts and the license and authors files to `build/kvit/`. The script compiles kerning and mark positioning from UFO data and preserves TrueType overlap flags and sidebearing adjustments. The original binaries are not required.

## License

Kvit is licensed under the [SIL Open Font License 1.1](OFL.txt). See [AUTHORS.txt](AUTHORS.txt) for credits.
