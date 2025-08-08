from dataclasses import dataclass
from typing import List
import random

@dataclass(frozen=True)
class Card:
    suit: str
    rank: int   # 2..14 (A=14)

def make_deck(ranks: list, suits: list) -> List[Card]:
    return [Card(s, r) for s in suits for r in ranks]

def shuffle_deck(deck: List[Card], rng: random.Random) -> List[Card]:
    deck = deck[:]
    rng.shuffle(deck)
    return deck
