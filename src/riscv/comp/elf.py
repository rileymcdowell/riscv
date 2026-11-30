from riscv.constants import BYTEORDER

def _int_as_four_bytes(i: int) -> bytes:
    return i.to_bytes(4, BYTEORDER)

def _int_as_two_bytes(i: int) -> bytes:
    return i.to_bytes(2, BYTEORDER)


PH_TYPE_LOADABLE_SEGMENT = 0x0000_0001
PH_FLAGS_RWX = 0x0000_0000 | 0x01 | 0x02 | 0x04
PH_OFFSET = 0x0000_0000
PH_VIRTUAL_ADDRESS = 0x0000_0000
PH_PHYSICAL_ADDRESS = PH_VIRTUAL_ADDRESS
PH_PAGE_SIZE = 0x0000_0800 # 2 KB

def generate_program_header(code_size_in_bytes: int):
    out = bytearray()
    out.extend(_int_as_four_bytes(PH_TYPE_LOADABLE_SEGMENT))  # Type Loadable Segment
    out.extend(_int_as_four_bytes(PH_OFFSET))  # Offset of the Segment in the image
    out.extend(_int_as_four_bytes(PH_VIRTUAL_ADDRESS))  # Virtual address of the offset
    out.extend(_int_as_four_bytes(PH_PHYSICAL_ADDRESS))   # Physical address
    # Size is about the section, ELF, Program header, and code
    size = EH_ELF_HEADER_SIZE_32_BIT + \
      (EH_PROGRAM_HEADER_ENTRY_SIZE * EH_PROGRAM_HEADER_ENTRY_COUNT) + \
      code_size_in_bytes
    out.extend(_int_as_four_bytes(size))  # Total file size
    out.extend(_int_as_four_bytes(size))  # Total bytes of memory occupied (1 MB)
    out.extend(_int_as_four_bytes(PH_FLAGS_RWX))  # Flags (read/write/execute)
    out.extend(_int_as_four_bytes(PH_PAGE_SIZE))  # 4KB page size

    return out


EH_MAGIC_NUMBER_INIT = 0x7F
EH_BITNESS_32 = 0x01
EH_ENDIANNESS_LITTLE = 0x01
EH_ELF_VERSION_ONE = 0x01
EH_OS_ABI_LINUX = 0x03
EH_ABI_VERSION_IGNORED = 0x00
EH_OBJECT_TYPE_EXECUTABLE = 0x0002
EH_MACHINE_ISA_RISCV = 0x00F3
EH_ELF_VERSION_ONE_4BYTE = 0x0000_0001
EH_ENTRY_POINT_PROGRAM_START = 0x0000_0054 # In virtual memory, after the elf header and program header
EH_PROGRAM_HEADER_OFFSET_AFTER_ELF = 0x34  # Immediately following the ELF header
EH_SECTION_HEADER_NOT_SET = 0x0000_0000
EH_ELF_HEADER_SIZE_32_BIT = 52
EH_PROGRAM_HEADER_ENTRY_SIZE = 0x20 # Typical 32-bit entry
EH_PROGRAM_HEADER_ENTRY_COUNT = 0x01 # One program header
EH_SECTION_HEADER_ENTRY_SIZE = 0x28 # Typical 32-bit entry
EH_SECTION_HEADER_ENTRY_COUNT = 0x00 # No section headers
EH_SECTION_HEADER_SECTION_NAME_INDEX = 0x00 # Zero is undefined.
EH_FLAGS_RV32I = 0x0000_0000  # Basic RISC-V, no special hardware or ISA features

def generate_elf_header(code_size_in_bytes) -> bytes:
    """
    RISC-V 32-bit ELF header generator
    """
    out = bytearray()
    # ELF Magic Numbers (0x00 - 0x03)
    out.append(EH_MAGIC_NUMBER_INIT)
    out.extend("ELF".encode("ascii"))

    out.append(EH_BITNESS_32)  # Bitness format (0x04)
    out.append(EH_ENDIANNESS_LITTLE)  # Endianness (0x05)
    out.append(EH_ELF_VERSION_ONE)  # ELF Version (0x06)
    out.append(EH_OS_ABI_LINUX)  # Target ABI (0x07)
    out.append(EH_ABI_VERSION_IGNORED)  # ABI Version (ignored) (0x08)
    out.extend((0x00,)*7)  # Reserved Padding (0x09 - 0x0F)
    out.extend(_int_as_two_bytes(EH_OBJECT_TYPE_EXECUTABLE))  # Object File Type (0x10 - 0x11)
    out.extend(_int_as_two_bytes(EH_MACHINE_ISA_RISCV))  # ISA (0x12-0x13)
    out.extend(_int_as_four_bytes(EH_ELF_VERSION_ONE_4BYTE))  # ELF Version (again, but more bytes) (0x14-0x17)
    out.extend(_int_as_four_bytes(EH_ENTRY_POINT_PROGRAM_START))  # Entry Point offset (0x18-0x1B)
    out.extend(_int_as_four_bytes(EH_PROGRAM_HEADER_OFFSET_AFTER_ELF))  # Program header offset (0x1C-0x1F)
    out.extend(_int_as_four_bytes(EH_SECTION_HEADER_NOT_SET))  # Section header not set (0x20-0x23)
    out.extend(_int_as_four_bytes(EH_FLAGS_RV32I))  # Flags (0x24-0x27)
    out.extend(_int_as_two_bytes(EH_ELF_HEADER_SIZE_32_BIT))  # ELF Header Size (0x28-0x29)
    out.extend(_int_as_two_bytes(EH_PROGRAM_HEADER_ENTRY_SIZE))  # Program header table entry size (0x2A-0x2B)
    out.extend(_int_as_two_bytes(EH_PROGRAM_HEADER_ENTRY_COUNT)) # Number of entries in program header (0x2C-0x2D)
    out.extend(_int_as_two_bytes(EH_SECTION_HEADER_ENTRY_SIZE))  # Section header table entry size (0x2E-0x2F)
    out.extend(_int_as_two_bytes(EH_SECTION_HEADER_ENTRY_COUNT))  # Number of entries in the section header (0x30-0x31)
    out.extend(_int_as_two_bytes(EH_SECTION_HEADER_SECTION_NAME_INDEX)) # Index of section names

    out.extend(generate_program_header(code_size_in_bytes))

    return out
