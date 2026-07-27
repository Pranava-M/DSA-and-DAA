from collections import deque

class Player:
    def __init__(self, name, player_id):
        self.name = name
        self.player_id = player_id
        self.hand = deque()  # Using deque for efficient card operations
        self.won_pile = deque()  # Cards won in rounds
        self.is_active = True
        self.total_cards = 0
    
    def add_card_to_hand(self, card):
        """Add card to hand (bottom) - Time: O(1), Space: O(1)"""
        self.hand.append(card)
        self.total_cards += 1
    
    def add_cards_to_won_pile(self, cards):
        """Add won cards to won pile - Time: O(k), Space: O(1)"""
        for card in cards:
            self.won_pile.append(card)
            self.total_cards += 1
    
    def play_card(self):
        """Play card from top of hand - Time: O(1), Space: O(1)"""
        if self.hand:
            card = self.hand.popleft()
            self.total_cards -= 1
            return card
        return None
    
    def has_cards(self):
        """Check if player has any cards left - Time: O(1), Space: O(1)"""
        return len(self.hand) > 0 or len(self.won_pile) > 0
    
    def refill_hand_from_won_pile(self):
        """Move won cards to hand when hand is empty - Time: O(n), Space: O(1)"""
        if len(self.hand) == 0 and len(self.won_pile) > 0:
            # Shuffle won pile before refilling
            import random
            won_list = list(self.won_pile)
            random.shuffle(won_list)
            self.hand.extend(won_list)
            self.won_pile.clear()
    
    def get_total_cards(self):
        """Get total number of cards player has - Time: O(1), Space: O(1)"""
        return self.total_cards
    
    def display_hand(self):
        """Display player's hand - Time: O(n), Space: O(n)"""
        if not self.hand:
            return "No cards in hand"
        return " | ".join([f"{card}" for card in self.hand])
    
    def __str__(self):
        return f"{self.name} (Cards: {self.get_total_cards()})"

class PlayerManager:
    def __init__(self):
        self.players = []  # Array for all players
        self.player_map = {}  # Hash map for O(1) player lookup
        self.current_player_index = 0
        self.remaining_cards = []  # Cards that couldn't be distributed equally
    
    def add_player(self, name):
        """Add player using array and hash map - Time: O(1), Space: O(1)"""
        player_id = len(self.players)
        player = Player(name, player_id)
        
        self.players.append(player)
        self.player_map[name] = player
        return player
    
    def get_player(self, name):
        """O(1) player lookup using hash map"""
        return self.player_map.get(name)
    
    def get_current_player(self):
        """Get current player - Time: O(1), Space: O(1)"""
        if not self.players:
            return None
        return self.players[self.current_player_index]
    
    def next_turn(self):
        """Move to next active player - Time: O(n), Space: O(1)"""
        if not self.players:
            return None
        
        original_index = self.current_player_index
        while True:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            current_player = self.players[self.current_player_index]
            
            # Refill hand if needed
            current_player.refill_hand_from_won_pile()
            
            if current_player.is_active and current_player.has_cards():
                return current_player
            
            if self.current_player_index == original_index:
                # No active players found
                return None
    
    def get_active_players(self):
        """Get list of active players - Time: O(n), Space: O(n)"""
        active_players = []
        for player in self.players:
            player.refill_hand_from_won_pile()
            if player.is_active and player.has_cards():
                active_players.append(player)
        return active_players
    
    def eliminate_player(self, player):
        """Eliminate a player - Time: O(1), Space: O(1)"""
        player.is_active = False
        return f"{player.name} has been eliminated!"
    
    def reset_all(self):
        """Reset all players for new game - Time: O(n), Space: O(1)"""
        for player in self.players:
            player.hand.clear()
            player.won_pile.clear()
            player.is_active = True
            player.total_cards = 0
        self.current_player_index = 0
        self.remaining_cards.clear()
