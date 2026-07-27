class Card:
    def __init__(self, suit, value):
        self.suit = suit
        self.value = value
        self.id = f"{value}{suit}"
        self.numeric_value = self._get_numeric_value()
    
    def _get_numeric_value(self):
        """Convert card to numeric value - Time: O(1), Space: O(1)"""
        values = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, 
                 '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
        return values[self.value]
    
    def __str__(self):
        return self.id
    
    def __lt__(self, other):
        return self.numeric_value < other.numeric_value
    
    def __eq__(self, other):
        return self.numeric_value == other.numeric_value

class Deck:
    def __init__(self):
        self.cards = []  # Array for deck storage
        self.initialize_deck()
    
    def initialize_deck(self):
        """Initialize 52-card deck - Time: O(1), Space: O(1)"""
        suits = ['♠', '♥', '♦', '♣']
        values = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        
        for suit in suits:
            for value in values:
                self.cards.append(Card(suit, value))
    
    def shuffle(self):
        """Fisher-Yates shuffle - Time: O(n), Space: O(1)"""
        import random
        n = len(self.cards)
        for i in range(n-1, 0, -1):
            j = random.randint(0, i)
            self.cards[i], self.cards[j] = self.cards[j], self.cards[i]
    
    def deal_card(self):
        """Deal card using stack - Time: O(1), Space: O(1)"""
        if self.cards:
            return self.cards.pop()
        return None
    
    def is_empty(self):
        return len(self.cards) == 0
    
    def __len__(self):
        return len(self.cards)
