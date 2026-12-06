
import serial
from serial.tools import list_ports


class SerialClient:

    def __init__(self):

        self.connection = None
        self.receive_buffer = bytearray()

    @staticmethod
    def get_available_ports():

        return [
            {
                "device": port.device,
                "description": port.description
            }
            for port in list_ports.comports()
        ]

    @property
    def is_connected(self):

        return (
            self.connection is not None
            and self.connection.is_open
        )

    def connect(self, port, baudrate=115200):

        if self.is_connected:
            self.disconnect()

        self.receive_buffer.clear()

        self.connection = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=0,
            write_timeout=1
        )

    def disconnect(self):

        try:
            if self.connection is not None:
                self.connection.close()

        finally:
            self.connection = None
            self.receive_buffer.clear()

    def send(self, message):

        if not self.is_connected:
            raise ConnectionError(
                "Seri port bağlantısı bulunmuyor."
            )

        data = (message.rstrip("\r\n") + "\n").encode(
            "utf-8"
        )

        self.connection.write(data)

    def read_messages(self):

        if not self.is_connected:
            return []

        waiting = self.connection.in_waiting

        if waiting > 0:

            data = self.connection.read(
                min(waiting, 4096)
            )

            self.receive_buffer.extend(data)

        messages = []

        while b"\n" in self.receive_buffer:

            line, remaining = self.receive_buffer.split(
                b"\n", 1
            )

            self.receive_buffer = bytearray(remaining)

            message = line.decode(
                "utf-8",
                errors="replace"
            ).strip()

            if message:
                messages.append(message)

        # Kontrolsüz bellek büyümesini önle
        if len(self.receive_buffer) > 16384:

            self.receive_buffer.clear()

            raise ValueError(
                "Seri port mesajı izin verilen "
                "uzunluğu aştı."
            )

        return messages
