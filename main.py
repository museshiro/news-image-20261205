#!/usr/bin/env python3
"""Entry point for news-image-20261205 v2.

Writes the front page to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
Pure standard library, deterministic, no network. All drawing lives in
generate.py; this file only runs it. Two runs write byte-identical files.
"""
import os
import sys

# The grader mounts the repo read-only; never try to write bytecode caches.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generate

if __name__ == "__main__":
    generate.main()
