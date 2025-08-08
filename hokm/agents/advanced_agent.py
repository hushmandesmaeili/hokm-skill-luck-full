from .base import Agent

class AdvancedAgent(Agent):
    name = "Advanced"

    def choose_trump(self, hand, partial_deal, state):
        suits = state.rules.suits
        best_suit, best_score = None, -1.0
        for s in suits:
            cards = [c for c in hand if c.suit == s]
            if not cards: 
                continue
            cnt = len(cards)
            honors = sum(1 for c in cards if c.rank >= 11)
            mx = max(c.rank for c in cards)
            score = 2.0*cnt + 0.6*honors + 0.1*mx
            if score > best_score:
                best_score, best_suit = score, s
        return best_suit or suits[0]

    def play_card(self, hand, trick_state, state):
        legal = state.legal_actions_for(hand, trick_state)
        if not legal: return hand[0]
        trump = getattr(state, "trump", None)
        lead_suit = trick_state.lead_suit if trick_state else None
        def low(cards): return sorted(cards, key=lambda c: c.rank)[0] if cards else legal[0]

        # Opening lead
        if trick_state is None or len(trick_state.cards_played) == 0:
            counts = {}
            maxr = {}
            for c in hand:
                counts[c.suit] = counts.get(c.suit, 0) + 1
                maxr[c.suit] = max(maxr.get(c.suit, 0), c.rank)
            best_suit, best_score = None, -1.0
            for s, cnt in counts.items():
                score = cnt + 0.01*maxr.get(s, 0)
                if s == trump and cnt < 5: score -= 0.5
                if score > best_score:
                    best_score, best_suit = score, s
            opts = [c for c in legal if c.suit == best_suit]
            return low(opts) if opts else low(legal)

        # Follow suit if possible
        if lead_suit:
            same = [c for c in legal if c.suit == lead_suit]
            if same:
                lead_cards = [c for _, c in (trick_state.cards_played or []) if c and c.suit == lead_suit]
                top = max((c.rank for c in lead_cards), default=None)
                if top is not None:
                    higher = [c for c in same if c.rank > top]
                    return low(higher) if higher else low(same)
                return low(same)

        # Can't follow → consider trump
        trumps = [c for c in legal if trump and c.suit == trump]
        if trumps:
            trick_trumps = [c for _, c in (trick_state.cards_played or []) if c and trump and c.suit == trump]
            if trick_trumps:
                top_t = max((c.rank for c in trick_trumps), default=-1)
                higher = [c for c in trumps if c.rank > top_t]
                return low(higher) if higher else low(trumps)
            if len([c for c in hand if trump and c.suit == trump]) >= 2:
                return low(trumps)
            non = [c for c in legal if not trump or c.suit != trump]
            return low(non) if non else low(trumps)

        return low(legal)
