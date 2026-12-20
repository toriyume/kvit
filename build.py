"""Compile the editable static UFOs. No original binary fonts required."""
from pathlib import Path
from fontTools.otlLib.builder import buildStatTable
from ufoLib2 import Font
from ufo2ft import compileTTF

ROOT = Path(__file__).resolve().parent

def positioning(font):
    lines = ['feature kern {']
    for (left, right), value in sorted(font.kerning.items()):
        lines.append(f'    pos {left} {right} {int(value)};')
    lines.append('} kern;')
    anchors = {}
    for name in font.glyphOrder:
        for a in font[name].anchors:
            anchors.setdefault(a.name, []).append((name, round(a.x), round(a.y)))
    for name in sorted(anchors):
        if not name.startswith('_'):
            continue
        group = name[1:]
        tag, kind = ('mkmk', 'mark') if group == 'stack' else ('mark', 'base')
        for glyph, x, y in anchors[name]:
            lines.append(f'markClass {glyph} <anchor {x} {y}> @MC_{group};')
        lines.append(f'feature {tag} {{ lookup L_{group} {{')
        for glyph, x, y in anchors[group]:
            lines.append(f'    pos {kind} {glyph} <anchor {x} {y}> mark @MC_{group};')
        lines.append(f'}} L_{group}; }} {tag};')
    return '\n'.join(lines)

def build(path):
    ufo = Font.open(path, lazy=False)
    ufo.features.text += '\n' + positioning(ufo)
    font = compileTTF(ufo, useProductionNames=False, featureWriters=[],
                      reverseDirection=False, convertCubics=False, filters=[])
    for glyph in ufo:
        delta = glyph.lib.get("org.kvit.lsbDelta", 0)
        if delta:
            width, left = font["hmtx"][glyph.name]
            font["hmtx"][glyph.name] = (width, left + delta)
        if glyph.lib.get('org.kvit.overlap'):
            font['glyf'][glyph.name].flags[0] |= 64
    weight = {"value": font["OS/2"].usWeightClass, "name": ufo.info.styleName}
    if weight["value"] == 400:
        weight.update(flags=2, linkedValue=700)
    buildStatTable(font, [
        dict(tag="wght", name="Weight", values=[weight]),
        dict(tag="ital", name="Italic", values=[
            dict(value=0, name="Roman", flags=2, linkedValue=1)
        ]),
    ])
    font.recalcTimestamp = False
    font['head'].modified = font['head'].created
    info = ufo.info
    target = ROOT / 'build' / 'kvit' / f'Kvit-{info.styleName}.ttf'
    target.parent.mkdir(parents=True, exist_ok=True)
    if info.copyright != (ROOT / 'OFL.txt').read_text(encoding='utf-8').splitlines()[0]:
        raise ValueError('Copyright differs from OFL.txt')
    for name in ('OFL.txt', 'AUTHORS.txt'):
        (target.parent / name).write_bytes((ROOT / name).read_bytes())
    font.save(target)
    print(target.name)

if __name__ == '__main__':
    for style in ('Regular', 'Medium', 'SemiBold', 'Bold'):
        build(ROOT / 'sources' / f'Kvit-{style}.ufo')
