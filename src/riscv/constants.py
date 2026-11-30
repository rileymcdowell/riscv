BYTEORDER = "little"

BYTES_PER_INSTRUCTION = 4

# Opcode constants for RISC-V instructions

REGISTER_MATH_OPCODE = 0b0110011
IMMEDIATE_MATH_OPCODE = 0b0010011
LOAD_OPCODE = 0b0000011
STORE_OPCODE = 0b0100011
BRANCH_OPCODE = 0b1100011
JUMP_LINK_OPCODE = 0b1101111
JUMP_LINK_REGISTER_OPCODE = 0b1100111
LOAD_UPPER_IMMEDIATE_OPCODE = 0b0110111

R_FORMAT_OPCODES = [REGISTER_MATH_OPCODE]
I_FORMAT_OPCODES = [IMMEDIATE_MATH_OPCODE, LOAD_OPCODE, JUMP_LINK_REGISTER_OPCODE]
S_FORMAT_OPCODES = [STORE_OPCODE]
U_FORMAT_OPCODES = [JUMP_LINK_OPCODE]

REGISTER_NAMES = [
    "zero", # Hard-wired zero
    "ra", # Return address
    "sp", # Stack pointer
    "gp", # Global pointer
    "tp", # Thread pointer
    "t0", # Temporary register
    "t1", # Temporary register
    "t2", # Temporary register
    "s0", # Saved register
    "fp", # Frame pointer (duplicate of s0)
    "s1", # Saved register
    "a0", # Function argument / return value
    "a1", # Function argument / return value
    "a2", # Function argument
    "a3", # Function argument
    "a4", # Function argument
    "a5", # Function argument
    "a6", # Function argument
    "a7", # Function argument
    "s2", # Saved register
    "s3", # Saved register
    "s4", # Saved register
    "s5", # Saved register
    "s6", # Saved register
    "s7", # Saved register
    "s8", # Saved register
    "s9", # Saved register
    "s10", # Saved register
    "s11", # Saved register
    "t3", # Temporary register
    "t4", # Temporary register
    "t5", # Temporary register
    "t6", # Temporary register
]