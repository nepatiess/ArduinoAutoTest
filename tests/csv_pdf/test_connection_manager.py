import pytest
from app.communication.connection_manager import ConnectionManager


def test_failed_connection_does_not_fall_back(monkeypatch):
    manager = ConnectionManager()
    def fail(*args):
        raise OSError('Port unavailable')
    monkeypatch.setattr(manager.serial_client, 'connect', fail)
    with pytest.raises(OSError):
        manager.connect('COM6')
    assert manager.is_hardware_mode
    assert not manager.is_connected
    with pytest.raises(ConnectionError):
        manager.get_device()
    manager.use_simulation()
    assert manager.get_device() is manager.simulator
