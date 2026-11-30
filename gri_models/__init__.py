"""GRI robot model toolkit: import any robot description, publish one web-ready package format."""
import os
from pathlib import Path

__version__ = '0.2.1'

# Checkout of the GRI website (viewer checks run its scripts; the licence file lives there).
WEBSITE = Path(os.environ.get('GRI_WEBSITE', Path.home() / 'Projects' / 'GRI' / 'site')).expanduser()
