from dataclasses import dataclass
from typing import List, Optional
import random

from .cards import Card, make_deck, shuffle_deck
from .rules import RulesConfig, DEFAULT_RULES

@dataclass
class TrickState:
    lead_index: int
    cards_played: list  # list of (player_index, Card)
    lead_suit: Optional[str] = None
    trump: Optional[str] = None

class HokmEnv:
    def __init__(self, rules: RulesConfig = DEFAULT_RULES):
        self.rules = rules
        self.rng = random.Random()
        self.trump: Optional[str] = None
        self.dealer_index: int = 0
        self.leader_index: int = 0
        self.hands: List[List[Card]] = [[] for _ in range(4)]
        self.trick: Optional[TrickState] = None
        self.tricks_won = [0, 0, 0, 0]  # per player
        self.scores = [0, 0]  # team scores (rounds won)
        self.match_over = False
        self.players = []

    def reset(self, players, seed: Optional[int]=None):
        self.players = players
        if seed is not None:
            self.rng.seed(seed)
        self.match_over = False
        self.scores = [0, 0]
        self.dealer_index = 0
        self._start_new_round()
        return self._obs(), False

    def is_match_over(self):
        return self.match_over

    def legal_actions_for(self, hand: List[Card], trick_state: TrickState):
        if trick_state is None or len(trick_state.cards_played) == 0:
            return hand[:]
        lead_suit = trick_state.lead_suit
        same = [c for c in hand if c.suit == lead_suit]
        if self.rules.must_follow_suit and same:
            return same
        return hand[:]

    def step(self):
        if self.trick is None:
            self.trick = TrickState(lead_index=self.leader_index, cards_played=[], lead_suit=None, trump=self.trump)

        current_player = (self.trick.lead_index + len(self.trick.cards_played)) % 4
        hand = self.hands[current_player]
        card = self.players[current_player].play_card(hand[:], self.trick, self)
        legal = self.legal_actions_for(hand, self.trick)
        if card not in legal:
            card = legal[0]
        hand.remove(card)
        if self.trick.lead_suit is None:
            self.trick.lead_suit = card.suit
        self.trick.cards_played.append((current_player, card))

        if len(self.trick.cards_played) == 4:
            winner = self._resolve_trick(self.trick)
            self.tricks_won[winner] += 1
            self.leader_index = winner
            self.trick = None
            # check round
            team0 = self.tricks_won[0] + self.tricks_won[2]
            team1 = self.tricks_won[1] + self.tricks_won[3]
            if team0 >= self.rules.tricks_to_win_round or team1 >= self.rules.tricks_to_win_round:
                if team0 > team1:
                    self.scores[0] += 1
                else:
                    self.scores[1] += 1
                if self.scores[0] >= self.rules.rounds_to_win_match or self.scores[1] >= self.rules.rounds_to_win_match:
                    self.match_over = True
                else:
                    self._start_new_round()
            return self._obs(), True
        else:
            return self._obs(), False

    def _start_new_round(self):
        deck = make_deck(self.rules.ranks, self.rules.suits)
        deck = shuffle_deck(deck, self.rng)
        self.tricks_won = [0, 0, 0, 0]

        # partial deal: 5 each for trump decision
        partial = [deck[i*5:(i+1)*5] for i in range(4)]
        dealer = self.dealer_index
        self.trump = self.players[dealer].choose_trump(partial[dealer][:], partial, self)
        if self.trump not in self.rules.suits:
            self.trump = random.choice(self.rules.suits)

        # finish deal
        remaining = deck[20:]
        hands = [h[:] for h in partial]
        idx = 0
        while any(len(h) < self.rules.tricks_per_round for h in hands):
            hands[idx % 4].append(remaining.pop(0))
            idx += 1

        self.hands = hands
        self.leader_index = (self.dealer_index + 1) % 4
        self.trick = None
        self.dealer_index = (self.dealer_index + 1) % 4

    def _resolve_trick(self, trick: TrickState) -> int:
        lead_suit = trick.lead_suit
        trump = trick.trump
        best_player, best_card = trick.cards_played[0]
        for p, c in trick.cards_played[1:]:
            if best_card.suit == trump and c.suit == trump:
                if c.rank > best_card.rank:
                    best_player, best_card = p, c
            elif best_card.suit == trump and c.suit != trump:
                continue
            elif best_card.suit != trump and c.suit == trump:
                best_player, best_card = p, c
            else:
                if c.suit == lead_suit and ((best_card.suit != lead_suit) or (c.rank > best_card.rank)):
                    best_player, best_card = p, c
        return best_player

    def _obs(self):
        return self
