#!/usr/bin/env python3
"""
Ikin and opele structural simulators.

Educational only — not consecrated instruments or traditional consultation.
"""

from __future__ import annotations

import random
from typing import List, Literal, Optional, TypedDict

from ifa_binary_core import make_odu, OduSign

Mark = Literal[0, 1]  # 1 = single/open (I), 0 = double/closed (II)


class IkinDraw(TypedDict):
    remaining: int
    mark: Optional[Mark]


def draw_ikin(stay_rate: float = 0.14) -> IkinDraw:
    """
    Sixteen nuts in the left hand; the right hand takes most of them.
    1 remaining -> single mark (1). 2 remaining -> double mark (0).
    Any other count is discarded.
    """
    remaining = sum(1 for _ in range(16) if random.random() < stay_rate)
    if remaining == 1:
        return {"remaining": remaining, "mark": 1}
    if remaining == 2:
        return {"remaining": remaining, "mark": 0}
    return {"remaining": remaining, "mark": None}


def cast_opele() -> List[Mark]:
    """Eight pods; each lands open (1) or closed (0) in one throw."""
    return [1 if random.random() < 0.5 else 0 for _ in range(8)]


def odu_from_marks(marks: List[Mark]) -> OduSign:
    """Right leg = marks[0:4] (top->bottom), left leg = marks[4:8]."""
    if len(marks) != 8:
        raise ValueError("A figure needs eight marks.")

    def pack(slice_: List[Mark]) -> int:
        acc = 0
        for bit in slice_:
            acc = (acc << 1) | bit
        return acc

    return make_odu(pack(marks[0:4]), pack(marks[4:8]))
