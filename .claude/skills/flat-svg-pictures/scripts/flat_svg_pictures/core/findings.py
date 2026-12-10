"""What a check reports: one finding per broken rule, with the file and line it is about."""
from __future__ import annotations

from dataclasses import dataclass

ERROR, WARNING = 'error', 'warning'


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    message: str
    level: str = ERROR

    def __str__(self) -> str:
        return '{}:{}: {} [{}] {}'.format(self.path, self.line, self.level, self.rule, self.message)
