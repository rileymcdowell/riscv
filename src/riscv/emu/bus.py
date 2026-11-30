from abc import ABC

class BusMember(ABC):
    """
    Abstract base class for devices that can be connected to the bus.
    Must have the ability to report if they are or are not responsible for a given address.
    May be able to read and write bytes at addresses they are responsible for, if implemented.
    """
    def __init__(self, base_address, size_in_bytes):
        self.base_address = base_address
        self.size_in_bytes = size_in_bytes

    def contains_address(self, address):
        above_bottom = self.base_address <= address
        below_top = address < (self.base_address + self.size_in_bytes)
        return above_bottom and below_top

    def overlaps_with(self, other):
        """
        Check if this device's address range overlaps with another device's address range.
        """
        return not (self.base_address + self.size_in_bytes <= other.base_address or
                    other.base_address + other.size_in_bytes <= self.base_address)

    def write_byte(self, address, value):
        raise NotImplementedError("write_byte may be implemented by subclasses")

    def read_byte(self, address):
        raise NotImplementedError("read_byte may be implemented by subclasses")

    def __str__(self):
        return f"{self.__class__.__name__}(base_address={self.base_address:#x}, size_in_bytes={self.size_in_bytes})"


class Bus:
    """
    A collection of BusMember devices that can be addressed by a CPU.
    The Bus is responsible for routing read and write requests to the appropriate
    device based on the address.
    """
    def __init__(self):
        self.devices = {}

    def add_device(self, device):
        """
        Add a device to the bus at its base address.
        Raises a ValueError if the device's address range overlaps with any existing device.
        """
        for d in self.devices.values():
            if device.overlaps_with(d):
                msg = f"Device {device} overlaps with existing device {d} on the bus."
                raise ValueError(msg)

        address = device.base_address
        self.devices[address] = device

    def read_byte(self, address):
        for base_address, device in self.devices.items():
            if device.contains_address(address):
                return device.read_byte(address - base_address)
        raise ValueError(f"No device found at address {address:#x}")

    def write_byte(self, address, value):
        for base_address, device in self.devices.items():
            if device.contains_address(address):
                device.write_byte(address - base_address, value)
                return
        raise ValueError(f"No device found at address {address:#x}")
