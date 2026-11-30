import sys
from riscv.emu.bus import BusMember

class Uart(BusMember):
    """
    A 32-bit UART device, using 32-bit word alignment.
    Register Map:
      0x00: Transmit Holding / Receive Buffer Register (read/write, byte)
      0x05: Line Status Register (read-only, byte)

    """

    # Registers
    RBR_THR_OFFSET = 0x00
    LSR_OFFSET = 0x05 * 4
    LSR__DATA_NOT_READY = 0x0
    LSR__DATA_READY = 0x01
    LSR__THR_EMPTY = 0x20
    LSR__TRANSMITTER_EMPTY = 0x40


    def __init__(self, base_address):
        # Total size is 8 bytes, but we only use 2 registers (RBR/THR and LSR)
        super().__init__(base_address, size_in_bytes=8)
        self.out = sys.stdout.buffer
        self.rx = bytearray()


    def write_byte(self, address,value):
        offset = address - self.base_address
        if offset == self.RBR_THR_OFFSET:
            self.out.write(bytes([value]))
            self.out.flush()


    def read_byte(self, address):
        offset = address - self.base_address

        if offset == self.RBR_THR_OFFSET:
            if self.rx:
                return self.rx.pop(0)
            else:
                return 0  # No data available
        elif offset == self.LSR_OFFSET:
            # Line Status Register (LSR)
            thr_empty = self.LSR__THR_EMPTY
            transmitter_empty = self.LSR__TRANSMITTER_EMPTY
            data_ready = self.LSR__DATA_READY if self.rx else self.LSR__DATA_NOT_READY
            # We return a bit field indicating the status of the UART.
            return thr_empty | transmitter_empty | data_ready
        else:
            raise ValueError(f"Invalid read address for UART: {address:#x}")
