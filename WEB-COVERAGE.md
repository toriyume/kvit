# Web coverage · Kvit 0.363

## Self-hosted files

Each WOFF2 maps the same 475 Unicode code points as its TTF. The web build checks the complete character map and compares all decoded tables except the format-dependent head table. No unicode-range restriction is applied by kvit.css.

In a local Chromium test at weights 400, 500, 600 and 700, all 471 non-whitespace code points used the expected Kvit font, including the 56 code points flagged by Fontspector. The other four positions are space, non-breaking space, line separator and paragraph separator.

## Google Fonts onboarding

The following is a local simulation for the onboarding review. It does not describe a live Google Fonts deployment.

Fontspector 1.9.3 reported 56 potentially unreachable code points per weight when inferring subsets without catalog metadata. The [public subset definitions](https://github.com/googlefonts/nam-files/tree/533d55837754572ad40588fc1821c21adbf65b3e/Lib/gfsubsets/data) put 41 of those in math and five in symbols. Both include U+25CC, for a total of 45 distinct code points.

**Request for the onboarding team** — Please review whether math and symbols can be served alongside latin, latin-ext and cyrillic for Kvit. Test the published CSS and downloaded ranges for ⅛ ⅜ ⅝ ⅞, ⁴ ₁, ≤ ≥ ≠ ≈ and the characters below. Check decomposed Ukrainian и + U+0306 and И + U+0306 as well as й and Й.

A temporary, fully populated METADATA.pb with those five subsets reduced the list to 11 per weight. The public subset definitions do not cover these characters in the five proposed subsets.

| Code points | Characters |
| --- | --- |
| U+02D8, U+02D9, U+02DB | Spacing breve, dot above and ogonek |
| U+0306, U+030A, U+030B, U+030C | Combining breve, ring above, double acute and caron |
| U+1EBC, U+1EBD | Ẽ and ẽ |
| U+2010, U+2011 | Hyphen and non-breaking hyphen |

A separate comparison of the entire cmap with the five public subset lists found three more positions outside those ranges that Fontspector did not list. Check U+0328 (combining ogonek) in the browser. U+2028 and U+2029 are nonprinting line and paragraph separators, so verify line layout separately.

Ask the onboarding team to review the relevant Latin and Cyrillic ranges for these characters. Avoid declaring unrelated writing systems to absorb missing code points. Keep the complete self-hosted files available for uses that require guaranteed coverage.

## Repeat the comparison

Run the following from a clean static build, then repeat it in a separate copy containing the catalog team's METADATA.pb with the five proposed subsets. Count distinct code points per weight in each warning, since the warning count alone stays at four.

```sh
cd build/kvit
fontspector -p googlefonts -c unreachable_subsetting --full-lists *.ttf
# In the copy with catalog metadata
fontspector -p googlefonts -c unreachable_subsetting --full-lists *.ttf METADATA.pb
```

See the [Google Fonts onboarding guide](https://googlefonts.github.io/gf-guide/onboarder-workflow.html) for the distinction between authoring glyph sets and API subsets.
