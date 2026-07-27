class GameLogic:
    def __init__(self):
        self.round_number = 0
        self.game_history = []  # Array for game history
    
    def compare_cards(self, cards_played):
        """Find player with highest card - Time: O(n), Space: O(1)"""
        if not cards_played:
            return None
        
        highest_value = -1
        winning_player = None
        winning_card = None
        
        for player, card in cards_played:
            card_value = card.numeric_value
            if card_value > highest_value:
                highest_value = card_value
                winning_player = player
                winning_card = card
            elif card_value == highest_value:
                # Tie - no winner in this case
                return None
        
        return winning_player
    
    def play_round(self, players):
        """Play one round - Time: O(n), Space: O(n)"""
        round_cards = []  # Store (player, card) pairs
        
        # Each active player plays one card
        for player in players:
            if player.has_cards():
                card = player.play_card()
                if card:
                    round_cards.append((player, card))
        
        return round_cards
    
    def record_game_event(self, event):
        """Record game event - Time: O(1), Space: O(1)"""
        self.game_history.append(event)
    
    def get_recent_history(self, count=5):
        """Get recent game history - Time: O(k), Space: O(k)"""
        return self.game_history[-count:] if self.game_history else []
    
    def check_game_over(self, players):
        """Check if game should end - Time: O(n), Space: O(1)"""
        active_players = [p for p in players if p.is_active and p.has_cards()]
        return len(active_players) <= 1
    
    def get_winner(self, players):
        """Get the game winner - Time: O(n), Space: O(1)"""
        active_players = [p for p in players if p.is_active and p.has_cards()]
        if len(active_players) == 1:
            return active_players[0]
        
        # If no active players, find player with most cards
        if not active_players:
            max_cards = -1
            winner = None
            for player in players:
                total_cards = player.get_total_cards()
                if total_cards > max_cards:
                    max_cards = total_cards
                    winner = player
            return winner
        
        return None
