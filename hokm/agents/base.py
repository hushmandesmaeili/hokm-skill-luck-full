class Agent:
    name = "BaseAgent"

    def choose_trump(self, hand, partial_deal, state):
        raise NotImplementedError

    def play_card(self, hand, trick_state, state):
        raise NotImplementedError
