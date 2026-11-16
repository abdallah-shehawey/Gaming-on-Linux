#!/usr/bin/env python3
"""Steam tool for the reference profile; defaults to /media/Games.

The shared implementation lives in files/steam/add-game.py. GAMES_DIR can
select another games folder, as it does for games/install.sh and check.sh.
"""
import os
from pathlib import Path
import runpy

os.environ.setdefault('GAMES_DIR', '/media/Games')
runpy.run_path(str(Path(__file__).resolve().parents[3] / 'files/steam/add-game.py'),
               run_name='__main__')
