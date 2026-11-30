from dataclasses import dataclass
import enum
from riscv.comp.tokenizer import AsmLine
from riscv.constants import BYTEORDER, REGISTER_NAMES
import riscv.constants as rvconst


_REGISTER_NAME_TO_INDEX = {x:i for i, x in enumerate(REGISTER_NAMES)}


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
            rd, rs1, rs2 = args
            return self.funct7 << 25 | rs2 << 20 | rs1 << 15 | self.funct3 << 12 | rd << 7 | self.opcode
        elif self.format == InstructionFormat.I:
            rd, rs1, imm = args
            return imm << 20 | rs1 << 15 | self.funct3 << 12 | rd << 7 | self.opcode
        elif self.format == InstructionFormat.U:
            rd, imm = args
            return imm << 12 | rd << 7 | self.opcode
        else:
            raise NotImplemented(f"Instruction format {self.format} not implemented.")

INSTRUCTIONS = dict(map(lambda x: (x.name, x), [
    Instruction("add", InstructionFormat.R, rvconst.REGISTER_MATH_OPCODE, 0x0, 0x00),
    Instruction("sub", InstructionFormat.R, rvconst.REGISTER_MATH_OPCODE, 0x0, 0x20),
    Instruction("addi", InstructionFormat.I, rvconst.IMMEDIATE_MATH_OPCODE, 0x0, None),
    Instruction("lui", InstructionFormat.U, rvconst.LOAD_UPPER_IMMEDIATE_OPCODE, None, None),
    Instruction("lb", InstructionFormat.I, rvconst.LOAD_OPCODE, 0x0, None),
    Instruction("jal", InstructionFormat.J, rvconst.JUMP_LINK_OPCODE, None, None),
    Instruction("beq", InstructionFormat.B, rvconst.BRANCH_OPCODE, 0x0, None)
]))

def line_to_machine_code(line: AsmLine) -> int:
    if line.instruction not in INSTRUCTIONS:
        raise ValueError(f"Unknown instruction: {line.instruction}")
    instruction = INSTRUCTIONS[line.instruction]
    return instruction.render(line.params)
