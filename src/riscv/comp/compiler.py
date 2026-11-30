from dataclasses import dataclass
import argparse
from collections import defaultdict
from io import BytesIO

from riscv.comp.tokenizer import tokenize, AsmLine, AsmLineType
from riscv.comp.isa import line_to_machine_code
from itertools import chain
from riscv.comp.elf import generate_elf_header
from riscv.constants import BYTES_PER_INSTRUCTION

@dataclass
class SymbolTableEntry:
    section: str = None
    binding: str = None
    offset: int = None


def process_lines(asm_lines: list[AsmLine]) -> BytesIO:
    bio = BytesIO()

    current_section = ".text" # The default section if not declared.
    section_byte_offset = 0
    symbol_table = defaultdict(lambda: SymbolTableEntry)
    local_label_table = {}
    for line in asm_lines:
        if line.line_type == AsmLineType.SECTION:
            current_section = line.section_name
            section_byte_offset = 0
            continue
        elif line.line_type == AsmLineType.BINDING_DIRECTIVE:
            symbol_table[line.binding_target] = \
                SymbolTableEntry(binding=line.binding_type)
            continue
        elif line.line_type == AsmLineType.LOCAL_LABEL:
            local_label_table[line.label_name] = section_byte_offset
        elif line.line_type == AsmLineType.LABEL:
            symbol_table[line.label_name] = \
                SymbolTableEntry(section=current_section, offset=section_byte_offset)
        elif line.line_type == AsmLineType.INSTRUCTION:
            machine_instruction = line_to_machine_code(line)
            bio.write(machine_instruction.to_bytes(4, byteorder='little'))
            section_byte_offset += BYTES_PER_INSTRUCTION
        else:
            raise NotImplementedError(f"Unknown line type: {line.line_type}")

    return bio


def main():
    parser = argparse.ArgumentParser(description="RISC-V Compiler")
    parser.add_argument("-i", "--input", help="Input file to compile")
    parser.add_argument("-o", "--output", help="Output file", default='a.out')
    args = parser.parse_args()
    assert args.input, "Input file is required"
    asm_lines = tokenize(args.input)

    bio = process_lines(asm_lines)
    data_size_bytes = bio.tell()
    bio.seek(0)

    with open(args.output, "wb") as f:
        header = generate_elf_header(data_size_bytes)
        f.write(header)
        f.write(bio.getvalue())

if __name__ == "__main__":
    main()