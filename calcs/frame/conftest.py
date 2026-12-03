# Make the `frame` package importable when pytest is run from the repository root:
#   python -m pytest calcs/frame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
