#!/usr/bin/env python3
"""Futex — fast userspace mutex with kernel-assisted blocking."""
import threading

class Futex:
    UNLOCKED, LOCKED, CONTENDED = 0, 1, 2
    def __init__(self):
        self._state = self.UNLOCKED
        self._lock = threading.Lock()
        self._waiters = threading.Condition(self._lock)
    def lock(self):
        with self._lock:
            if self._state == self.UNLOCKED:
                self._state = self.LOCKED; return
        while True:
            with self._lock:
                old = self._state; self._state = self.CONTENDED
                if old == self.UNLOCKED: return
            with self._waiters: self._waiters.wait(timeout=0.001)
    def unlock(self):
        with self._lock:
            old = self._state; self._state = self.UNLOCKED
        if old == self.CONTENDED:
            with self._waiters: self._waiters.notify()
    def __enter__(self): self.lock(); return self
    def __exit__(self, *a): self.unlock()

if __name__ == "__main__":
    ftx = Futex(); counter = [0]
    def worker():
        for _ in range(1000):
            with ftx: counter[0] += 1
    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"Counter: {counter[0]} (expected 4000)")
