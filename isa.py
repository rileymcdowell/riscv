from dataclasses import dataclass
import enum
from tokenizer import AsmLine

_REGISTER_NAME_TO_INDEX = {
    "zero": 0, # Hard-wired zero
    "ra": 1, # Return address
    "sp": 2, # Stack pointer
    "gp": 3, # Global pointer
    "tp": 4, # Thread pointer
    "t0": 5, # Temporary register
    "t1": 6, # Temporary register
    "t2": 7, # Temporary register
    "s0": 8, # Saved register
    "fp": 8, # Frame pointer (duplicate of s0)
    "s1": 9, # Saved register
    "a0": 10, # Function argument / return value
    "a1": 11, # Function argument / return value
    "a2": 12, # Function argument
    "a3": 13, # Function argument
    "a4": 14, # Function argument
    "a5": 15, # Function argument
    "a6": 16, # Function argument
    "a7": 17, # Function argument
    "s2": 18, # Saved register
    "s3": 19, # Saved register
    "s4": 20, # Saved register
    "s5": 21, # Saved register
    "s6": 22, # Saved register
    "s7": 23, # Saved register
    "s8": 24, # Saved register
    "s9": 25, # Saved register
    "s10": 26, # Saved register
    "s11": 27, # Saved register
    "t3": 28, # Temporary register
    "t4": 29, # Temporary register
    "t5": 30, # Temporary register
    "t6": 31 # Temporary register
}

def _token_to_bytes(token: str) -> int:
    if token in _REGISTER_NAME_TO_INDEX:
        return _REGISTER_NAME_TO_INDEX[token]
    if token.isdigit():
        return int(token)
    raise ValueError(f"Invalid token: {token}")

class InstructionFormat(enum.Enum):
    R = 1
    I = 2
    S = 3
    B = 4
    U = 6
    J = 5

@dataclass
class Instruction:
    name: str 
    format: InstructionFormat
    opcode: int
    funct3: int
    funct7: int

    def render(self, args: list[int]) -> int:
        for i, arg in enumerate(args):
            args[i] = _token_to_bytes(arg)
        if self.format == InstructionFormat.R:
            rs2, rs1, rd = args 
            return self.funct7 << 25 | rs2 << 20 | rs1 << 15 | self.funct3 << 12 | rd << 7 | self.opcode
        if self.format == InstructionFormat.I:
            imm, rs1, rd = args
            return imm << 20 | rs1 << 15 | self.funct3 << 12 | rd << 7 | self.opcode
        if self.format == InstructionFormat.U:
            imm, rd = args
            return imm << 12 | rd << 7 | self.opcode

INSTRUCTIONS = dict(map(lambda x: (x.name, x), [ 
    Instruction("add", InstructionFormat.R, 0b0110011, 0x00, 0x00),
    Instruction("sub", InstructionFormat.R, 0x0110011, 0x00, 0x20),
    Instruction("addi", InstructionFormat.I, 0b0010011, 0x00, None),
    Instruction("lui", InstructionFormat.U, 0b0110111, None, None),
]))

def line_to_machine_code(line: AsmLine) -> int:
    if line.instruction not in INSTRUCTIONS:
        raise ValueError(f"Unknown instruction: {line.instruction}")
    instruction = INSTRUCTIONS[line.instruction]
    return instruction.render(line.params)
