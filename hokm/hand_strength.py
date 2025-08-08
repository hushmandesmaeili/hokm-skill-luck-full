from typing import List, Optional, Dict
from .cards import Card

def hand_strength_v0(hand: List[Card], trump: Optional[str]) -> float:
    # HCP + simple length bonuses
    hcp = 0.0
    for c in hand:
        if c.rank == 14: hcp += 4
        elif c.rank == 13: hcp += 3
        elif c.rank == 12: hcp += 2
        elif c.rank == 11: hcp += 1
    suits = {}
    for c in hand: suits[c.suit] = suits.get(c.suit, 0) + 1
    bonus = 0.0
    for s, cnt in suits.items():
        if trump and s == trump:
            bonus += 0.5 * cnt
        else:
            if cnt > 3: bonus += 0.25 * (cnt - 3)
    return hcp + bonus

def hand_strength_v1(hand: List[Card], trump: Optional[str]) -> float:
    # Improved: HCP + sequences + trump emphasis + shortness + long suit bonus
    score = 0.0
    for c in hand:
        if c.rank == 14: score += 4
        elif c.rank == 13: score += 3
        elif c.rank == 12: score += 2
        elif c.rank == 11: score += 1
    suits = {}
    for c in hand: suits[c.suit] = suits.get(c.suit, 0) + 1

    def has(rank, suit): return any(c.rank==rank and c.suit==suit for c in hand)
    for s, cnt in suits.items():
        if cnt >= 2:
            if has(14,s) and has(13,s): score += 0.3
            if has(13,s) and has(12,s): score += 0.3
            if has(12,s) and has(11,s): score += 0.3

    for s, cnt in suits.items():
        if trump and s == trump:
            score += 0.8*cnt
            honors = sum(1 for c in hand if c.suit==s and c.rank>=11)
            score += 0.3*honors
            if cnt >= 5: score += 0.5
        else:
            if cnt == 0: score += 0.8
            elif cnt == 1: score += 0.4
            elif cnt == 2: score += 0.2
            if cnt > 4: score += 0.1*(cnt-4)
    return score
