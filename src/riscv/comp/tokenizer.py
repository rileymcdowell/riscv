from typing import Generator
from enum import StrEnum

class AsmLineType(StrEnum):
    SECTION = "section"
    INSTRUCTION = "instruction"
    BINDING_DIRECTIVE = "binding_directive"
    LABEL = "label"
    LOCAL_LABEL = "local_label"

class AsmLine:
    def __init__(self, text):
        elements : list[str] = text.split()

        # Strip trailing comments if present.
        has_comment = any(e.startswith('#') for e in elements)
        if has_comment:
            position = 0
            for i, e in enumerate(elements):
                if e.startswith('#'):
                    position = i
            elements = elements[0:position]

        if len(elements) == 1 and elements[0][-1] == ':' and elements[0][0:-1].isnumeric():
            self._init_local_label(elements)
        if len(elements) == 1 and elements[0][-1] == ":":
            self._init_label(elements)
        elif elements[0] == ".section":
            self._init_section(elements)
        elif elements[0] in(".global", ".local"):
            self._init_binding_directive(elements)
        else:
            self._init_instruction(elements)


    def _init_instruction(self, elements):
        self.line_type = AsmLineType.INSTRUCTION
        self.instruction = elements[0]
        self.params = []

        for t in elements[1:]:
            if t.endswith(','):
                t = t[:-1]  # Remove the trailing comma

            if t.startswith("#"):
                break # Stop parsing if a trailing comment is encountered
            else:
                self.params.append(t)

    def _init_section(self, elements):
        self.line_type = AsmLineType.SECTION
        self.section_name = elements[1]

    def _init_binding_directive(self, elements):
        self.line_type = AsmLineType.BINDING_DIRECTIVE
        self.binding_type = elements[0]
        self.binding_target = elements[1]

    def _init_label(self, elements):
        self.line_type = AsmLineType.LABEL
        # Strip the colon off the end of the label.
        self.label_name = elements[0][0:-1]

    def _init_local_label(self, elements):
        self.line_type = AsmLineType.LOCAL_LABEL
        # Strip the colon off the end of the label.
        self.label_name = elements[0][0:-1]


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
