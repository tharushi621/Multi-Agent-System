from collections import defaultdict
import threading

class MessageBus:
    """Simple publish-subscribe message bus."""
    def __init__(self):
        self.subscribers = defaultdict(list)
        self.lock = threading.Lock()

    def subscribe(self, channel, callback):
        if not isinstance(channel, str):
            raise TypeError(f"Channel must be a string, got {type(channel)}")
        with self.lock:
            self.subscribers[channel].append(callback)

    def publish(self, channel, message):
        if not isinstance(channel, str):
            raise TypeError(f"Channel must be a string, got {type(channel)}")
        with self.lock:
            targets = list(self.subscribers[channel])
        for cb in targets:
            try:
                cb(message)
            except Exception as e:
                print("MessageBus delivery error:", e)
