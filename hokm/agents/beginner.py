import random
from .base import Agent

class BeginnerAgent(Agent):
    name = "Beginner"

    def choose_trump(self, hand, partial_deal, state):
        return random.choice(state.rules.suits)

    def play_card(self, hand, trick_state, state):
        legal = state.legal_actions_for(hand, trick_state)
        return random.choice(legal)
