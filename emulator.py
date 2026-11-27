import argparse
from dataclasses import dataclass

BYTES_PER_INSTRUCTION = 4

@dataclass
class Instruction:
    opcode: int
    rd: int
    rs1: int
    rs2: int
    imm: int
    funct3: int
    funct7: int

    def instruction_name(self):
        if self.opcode == 0b0110011 and self.funct3 == 0x0 and self.funct7 == 0x00:
            return "ADD"
        elif self.opcode == 0b0010011 and self.funct3 == 0x0:
            return "ADDI"
        else:
            return "UNKNOWN"

    def parse_r_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder='little')
        rd = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        rs2 = (instruction_int >> 20) & 0b11111
        funct7 = (instruction_int >> 25) & 0b1111111
        return Instruction(opcode=opcode, rd=rd, rs1=rs1, rs2=rs2, imm=0, funct3=funct3, funct7=funct7)

    def parse_i_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder='little')
        rd = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        imm = (instruction_int >> 20) & 0b111111111111
        return Instruction(opcode=opcode, rd=rd, rs1=rs1, rs2=0, imm=imm, funct3=funct3, funct7=0)

    def parse_s_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder='little')
        imm_0 = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        rs2 = (instruction_int >> 20) & 0b11111
        imm_1 = (instruction_int >> 25) & 0b1111111
        imm = (imm_1 << 5) | imm_0
        return Instruction(opcode=opcode, rd=0, rs1=rs1, rs2=rs2, imm=imm, funct3=funct3, funct7=0)

    def parse_u_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder='little')
        rd = (instruction_int >> 7) & 0b11111
        imm = (instruction_int >> 12) & 0b11111111111111111111
        return Instruction(opcode=opcode, rd=rd, rs1=0, rs2=0, imm=imm)

    def from_bytes(bytes_data: bytes):
        instruction_int = int.from_bytes(bytes_data, byteorder='little')
        opcode = instruction_int & 0b1111111

        if opcode in (0b0110011,):
            return Instruction.parse_r_fmt(bytes_data, opcode)
        elif opcode in (0b0010011,):
            return Instruction.parse_i_fmt(bytes_data, opcode)
        else:
            raise ValueError(f"Unknown opcode: {opcode}")

    def __str__(self):
        name = self.instruction_name() 
        return f"Instruction[{name}](opcode={self.opcode}, rd={self.rd}, rs1={self.rs1}, rs2={self.rs2}, imm={self.imm})"

def get_instruction(program: bytes):
    instruction_bytes = program[:BYTES_PER_INSTRUCTION]
    instruction = Instruction.from_bytes(instruction_bytes)
    print(instruction)
    return program[BYTES_PER_INSTRUCTION:], instruction


def main():
    parser = argparse.ArgumentParser(description="RISC-V Emulator")
    parser.add_argument("input_file", help="Input file containing RISC-V instructions")
    args = parser.parse_args()  

    with open(args.input_file, "rb") as f:
        program = f.read()

    while True:
        program, instruction = get_instruction(program)
        if not instruction:
            break
        if not program:
            break
        # Process the instruction

if __name__ == "__main__":
    main()