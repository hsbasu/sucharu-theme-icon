# SPDX-License-Identifier: GPL-3.0-or-later
"""Check each image chunk in the generated Xcursor files."""
from pathlib import Path
import re
from struct import unpack_from
import sys

config = Path(__file__).parent / 'src/config'
theme = Path(sys.argv[1])
sizes = list(map(int, sys.argv[2].split(',')))
assert re.fullmatch(r'Sucharu(?:-[a-z]+)?', theme.name), theme
cursors = theme / 'cursors'
assert f'Name={theme.name}\nInherits={theme.name}\n' in (theme / 'cursor.theme').read_text()
assert (cursors / 'thumbnail.png').read_bytes().startswith(b'\x89PNG')
for line in (config / 'cursor-aliases').read_text().splitlines():
    alias, target = line.split()
    path = cursors / alias
    if not (config / 'static' / (alias + '.spec')).exists():
        assert path.is_symlink() and path.samefile(cursors / target), alias

for spec in config.glob('*/*.spec'):
    x, y, *animation = map(int, spec.read_text().split())
    frames, delay = animation or (1, 0)
    data = (cursors / spec.stem).read_bytes()
    magic, header, version, count = unpack_from('<4sIII', data)
    assert magic == b'Xcur' and count == len(sizes) * frames, spec
    for i in range(count):
        kind, size, pos = unpack_from('<III', data, header + 12*i)
        assert kind == 0xfffd0002 and size == sizes[i // frames], spec
        image = unpack_from('<5I', data, pos + 16)
        assert image == (size, size, x*size//24, y*size//24, delay), (spec, image)
        assert any(data[pos+39:pos+36+4*size*size:4]), (spec, size)
