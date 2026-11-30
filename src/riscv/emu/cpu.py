from dataclasses import dataclass
from typing import List
from riscv.constants import BYTEORDER
import riscv.constants as rvconst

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

    # Inferred post-parsing.
    name: str = None

    def _infer_name(self) -> str:
        if self.opcode == rvconst.REGISTER_MATH_OPCODE and self.funct3 == 0x0 and self.funct7 == 0x00:
            return "ADD"
        elif self.opcode == rvconst.IMMEDIATE_MATH_OPCODE and self.funct3 == 0x0:
            return "ADDI"
        else:
            return "UNKNOWN"

    def _parse_r_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder=BYTEORDER)
        rd = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        rs2 = (instruction_int >> 20) & 0b11111
        funct7 = (instruction_int >> 25) & 0b1111111
        return Instruction(opcode=opcode, rd=rd, rs1=rs1, rs2=rs2, imm=0, funct3=funct3, funct7=funct7)

    def _parse_i_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder=BYTEORDER)
        rd = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        imm = (instruction_int >> 20) & 0b111111111111
        return Instruction(opcode=opcode, rd=rd, rs1=rs1, rs2=0, imm=imm, funct3=funct3, funct7=0)

    def _parse_s_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder=BYTEORDER)
        imm_0 = (instruction_int >> 7) & 0b11111
        funct3 = (instruction_int >> 12) & 0b111
        rs1 = (instruction_int >> 15) & 0b11111
        rs2 = (instruction_int >> 20) & 0b11111
        imm_1 = (instruction_int >> 25) & 0b1111111
        imm = (imm_1 << 5) | imm_0
        return Instruction(opcode=opcode, rd=0, rs1=rs1, rs2=rs2, imm=imm, funct3=funct3, funct7=0)

    def _parse_u_fmt(bytes_data: bytes, opcode: int):
        instruction_int = int.from_bytes(bytes_data, byteorder=BYTEORDER)
        rd = (instruction_int >> 7) & 0b11111
        imm = (instruction_int >> 12) & 0b11111111111111111111
        return Instruction(opcode=opcode, rd=rd, rs1=0, rs2=0, imm=imm)

    def from_bytes(bytes_data: bytes):
        instruction_int = int.from_bytes(bytes_data, byteorder=BYTEORDER)
        opcode = instruction_int & 0b1111111

        instruction = None

        if opcode in rvconst.R_FORMAT_OPCODES:
            instruction = Instruction._parse_r_fmt(bytes_data, opcode)
        elif opcode in rvconst.I_FORMAT_OPCODES:
            instruction = Instruction._parse_i_fmt(bytes_data, opcode)
        elif opcode in rvconst.S_FORMAT_OPCODES:
            instruction = Instruction._parse_s_fmt(bytes_data, opcode)
        elif opcode in rvconst.U_FORMAT_OPCODES:
            instruction = Instruction._parse_u_fmt(bytes_data, opcode)
        else:
            raise ValueError(f"Unknown opcode: {opcode}")

        # After parsing, infer the instruction name based on opcode and funct3/funct7
        instruction.name = instruction._infer_name()

        # Return the parsed instruction object
        return instruction

    def __str__(self):
        return f"Instruction[{self.name}](opcode={self.opcode}, rd={self.rd}, rs1={self.rs1}, rs2={self.rs2}, imm={self.imm})"

def get_instruction(program: bytes):
    instruction_bytes = program[:BYTES_PER_INSTRUCTION]
    instruction = Instruction.from_bytes(instruction_bytes)
    return program[BYTES_PER_INSTRUCTION:], instruction


class Register32:
    """
    A simple 32-bit register class that can hold an integer value.
    Our RISC-V CPU will have 32 of these registers, each capable of holding a 32-bit integer.
    """
    def __init__(self, name, initial_value=0):
        self.name = name
        self.value = initial_value

    def read(self):
        return self.value

    def write(self, value):
        self.value = value

    def __add__(self, other):
        if isinstance(other, Register32):
            return self.value + other.value
        elif isinstance(other, int):
            return self.value + other
        else:
            raise TypeError("Unsupported type for addition with Register32")

    def __str__(self):
        return f"Register({self.name}={self.value})"

REGISTER_NAMES = [
    "zero",  # Always zero
    "ra",  # Return address
    "sp",  # Stack pointer
    "gp",  # Global pointer
    "tp",  # Thread pointer
    "t0", "t1", "t2",  # Temporary registers
    "s0", "fp", "s1",  # Saved registers
    "a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7",  # Function arguments and return values
    "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11",  # Saved registers
    "t3", "t4", "t5", "t6"  # Temporary registers
]

class RegisterList(List):
    """
    A collection of 32 Register32 instances, representing the registers of a RISC-V CPU.
    A list subclass that overrides __getitem__ to allow access by register
    name or index.
    """
    def __init__(self, names: List[str]):
        super().__init__([Register32(name) for name in names])
        self.name_to_index = {name: index for index, name in enumerate(names)}

    def __getitem__(self, name_or_index):
        """
        Get a register by its name or index.
        Infer which is requested based on the type of the argument.
        """
        if isinstance(name_or_index, str):
            index = self.name_to_index.get(name_or_index)
            if index is None:
                raise KeyError(f"Register name '{name_or_index}' not found.")
        elif isinstance(name_or_index, int):
            index = name_or_index
        else:
            raise TypeError("Register access must be by name (str) or index (int).")

        return super().__getitem__(index)

    def __str__(self):
        return ", ".join(str(reg) for reg in self)

class Cpu:
    def __init__(self, bus, program_counter):
        self.bus = bus
        self.program_counter = Register32("pc", program_counter)
        self.registers = RegisterList(REGISTER_NAMES)


    def cycle(self):
        # Fetch the instruction from the bus
        instruction_int = 0
        for i in range(4):  # Assuming 4 bytes per instruction
            next_byte = self.bus.read_byte(self.program_counter + i)
            instruction_int |= next_byte << (8 * i)
        if instruction_int == 0:
            print("Encountered a zero instruction. Halting execution.")
            exit(0)
        instruction = Instruction.from_bytes(instruction_int.to_bytes(4, byteorder=BYTEORDER))

        # Execute the instruction.
        name = instruction.name
        args = [instruction.rd, instruction.rs1, instruction.rs2, instruction.imm, instruction.funct3, instruction.funct7]
        inst = getattr(self, name.lower(), None)
        inst(self, *args)


    def add(self, opcode, rd, rs1, rs2, imm, funct3, funct7):
        """
        The ADD instruction adds the values in registers rs1 and rs2 and stores the result in register rd.
        """
        rs1_r = self.registers[rs1]
        rs2_r = self.registers[rs2]
        rd_r = self.registers[rd]

        rd_r.write(rs1_r.read() + rs2_r.read())
        print(f"Executed ADD: {rs1_r.name}({rs1_r.read()}) + {rs2_r.name}({rs2_r.read()}) = {rd_r.name}({rd_r.read()})")

        # Move to the next instruction
        self.program_counter += 4


    def addi(self, opcode, rd, rs1, rs2, imm, funct3, funct7):
        """
        The ADDI instruction adds the value in register rs1 and the immediate value imm and stores the result in register rd.
        """
        rs1_r = self.registers[rs1]
        rd_r = self.registers[rd]

        rd_r.write(rs1_r.read() + imm)
        print(f"Executed ADDI: {rs1_r.name}({rs1_r.read()}) + {imm} = {rd_r.name}({rd_r.read()})")

        # Move to the next instruction.
        self.program_counter += 4
