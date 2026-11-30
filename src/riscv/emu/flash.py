from riscv.emu.bus import BusMember

class Flash(BusMember):
    def __init__(self, base_address, size_in_bytes):
        super().__init__(base_address, size_in_bytes)
        self.data = bytearray(size_in_bytes)

    def read_byte(self, address):
        offset = address - self.base_address
        return self.data[offset]

    def load_program(self, program: bytes):
        self.data[0:0 + len(program)] = program
