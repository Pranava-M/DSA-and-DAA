from card_game_engine import Deck
from player_manager import PlayerManager
from game_logic import GameLogic
from red_black_tree import RedBlackTree

class HighestCardGame:
    def __init__(self):
        self.deck = Deck()
        self.player_manager = PlayerManager()
        self.game_logic = GameLogic()
        self.card_rb_tree = RedBlackTree()  # Red-Black Tree for card management
        
        self.game_state = {
            'game_started': False,
            'current_round': 0,
            'game_over': False,
            'winner': None,
            'remaining_cards': 0
        }
    
    def add_player(self, name):
        """Add player to game - Time: O(1), Space: O(1)"""
        if self.game_state['game_started']:
            return False, "Cannot add players after game started"
        
        if name in self.player_manager.player_map:
            return False, f"Player '{name}' already exists"
        
        player = self.player_manager.add_player(name)
        return True, f"Player '{name}' added successfully"
    
    def start_game(self):
        """Start the game and deal cards equally - Time: O(n log n), Space: O(n)"""
        if len(self.player_manager.players) < 2:
            return False, "Need at least 2 players to start"
        
        if self.game_state['game_started']:
            return False, "Game already started"
        
        # Initialize game
        self.deck = Deck()
        self.deck.shuffle()
        self.player_manager.reset_all()
        self.game_logic.round_number = 0
        self.card_rb_tree.clear()
        
        # Deal cards equally
        self._deal_cards_equally()
        
        # Add all cards to Red-Black Tree
        self._add_all_cards_to_rb_tree()
        
        self.game_state = {
            'game_started': True,
            'current_round': 0,
            'game_over': False,
            'winner': None,
            'remaining_cards': len(self.player_manager.remaining_cards)
        }
        
        # Display Red-Black Tree statistics
        tree_info = self._get_rb_tree_info()
        
        return True, f"Game started! Cards dealt equally. {tree_info}"
    
    def _deal_cards_equally(self):
        """Deal cards equally to all players - Time: O(n), Space: O(1)"""
        players = self.player_manager.players
        total_cards = len(self.deck.cards)
        num_players = len(players)
        
        # Calculate cards per player
        cards_per_player = total_cards // num_players
        remaining_cards = total_cards % num_players
        
        # Deal cards to each player
        for player in players:
            for _ in range(cards_per_player):
                card = self.deck.deal_card()
                if card:
                    player.add_card_to_hand(card)
        
        # Keep remaining cards aside
        self.player_manager.remaining_cards = []
        for _ in range(remaining_cards):
            card = self.deck.deal_card()
            if card:
                self.player_manager.remaining_cards.append(card)
    
    def _add_all_cards_to_rb_tree(self):
        """Add all cards to Red-Black Tree - Time: O(n log n), Space: O(n)"""
        for player in self.player_manager.players:
            for card in list(player.hand):
                self.card_rb_tree.insert(card)
    
    def _get_rb_tree_info(self):
        """Get Red-Black Tree statistics - Time: O(1), Space: O(1)"""
        tree_size = self.card_rb_tree.size
        tree_height = self.card_rb_tree.get_tree_height()
        min_card = self.card_rb_tree.find_min()
        max_card = self.card_rb_tree.find_max()
        
        return (f"Red-Black Tree: {tree_size} cards, Height: {tree_height}, "
                f"Min: {min_card}, Max: {max_card}")
    
    def play_round(self):
        """Play one round - Time: O(n + log n), Space: O(n)"""
        if not self.game_state['game_started']:
            return False, "Game not started. Please start the game first."
        
        if self.game_state['game_over']:
            return False, "Game over! Reset to play again."
        
        self.game_state['current_round'] += 1
        
        # Get active players
        active_players = self.player_manager.get_active_players()
        if len(active_players) < 2:
            self._end_game()
            return False, "Not enough active players to continue!"
        
        # Play the round
        round_cards = self.game_logic.play_round(active_players)
        
        if not round_cards:
            return False, "No cards were played this round!"
        
        # Find winner of the round
        winner = self.game_logic.compare_cards(round_cards)
        
        if winner:
            # Winner gets all cards
            won_cards = [card for _, card in round_cards]
            winner.add_cards_to_won_pile(won_cards)
            
            # Update Red-Black Tree (remove played cards, add to winner)
            self._update_rb_tree_after_round(round_cards, winner)
            
            # Record event
            event = {
                'round': self.game_state['current_round'],
                'type': 'round_win',
                'winner': winner.name,
                'cards_played': [str(card) for _, card in round_cards],
                'cards_won': len(won_cards)
            }
            self.game_logic.record_game_event(event)
            
            result_message = (
                f"🎉 {winner.name} wins round {self.game_state['current_round']} with highest card! "
                f"Won {len(won_cards)} cards.\n"
                f"Cards played: {', '.join([str(card) for _, card in round_cards])}"
            )
        else:
            # Tie - no winner, cards stay in limbo (discard them)
            event = {
                'round': self.game_state['current_round'],
                'type': 'tie',
                'cards_played': [str(card) for _, card in round_cards],
                'message': 'Tie! No winner this round.'
            }
            self.game_logic.record_game_event(event)
            result_message = f"Round {self.game_state['current_round']}: Tie! No winner. Cards discarded.\nCards: {', '.join([str(card) for _, card in round_cards])}"
        
        # Check for eliminated players
        eliminated_players = []
        for player in active_players:
            player.refill_hand_from_won_pile()
            if not player.has_cards() and player.is_active:
                eliminated_message = self.player_manager.eliminate_player(player)
                eliminated_players.append(eliminated_message)
        
        # Add elimination info to result
        if eliminated_players:
            result_message += f"\n❌ {', '.join(eliminated_players)}"
        
        # Check if game should end
        if self.game_logic.check_game_over(self.player_manager.players):
            self._end_game()
            winner = self.game_logic.get_winner(self.player_manager.players)
            if winner:
                result_message += f"\n\n🏆 GAME OVER! {winner.name} WINS THE GAME! 🏆"
        
        return True, result_message
    
    def _update_rb_tree_after_round(self, round_cards, winner):
        """Update Red-Black Tree after round - Time: O(n log n), Space: O(n)"""
        # Rebuild tree with all remaining cards
        self.card_rb_tree.clear()
        for player in self.player_manager.players:
            # Add cards from hand
            for card in list(player.hand):
                self.card_rb_tree.insert(card)
            # Add cards from won pile
            for card in list(player.won_pile):
                self.card_rb_tree.insert(card)
    
    def _end_game(self):
        """End the game - Time: O(n), Space: O(1)"""
        self.game_state['game_over'] = True
        self.game_state['winner'] = self.game_logic.get_winner(self.player_manager.players)
    
    def show_game_state(self):
        """Display current game state - Time: O(n), Space: O(n)"""
        active_players = self.player_manager.get_active_players()
        
        state = {
            'game_started': self.game_state['game_started'],
            'current_round': self.game_state['current_round'],
            'game_over': self.game_state['game_over'],
            'winner': self.game_state['winner'].name if self.game_state['winner'] else None,
            'active_players': len(active_players),
            'total_players': len(self.player_manager.players),
            'remaining_cards': self.game_state['remaining_cards'],
            'players': []
        }
        
        for player in self.player_manager.players:
            player_info = {
                'name': player.name,
                'cards_in_hand': len(player.hand),
                'cards_in_won_pile': len(player.won_pile),
                'total_cards': player.get_total_cards(),
                'is_active': player.is_active
            }
            state['players'].append(player_info)
        
        return state
    
    def reset_game(self):
        """Reset the game - Time: O(n), Space: O(1)"""
        self.game_state = {
            'game_started': False,
            'current_round': 0,
            'game_over': False,
            'winner': None,
            'remaining_cards': 0
        }
        
        self.player_manager.reset_all()
        self.game_logic.round_number = 0
        self.game_logic.game_history.clear()
        self.card_rb_tree.clear()
        
        return "Game reset successfully. Add players and start a new game."
    
    def get_game_history(self):
        """Get game history - Time: O(1), Space: O(n)"""
        return self.game_logic.get_recent_history(10)
    
    # Red-Black Tree specific methods
    def get_card_statistics(self):
        """Get card statistics using Red-Black Tree - Time: O(1), Space: O(1)"""
        if not self.game_state['game_started']:
            return "Game not started"
        
        min_card = self.card_rb_tree.find_min()
        max_card = self.card_rb_tree.find_max()
        tree_size = self.card_rb_tree.size
        tree_height = self.card_rb_tree.get_tree_height()
        
        return (f"📊 Card Statistics:\n"
                f"   Total Cards: {tree_size}\n"
                f"   Tree Height: {tree_height}\n"
                f"   Lowest Card: {min_card}\n"
                f"   Highest Card: {max_card}\n"
                f"   Balanced: {'Yes' if tree_height <= 2 * (tree_size.bit_length()) else 'No'}")
    
    def find_cards_in_range(self, low, high):
        """Find cards in value range using Red-Black Tree - Time: O(log n + k), Space: O(k)"""
        if not self.game_state['game_started']:
            return []
        
        cards = self.card_rb_tree.search_range(low, high)
        return [str(card) for card in cards]
