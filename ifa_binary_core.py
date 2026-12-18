#!/usr/bin/env python3
"""
Ifa Binary Core – Prototype
Structural encoding, casting simulation, and basic lookup for the 256 Odu.
Educational / research tool only. Does NOT perform traditional Ifa consultation.
"""

from __future__ import annotations
import random
from typing import Dict, List
from dataclasses import dataclass

# Single mark (I) = 1, Double mark (II) = 0
PRINCIPAL_ODU: List[Dict] = [
    {"bits": 0b1111, "name": "Eji Ogbe", "short": "Ogbe", "meaning_hint": "Light, beginnings, clarity"},
    {"bits": 0b0000, "name": "Oyeku Meji", "short": "Oyeku", "meaning_hint": "Darkness, endings, rest, transition"},
    {"bits": 0b0110, "name": "Iwori Meji", "short": "Iwori", "meaning_hint": "Insight, contemplation"},
    {"bits": 0b1001, "name": "Odi Meji", "short": "Odi", "meaning_hint": "Sealing, containment"},
    {"bits": 0b1100, "name": "Irosun Meji", "short": "Irosun", "meaning_hint": "Memory, protection of the head"},
    {"bits": 0b0011, "name": "Owonrin Meji", "short": "Owonrin", "meaning_hint": "Change, movement"},
    {"bits": 0b1000, "name": "Obara Meji", "short": "Obara", "meaning_hint": "Strength, assertion"},
    {"bits": 0b0001, "name": "Okanran Meji", "short": "Okanran", "meaning_hint": "New direction, decision"},
    {"bits": 0b1110, "name": "Ogunda Meji", "short": "Ogunda", "meaning_hint": "Work, iron, clearing obstacles"},
    {"bits": 0b0111, "name": "Osa Meji", "short": "Osa", "meaning_hint": "Wind, sudden change"},
    {"bits": 0b0100, "name": "Ika Meji", "short": "Ika", "meaning_hint": "Complexity, caution"},
    {"bits": 0b0010, "name": "Oturupon Meji", "short": "Oturupon", "meaning_hint": "Pressure, testing"},
    {"bits": 0b1011, "name": "Otura Meji", "short": "Otura", "meaning_hint": "Peace, settlement"},
    {"bits": 0b1101, "name": "Irete Meji", "short": "Irete", "meaning_hint": "Good fortune, increase"},
    {"bits": 0b1010, "name": "Ose Meji", "short": "Ose", "meaning_hint": "Victory, sweetness"},
    {"bits": 0b0101, "name": "Ofun Meji", "short": "Ofun", "meaning_hint": "Purity, completion, white cloth"},
]

BITS_TO_ODU: Dict[int, Dict] = {odu["bits"]: odu for odu in PRINCIPAL_ODU}
SENIORITY_ORDER = PRINCIPAL_ODU


@dataclass
class OduSign:
    right: int
    left: int
    right_name: str
    left_name: str
    full_name: str
    is_meji: bool
    binary_8bit: str
    integer: int

    def __str__(self) -> str:
        return f"{self.full_name}  [{self.binary_8bit}]  (R={self.right:04b} L={self.left:04b})"


def pattern_to_marks(bits: int) -> str:
    s = f"{bits:04b}"
    return " ".join("I" if c == "1" else "II" for c in s)


def make_odu(right: int, left: int) -> OduSign:
    if not (0 <= right <= 15 and 0 <= left <= 15):
        raise ValueError("Legs must be 0-15")
    r_odu = BITS_TO_ODU[right]
    l_odu = BITS_TO_ODU[left]
    is_meji = right == left
    full_name = r_odu["name"] if is_meji else f"{r_odu['short']}-{l_odu['short']}"
    binary_8 = f"{right:04b}{left:04b}"
    integer = (right << 4) | left
    return OduSign(
        right=right, left=left,
        right_name=r_odu["name"], left_name=l_odu["name"],
        full_name=full_name, is_meji=is_meji,
        binary_8bit=binary_8, integer=integer,
    )


def cast_random() -> OduSign:
    return make_odu(random.randint(0, 15), random.randint(0, 15))


def from_binary_string(bin_str: str) -> OduSign:
    cleaned = bin_str.replace(" ", "").replace("|", "").replace("I", "1").replace("II", "0")
    if len(cleaned) != 8 or any(c not in "01" for c in cleaned):
        raise ValueError("Expected 8-bit binary string (0/1)")
    return make_odu(int(cleaned[:4], 2), int(cleaned[4:], 2))


def list_all_meji() -> List[OduSign]:
    return [make_odu(odu["bits"], odu["bits"]) for odu in SENIORITY_ORDER]


def print_meji_table():
    print("\n=== 16 Principal Odu (Meji) ===\n")
    print(f"{'Bits':<6} {'Name':<18} {'Marks':<20} {'Hint'}")
    print("-" * 75)
    for odu in SENIORITY_ORDER:
        marks = pattern_to_marks(odu["bits"])
        print(f"{odu['bits']:04b}  {odu['name']:<18} {marks:<20} {odu['meaning_hint']}")


def demo():
    print("=" * 60)
    print("Ifa Binary Core")
    print("Structural tool only. Not a traditional consultation.")
    print("=" * 60)
    print_meji_table()
    print("\n--- Random Cast Simulation ---")
    for _ in range(5):
        print(cast_random())
    print("\n--- Example: Eji Ogbe (all open) ---")
    print(make_odu(0b1111, 0b1111))
    print("\n--- Example: Oyeku Meji (all closed) ---")
    print(make_odu(0b0000, 0b0000))
    print("\n--- From binary string '11110000' ---")
    print(from_binary_string("11110000"))


if __name__ == "__main__":
    demo()
