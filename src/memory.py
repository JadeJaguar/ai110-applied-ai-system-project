from dataclasses import dataclass, field


@dataclass
class ConversationMemory:
    history: list[dict] = field(default_factory=list)

    def add_user(self, text: str) -> None:
        self.history.append({"role": "user", "text": text})

    def add_assistant(self, text: str) -> None:
        self.history.append({"role": "model", "text": text})

    def get_history(self) -> list[dict]:
        return self.history.copy()

    def clear(self) -> None:
        self.history.clear()

    def is_empty(self) -> bool:
        return len(self.history) == 0
