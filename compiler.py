import argparse
from tokenizer import tokenize, AsmLine
from isa import line_to_machine_code
from itertools import chain

def to_machine_code(asm_lines: list[AsmLine]):
    for line in asm_lines:
        # Process each assembly line and convert to machine code
        pass


def main():
    parser = argparse.ArgumentParser(description="RISC-V Compiler")
    parser.add_argument("-i", "--input", help="Input file to compile")
    parser.add_argument("-o", "--output", help="Output file")
    args = parser.parse_args()
    assert args.input, "Input file is required"
    if not args.output:
        args.output = "a.out"
    asm_lines = tokenize(args.input)
    with open(args.output, "wb") as f:
        for line in asm_lines:
            machine_instruction = line_to_machine_code(line)
            f.write(machine_instruction.to_bytes(4, byteorder='little'))

if __name__ == "__main__":
    main()