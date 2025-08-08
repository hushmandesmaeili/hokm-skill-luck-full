from .base import Agent

class IntermediateAgent(Agent):
    name = "Intermediate"

    def choose_trump(self, hand, partial_deal, state):
        # Choose suit by length + a touch of average rank
        suit_counts = {s: 0 for s in state.rules.suits}
        suit_sum = {s: 0 for s in state.rules.suits}
        for c in hand:
            suit_counts[c.suit] += 1
            suit_sum[c.suit] += c.rank
        best_suit, best_score = None, -1
        for s in state.rules.suits:
            cnt = suit_counts[s]
            avg = (suit_sum[s]/cnt) if cnt else 0
            score = cnt + 0.05*avg
            if score > best_score:
                best_score, best_suit = score, s
        return best_suit

    def play_card(self, hand, trick_state, state):
        legal = state.legal_actions_for(hand, trick_state)
        trump = state.trump
        lead_suit = trick_state.lead_suit if trick_state else None
        def rv(c): return c.rank

        if lead_suit:
            same = [c for c in legal if c.suit == lead_suit]
            if same:
                trumped = any(c.suit == trump for _, c in trick_state.cards_played)
                if trumped:
                    return sorted(same, key=rv)[0]
                lead_cards = [c for _, c in trick_state.cards_played if c.suit == lead_suit]
                if lead_cards:
                    top = max(lead_cards, key=rv).rank
                    higher = [c for c in same if c.rank > top]
                    if higher:
                        return sorted(higher, key=rv)[0]
                return sorted(same, key=rv)[0]

        trumps = [c for c in legal if c.suit == trump]
        if trumps:
            trick_trumps = [c for _, c in trick_state.cards_played if c.suit == trump]
            if not trick_trumps:
                if len([c for c in hand if c.suit == trump]) >= 2:
                    return sorted(trumps, key=rv)[0]
                non = [c for c in legal if c.suit != trump]
                return sorted(non, key=rv)[0] if non else sorted(trumps, key=rv)[0]
            top_t = max(trick_trumps, key=rv).rank
            higher = [c for c in trumps if c.rank > top_t]
            return sorted(higher, key=rv)[0] if higher else sorted(trumps, key=rv)[0]

        return sorted(legal, key=rv)[0]
