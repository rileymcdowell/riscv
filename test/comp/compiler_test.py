import pytest
from riscv.comp.compiler import tokenize

INPUT = """\
add t0, 10, 10

sub t1, t0, a0
"""

def test_tokenize():
    tokens = tokenize(INPUT)
    assert len(tokens) == 2
    assert tokens[0][0] == "add"
    assert tokens[1][0]