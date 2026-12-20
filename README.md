# Kvit

Kvit is a Ukrainian display typeface by Toriyume. Its Latin and Cyrillic alphabets share a geometric structure, with a distinctive lowercase Ukrainian **а**.

**Development version 0.363** · Regular (400), Medium (500), SemiBold (600) and Bold (700).

## Try Kvit

Download a static TrueType font from [fonts/ttf](fonts/ttf). Each weight contains 478 glyphs covering 475 Unicode code points.

> Мистецька Україна · Кераміка, льон і дерево<br>
> Ukrainian craft fair · 12–15 September

## Use Kvit on the web

Download **kvit-web** from a successful [Actions run](https://github.com/toriyume/kvit/actions/workflows/build.yml) or run `python web.py` after the static build. Copy the contents of `build/web/` to `/fonts/kvit/` on your server. Keep the CSS, all four WOFF2 files, license and credits together.

```html
<link rel="stylesheet" href="/fonts/kvit/kvit.css">
```

```css
h1 { font-family: "Kvit", sans-serif; font-weight: 600; }
```

Each WOFF2 includes every encoded character in the corresponding TTF. See [Google Fonts subset checks](WEB-COVERAGE.md) for the separate API coverage test.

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

## Continuous checks

[Build and check Kvit](https://github.com/toriyume/kvit/actions/workflows/build.yml) runs on pushes and pull requests to main. You can also start it manually. After building, run `python check.py` to compare all four fonts byte for byte with the tracked copies and check family metadata, character coverage and layout features.

CI also runs Fontspector 1.9.3 with the Google Fonts profile. The full report records warnings and failures. Only the known version-format failures for development version 0.363 are allowed. A successful build does not mean the family is ready for Google Fonts submission.

The run keeps the JSON report and, on success, the TTF and WOFF2 packages with the license and credits for seven days. It does not publish a release.
