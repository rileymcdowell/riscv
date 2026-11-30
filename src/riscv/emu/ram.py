from riscv.emu.bus import BusMember

class Ram(BusMember):
    def __init__(self, base_address, size_in_bytes):
        super().__init__(base_address, size_in_bytes)
        self.data = bytearray(size_in_bytes)

    def read_byte(self, address):
        offset = address - self.base_address
        return self.data[offset]

    def write_byte(self, address, value):
        offset = address - self.base_address
        self.data[offset] = value
