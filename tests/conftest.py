import sys
from pathlib import Path


tests_dir = Path(__file__).resolve().parent
project_root = tests_dir.parent
src_folder = project_root / 'src'


if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


if str(src_folder) not in sys.path:
    sys.path.insert(1, str(src_folder))