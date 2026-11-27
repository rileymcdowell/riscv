from typing import Generator
from dataclasses import dataclass

class AsmLine:
    def __init__(self, text):
        elements = text.split()
        self.instruction = elements[0]
        self.params = []
        for t in elements[1:]:
            if t.endswith(','):
                t = t[:-1]  # Remove the trailing comma

            if t.startswith("#"):
                break # Stop parsing if a trailing comment is encountered
            else:
                self.params.append(t)

    def __repr__(self):
        return f"AsmLine(instruction={self.instruction}, params={self.params})"

def tokenize(source_file) -> Generator[AsmLine, None, None]:
    lines = []
    with open(source_file, "r") as f:
        for line in f:
            lines.append(line.strip())
    for line in map(str.strip, lines):
        if line and not line.startswith("#"):
            out = AsmLine(text=line)
            yield out
