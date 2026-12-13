
import time

from app.communication.serial_client import SerialClient
from app.communication.hardware_client import HardwareClient
from app.communication.simulator import ArduinoSimulator


class ConnectionManager:

    SIMULATION = "simulation"
    HARDWARE = "hardware"

    def __init__(self):

        self.serial_client = SerialClient()

        self.hardware_client = HardwareClient(
            self.serial_client
        )

        self.simulator = ArduinoSimulator()

        self.mode = self.SIMULATION

        self.port = None
        self.baudrate = 115200
        self.device_info = None

    @property
    def is_connected(self):

        return (
            self.serial_client.is_connected
            and self.hardware_client.verified
        )

    @property
    def is_hardware_mode(self):

        return self.mode == self.HARDWARE

    def get_available_ports(self):

        return self.serial_client.get_available_ports()

    def connect(self, port, baudrate=115200):

        self.disconnect()

        try:

            self.serial_client.connect(
                port,
                baudrate
            )

            # Arduino UNO seri port açıldığında
            # yeniden başlayabilir.
            time.sleep(4)

            response = self.hardware_client.ping()

            self.port = port
            self.baudrate = baudrate
            self.device_info = response

            self.mode = self.HARDWARE

            return response

        except Exception:

            self.disconnect()
            self.mode = self.HARDWARE

            raise

    def disconnect(self):

        try:

            self.serial_client.disconnect()

        finally:

            self.hardware_client.verified = False

            self.mode = self.SIMULATION

            self.port = None
            self.device_info = None

    def use_simulation(self):

        self.disconnect()

    def ping(self):

        if not self.serial_client.is_connected:

            raise ConnectionError(
                "Arduino bağlantısı bulunmuyor."
            )

        response = self.hardware_client.ping()

        self.device_info = response

        return response

    def get_device(self):

        if self.is_hardware_mode:

            if not self.is_connected:

                raise ConnectionError(
                    "Arduino bağlantısı doğrulanamadı."
                )

            return self.hardware_client

        return self.simulator

    def get_status(self):

        return {
            "mode": self.mode,
            "connected": self.is_connected,
            "port": self.port,
            "baudrate": self.baudrate,
            "device": (
                self.device_info.get("device")
                if self.device_info
                else None
            ),
            "version": (
                self.device_info.get("version")
                if self.device_info
                else None
            )
        }

    def shutdown(self):

        self.disconnect()
