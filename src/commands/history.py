from collections import deque
from copy import deepcopy


class History:
    """Store party snapshots for undo and redo within one session."""

    def __init__(self) -> None:
        self.undo: deque[dict] = deque(maxlen=80)
        self.redo: list[dict] = []

    def record(self, state: dict) -> None:
        self.undo.append(deepcopy(state))
        self.redo.clear()

    def restore(self, state: dict, back: bool) -> dict | None:
        source, target = (self.undo, self.redo) if back else (self.redo, self.undo)
        if not source:
            return None
        target.append(state)
        return source.pop()
