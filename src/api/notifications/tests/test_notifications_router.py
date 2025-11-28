import pytest

from notifications.broadcaster import manager


@pytest.mark.anyio
async def test_websocket_connect_and_disconnect():
    class FakeWS:
        async def accept(self):
            return None

    ws = FakeWS()
    manager._connections.discard(ws)
    assert len(manager._connections) == 0
    await manager.connect(ws)
    assert len(manager._connections) == 1
    await manager.disconnect(ws)
    assert len(manager._connections) == 0


@pytest.mark.anyio
async def test_broadcast_delivers_to_registered_objects():
    class FakeWS:
        def __init__(self):
            self.messages = []

        async def send_text(self, data: str):
            self.messages.append(data)

    fake = FakeWS()
    manager._connections.add(fake)

    try:
        await manager.broadcast({"type": "test", "payload": 1})
        assert fake.messages, "fake websocket should have received a message"
    finally:
        manager._connections.discard(fake)


@pytest.mark.anyio
async def test_broadcast_removes_broken_connections():
    class BrokenWS:
        async def send_text(self, data: str):
            raise RuntimeError("broken")

    broken = BrokenWS()
    manager._connections.add(broken)

    try:
        await manager.broadcast({"type": "test"})
        assert broken not in manager._connections
    finally:
        manager._connections.discard(broken)