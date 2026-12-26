# SPDX-License-Identifier: GPL-3.0-or-later
"""Install a generated theme without following Xcursor alias symlinks."""
import os
from pathlib import Path
import shutil
import sys

source = Path(sys.argv[1])
icons = Path(sys.argv[2])
if icons.is_absolute():
    dest = Path(os.environ.get('DESTDIR') or '/') / icons.relative_to('/') / source.name
else:
    dest = Path(os.environ['MESON_INSTALL_DESTDIR_PREFIX']) / icons / source.name
dest.mkdir(parents=True, exist_ok=True)
for path in source.rglob('*'):
    output = dest / path.relative_to(source)
    if path.is_dir():
        output.mkdir(parents=True, exist_ok=True)
    else:
        if output.is_symlink():
            output.unlink()
        if path.is_symlink():
            output.unlink(missing_ok=True)
        shutil.copy2(path, output, follow_symlinks=False)
