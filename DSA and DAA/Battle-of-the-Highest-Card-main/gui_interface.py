import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from game_engine import HighestCardGame
import threading

class CardGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Highest Card Wins - Red-Black Tree Card Game")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2C3E50')
        
        self.game = HighestCardGame()
        self.setup_gui()
        self.update_display()
    
    def setup_gui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#34495E', relief='raised', bd=2)
        title_frame.pack(fill='x', padx=10, pady=10)
        
        title_label = tk.Label(title_frame, 
                             text="🃏 HIGHEST CARD WINS - RED-BLACK TREE CARD GAME 🃏",
                             font=('Arial', 16, 'bold'),
                             fg='#ECF0F1',
                             bg='#34495E')
        title_label.pack(pady=10)
        
        # Main Content Frame
        main_frame = tk.Frame(self.root, bg='#2C3E50')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left Frame - Controls and Player Info
        left_frame = tk.Frame(main_frame, bg='#34495E', relief='raised', bd=2)
        left_frame.pack(side='left', fill='y', padx=(0, 5))
        
        # Right Frame - Game Info and History
        right_frame = tk.Frame(main_frame, bg='#34495E', relief='raised', bd=2)
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        # Control Buttons
        self.setup_control_buttons(left_frame)
        
        # Player Information
        self.setup_player_info(left_frame)
        
        # Game Information
        self.setup_game_info(right_frame)
        
        # Game History
        self.setup_game_history(right_frame)
        
        # Tree Statistics
        self.setup_tree_stats(right_frame)
    
    def setup_control_buttons(self, parent):
        control_frame = tk.LabelFrame(parent, text="🎮 Game Controls", 
                                    font=('Arial', 12, 'bold'),
                                    fg='#ECF0F1', bg='#34495E')
        control_frame.pack(fill='x', padx=10, pady=10)
        
        buttons = [
            ("➕ Add Player", self.add_player),
            ("🚀 Start Game", self.start_game),
            ("🎮 Play Round", self.play_round),
            ("🔄 Reset Game", self.reset_game),
            ("📊 Tree Stats", self.show_tree_stats),
            ("❌ Exit Game", self.exit_game)
        ]
        
        for text, command in buttons:
            btn = tk.Button(control_frame, text=text, command=command,
                          font=('Arial', 10, 'bold'),
                          bg='#3498DB', fg='white',
                          relief='raised', bd=3,
                          width=15, height=2)
            btn.pack(pady=5, padx=10, fill='x')
    
    def setup_player_info(self, parent):
        player_frame = tk.LabelFrame(parent, text="👥 Players Information", 
                                   font=('Arial', 12, 'bold'),
                                   fg='#ECF0F1', bg='#34495E')
        player_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Player List
        self.player_listbox = tk.Listbox(player_frame, 
                                       font=('Arial', 10),
                                       bg='#2C3E50', fg='#ECF0F1',
                                       selectbackground='#3498DB')
        self.player_listbox.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Add Player Entry
        add_player_frame = tk.Frame(player_frame, bg='#34495E')
        add_player_frame.pack(fill='x', padx=5, pady=5)
        
        self.player_name_entry = tk.Entry(add_player_frame, font=('Arial', 10))
        self.player_name_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.player_name_entry.bind('<Return>', lambda e: self.add_player())
        
        add_btn = tk.Button(add_player_frame, text="Add", 
                          command=self.add_player,
                          bg='#27AE60', fg='white',
                          font=('Arial', 9, 'bold'))
        add_btn.pack(side='right')
    
    def setup_game_info(self, parent):
        game_frame = tk.LabelFrame(parent, text="📊 Game Status", 
                                 font=('Arial', 12, 'bold'),
                                 fg='#ECF0F1', bg='#34495E')
        game_frame.pack(fill='x', padx=10, pady=10)
        
        # Game State Info
        self.game_info_text = scrolledtext.ScrolledText(game_frame, 
                                                      height=8,
                                                      font=('Arial', 10),
                                                      bg='#2C3E50', fg='#ECF0F1',
                                                      wrap=tk.WORD)
        self.game_info_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.game_info_text.config(state=tk.DISABLED)
    
    def setup_game_history(self, parent):
        history_frame = tk.LabelFrame(parent, text="📜 Round History", 
                                    font=('Arial', 12, 'bold'),
                                    fg='#ECF0F1', bg='#34495E')
        history_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.history_text = scrolledtext.ScrolledText(history_frame, 
                                                    height=6,
                                                    font=('Arial', 9),
                                                    bg='#2C3E50', fg='#ECF0F1',
                                                    wrap=tk.WORD)
        self.history_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.history_text.config(state=tk.DISABLED)
    
    def setup_tree_stats(self, parent):
        tree_frame = tk.LabelFrame(parent, text="🌳 Red-Black Tree Stats", 
                                 font=('Arial', 12, 'bold'),
                                 fg='#ECF0F1', bg='#34495E')
        tree_frame.pack(fill='x', padx=10, pady=10)
        
        self.tree_stats_text = scrolledtext.ScrolledText(tree_frame, 
                                                       height=4,
                                                       font=('Arial', 9),
                                                       bg='#2C3E50', fg='#ECF0F1')
        self.tree_stats_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.tree_stats_text.config(state=tk.DISABLED)
    
    def add_player(self):
        player_name = self.player_name_entry.get().strip()
        if not player_name:
            messagebox.showwarning("Input Error", "Please enter a player name!")
            return
        
        success, message = self.game.add_player(player_name)
        if success:
            self.player_name_entry.delete(0, tk.END)
            messagebox.showinfo("Success", message)
            self.update_display()
        else:
            messagebox.showerror("Error", message)
    
    def start_game(self):
        success, message = self.game.start_game()
        if success:
            messagebox.showinfo("Game Started", message)
            self.update_display()
        else:
            messagebox.showerror("Error", message)
    
    def play_round(self):
        if not self.game.game_state['game_started']:
            messagebox.showwarning("Game Not Started", "Please start the game first!")
            return
        
        if self.game.game_state['game_over']:
            messagebox.showinfo("Game Over", "The game is over! Reset to play again.")
            return
        
        # Play round in separate thread to avoid GUI freeze
        def play_round_thread():
            success, message = self.game.play_round()
            self.root.after(0, lambda: self.show_round_result(success, message))
        
        threading.Thread(target=play_round_thread, daemon=True).start()
    
    def show_round_result(self, success, message):
        if success:
            # Update display first
            self.update_display()
            # Show detailed round result
            messagebox.showinfo("Round Result", message)
        else:
            messagebox.showerror("Round Error", message)
    
    def reset_game(self):
        message = self.game.reset_game()
        messagebox.showinfo("Game Reset", message)
        self.update_display()
    
    def show_tree_stats(self):
        stats = self.game.get_card_statistics()
        messagebox.showinfo("Red-Black Tree Statistics", stats)
    
    def exit_game(self):
        if messagebox.askyesno("Exit Game", "Are you sure you want to exit?"):
            self.root.destroy()
    
    def update_display(self):
        # Update player list
        self.player_listbox.delete(0, tk.END)
        for player in self.game.player_manager.players:
            status = "🟢 ACTIVE" if player.is_active and player.has_cards() else "🔴 ELIMINATED"
            player_info = f"{player.name} - Cards: {player.get_total_cards()} - {status}"
            self.player_listbox.insert(tk.END, player_info)
        
        # Update game info
        self.game_info_text.config(state=tk.NORMAL)
        self.game_info_text.delete(1.0, tk.END)
        
        state = self.game.show_game_state()
        game_info = f"🎯 GAME STATUS:\n"
        game_info += f"• Game Started: {'✅ YES' if state['game_started'] else '❌ NO'}\n"
        game_info += f"• Current Round: {state['current_round']}\n"
        game_info += f"• Game Over: {'✅ YES' if state['game_over'] else '❌ NO'}\n"
        game_info += f"• Winner: {state['winner'] or 'None yet'}\n"
        game_info += f"• Active Players: {state['active_players']}/{state['total_players']}\n"
        game_info += f"• Remaining Cards: {state['remaining_cards']}\n\n"
        
        game_info += f"👥 PLAYER DETAILS:\n"
        for player_info in state['players']:
            status = "🟢 ACTIVE" if player_info['is_active'] else "🔴 ELIMINATED"
            game_info += f"• {player_info['name']}: {player_info['total_cards']} cards "
            game_info += f"({player_info['cards_in_hand']} hand, {player_info['cards_in_won_pile']} won) - {status}\n"
        
        self.game_info_text.insert(1.0, game_info)
        self.game_info_text.config(state=tk.DISABLED)
        
        # Update game history
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        
        history = self.game.get_game_history()
        if history:
            self.history_text.insert(1.0, "📜 LAST 10 ROUNDS:\n\n")
            for event in reversed(history[-10:]):
                if event['type'] == 'round_win':
                    self.history_text.insert(tk.END, 
                        f"Round {event['round']}: 🎉 {event['winner']} won {event['cards_won']} cards\n")
                    self.history_text.insert(tk.END, 
                        f"    Cards: {', '.join(event['cards_played'])}\n\n")
                else:
                    self.history_text.insert(tk.END, 
                        f"Round {event['round']}: 🤝 TIE - No winner\n")
                    self.history_text.insert(tk.END, 
                        f"    Cards: {', '.join(event['cards_played'])}\n\n")
        else:
            self.history_text.insert(1.0, "No game history yet. Start playing rounds!")
        
        self.history_text.config(state=tk.DISABLED)
        
        # Update tree statistics
        self.tree_stats_text.config(state=tk.NORMAL)
        self.tree_stats_text.delete(1.0, tk.END)
        
        if self.game.game_state['game_started']:
            stats = self.game.get_card_statistics()
            self.tree_stats_text.insert(1.0, stats)
            
            # Add card range information
            high_cards = self.game.find_cards_in_range(11, 14)
            medium_cards = self.game.find_cards_in_range(6, 10)
            low_cards = self.game.find_cards_in_range(2, 5)
            
            self.tree_stats_text.insert(tk.END, f"\n🔍 CARD DISTRIBUTION:\n")
            self.tree_stats_text.insert(tk.END, f"• High Cards (J-A): {len(high_cards)}\n")
            self.tree_stats_text.insert(tk.END, f"• Medium Cards (6-10): {len(medium_cards)}\n")
            self.tree_stats_text.insert(tk.END, f"• Low Cards (2-5): {len(low_cards)}\n")
        else:
            self.tree_stats_text.insert(1.0, "Start the game to see tree statistics!")
        
        self.tree_stats_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = CardGameGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()