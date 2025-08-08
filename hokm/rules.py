from dataclasses import dataclass
from typing import List

@dataclass
class RulesConfig:
    ranks: List[int]
    suits: List[str]
    must_follow_suit: bool = True
    tricks_per_round: int = 13
    tricks_to_win_round: int = 7
    rounds_to_win_match: int = 3

DEFAULT_RULES = RulesConfig(
    ranks=list(range(2, 15)),   # 2..14 (A=14)
    suits=["S","H","D","C"],
)
