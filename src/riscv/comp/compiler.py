import argparse
from io import BytesIO
from riscv.comp.tokenizer import tokenize, AsmLine
from riscv.comp.isa import line_to_machine_code
from itertools import chain
from riscv.comp.elf import generate_elf_header

def to_machine_code(asm_lines: list[AsmLine]):
    for line in asm_lines:
        # Process each assembly line and convert to machine code
        pass


def main():
    parser = argparse.ArgumentParser(description="RISC-V Compiler")
    parser.add_argument("-i", "--input", help="Input file to compile")
    parser.add_argument("-o", "--output", help="Output file", default='a.out')
    args = parser.parse_args()
    assert args.input, "Input file is required"
    asm_lines = tokenize(args.input)
    bio = BytesIO()
    for line in asm_lines:
        machine_instruction = line_to_machine_code(line)
        bio.write(machine_instruction.to_bytes(4, byteorder='little'))

    data_size_bytes = bio.tell()
    bio.seek(0)

    with open(args.output, "wb") as f:
        header = generate_elf_header(data_size_bytes)
        f.write(header)
        f.write(bio.getvalue())

if __name__ == "__main__":
    main()