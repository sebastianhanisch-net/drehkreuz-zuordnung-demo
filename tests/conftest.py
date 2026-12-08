"""Gemeinsame Einrichtung: der Wurzelordner steht im Importpfad (Kernmodule `dzo_*`)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
