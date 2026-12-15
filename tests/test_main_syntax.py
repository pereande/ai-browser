import ast
from pathlib import Path


def test_main_is_valid_python():
    source = Path(__file__).parents[1].joinpath("main.py").read_text()

    ast.parse(source, filename="main.py")
