import argparse
from dataclasses import dataclass

from riscv.emu.uart import Uart
from riscv.emu.ram import Ram
from riscv.emu.bus import Bus
from riscv.emu.cpu import Cpu
from riscv.emu.flash import Flash
from riscv.constants import BYTEORDER

@dataclass
class Executable:
    entry_address: int
    program_offset: int
    virtual_address: int
    physical_address: int
    file_size_in_bytes: int
    memory_size_in_bytes: int
    alignment: int
    program: bytes

def _read_four_byte_int(f, byteorder=BYTEORDER):
    return int.from_bytes(f.read(4), byteorder)

def _read_one_byte_int(f, byteorder=BYTEORDER):
    return int.from_bytes(f.read(1), byteorder)

def parse_elf(input_file):
    """
    We assume all inputs to the emulator are ELF format executables.
    If not, this will raise.
    """
    with open(input_file, 'rb') as f:
        # Read the ELF header (always big endian)
        magic = _read_four_byte_int(f, byteorder='big')
        assert magic == 0x7F454C46, magic # ELF File
        bitness = _read_one_byte_int(f)
        assert bitness == 0x01  # 32 Bit
        byteorder = _read_one_byte_int(f)
        assert byteorder == 0x01  # Little Endian
        elf_version = _read_one_byte_int(f)
        assert elf_version == 0x01
        os_abi = _read_one_byte_int(f)
        assert os_abi == 0x03  # Linux
        f.seek(0x18)
        entry_address = _read_four_byte_int(f)
        f.seek(0x1C)
        program_header_address = _read_four_byte_int(f)

        # Read the program header
        f.seek(program_header_address)
        program_type = _read_four_byte_int(f)
        assert program_type == 0x01 # Loadable Segment
        program_offset = _read_four_byte_int(f)
        virtual_address = _read_four_byte_int(f)
        physical_address = _read_four_byte_int(f)
        file_size_in_bytes = _read_four_byte_int(f)
        memory_size_in_bytes = _read_four_byte_int(f)
        program_flags = _read_four_byte_int(f)
        assert program_flags & 0x1 # Executable
        assert program_flags & 0x4 # Readable
        alignment = _read_four_byte_int(f)

        # Read the program
        f.seek(program_offset)
        out = f.read(file_size_in_bytes)

    return Executable(
        entry_address=entry_address,
        program_offset=program_offset,
        virtual_address=virtual_address,
        physical_address=physical_address,
        file_size_in_bytes=file_size_in_bytes,
        memory_size_in_bytes=memory_size_in_bytes,
        alignment=alignment,
        program=out,
    )


def main():
    parser = argparse.ArgumentParser(description="RISC-V Emulator")
    parser.add_argument("input_file", help="Input file containing RISC-V instructions")
    args = parser.parse_args()

    # Construct the emulator components
    bus = Bus()
    flash = Flash(base_address=0x0000_0000, size_in_bytes=1024 * 4)  # 4 KB Read-Only Flash
    ram = Ram(base_address=0x0000_1000, size_in_bytes=1024 * 4)  # 4 KB RAM
    uart = Uart(base_address=0x0000_2000)  # UART device with 8 bytes of addressable space
    bus.add_device(flash)  # Add flash to bus at address zero.
    bus.add_device(ram)  # Add main RAM to bus, just above flash.
    bus.add_device(uart)  # Add UART to bus just above RAM.
    cpu = Cpu(bus, program_counter=0x0000_0000)  # Start execution at the beginning of flash

    # Parse the input ELF
    exe = parse_elf(args.input_file)

    # Load the program into flash
    flash.load_program(exe.program)

    # Set the program counter so the CPU knows where to start.
    cpu.program_counter = exe.entry_address

    while True:
        cpu.cycle()

if __name__ == "__main__":
    main()
