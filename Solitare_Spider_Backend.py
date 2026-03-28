import random


class Card:
    def __init__(self, suit, rank, face_up=False):
        self.suit = suit
        self.rank = rank
        self.face_up = face_up

    def __repr__(self):
        if not self.face_up:
            return "[XX]"
        names = {1: "A", 11: "J", 12: "Q", 13: "K"}
        rank_text = names.get(self.rank, str(self.rank))
        return f"[{rank_text}{self.suit}]"


class SpiderGame:
    def __init__(self):
        self.tableau = [[] for _ in range(10)]
        self.stock = self.create_deck()
        self.completed = []
        self.shuffle_deck()

    def create_deck(self):
        suits = ["H", "S"]
        ranks = range(1, 14)
        deck = []

        for _ in range(4):
            for suit in suits:
                for rank in ranks:
                    deck.append(Card(suit, rank))

        return deck

    def shuffle_deck(self):
        random.shuffle(self.stock)

    def initial_deal(self):
        for col in range(4):
            for _ in range(6):
                self.tableau[col].append(self.stock.pop())

        for col in range(4, 10):
            for _ in range(5):
                self.tableau[col].append(self.stock.pop())

        for col in self.tableau:
            if col:
                col[-1].face_up = True

    def flip_top_card(self, column):
        if column and not column[-1].face_up:
            column[-1].face_up = True

    def is_descending(self, stack):
        for i in range(len(stack) - 1):
            if stack[i].rank != stack[i + 1].rank + 1:
                return False
        return True

    def is_same_suit(self, stack):
        if not stack:
            return True
        first_suit = stack[0].suit
        for card in stack:
            if card.suit != first_suit:
                return False
        return True

    def is_same_suit_descending(self, stack):
        return self.is_descending(stack) and self.is_same_suit(stack)

    def can_move_stack(self, from_col, start_index, to_col):
        if from_col == to_col:
            return False

        source = self.tableau[from_col]
        dest = self.tableau[to_col]

        if start_index < 0 or start_index >= len(source):
            return False

        moving_stack = source[start_index:]

        if not moving_stack:
            return False

        for card in moving_stack:
            if not card.face_up:
                return False

        if not self.is_descending(moving_stack):
            return False

        if not dest:
            return True

        return dest[-1].rank == moving_stack[0].rank + 1

    def move_stack(self, from_col, start_index, to_col):
        if not self.can_move_stack(from_col, start_index, to_col):
            return False

        source = self.tableau[from_col]
        dest = self.tableau[to_col]

        moving_stack = source[start_index:]
        del source[start_index:]
        dest.extend(moving_stack)

        self.flip_top_card(source)
        self.check_complete_run(to_col)

        return True

    def check_complete_run(self, col):
        column = self.tableau[col]

        if len(column) < 13:
            return False

        last_13 = column[-13:]

        if not self.is_same_suit_descending(last_13):
            return False

        if last_13[0].rank != 13 or last_13[-1].rank != 1:
            return False

        removed = column[-13:]
        del column[-13:]
        self.completed.append(removed)

        self.flip_top_card(column)
        return True

    def deal_from_stock(self):
        if len(self.stock) < 10:
            return False

        for column in self.tableau:
            if not column:
                return False

        for column in self.tableau:
            card = self.stock.pop()
            card.face_up = True
            column.append(card)

        return True

    def has_won(self):
        return len(self.completed) == 8
    
    def print_tableau(self):
        print("\nTABLEAU")
        for i, column in enumerate(self.tableau):
            print(f"Col {i}:")
            for j, card in enumerate(column):
                print(f"  {j}: {card}")
        print(f"\nStock left: {len(self.stock)}")
        print(f"Completed runs: {len(self.completed)}")

def print_help():
    print("""
Commands:
move <from_col> <start_index> <to_col>
deal
show
help
quit
""")

def play_game():
    game = SpiderGame()
    game.initial_deal()

    print("Welcome to Spider Solitaire")
    print_help()
    game.print_tableau()

    while True:
        if game.has_won():
            print("You win!")
            break

        command = input("\nEnter command: ").strip().lower()

        if command == "quit":
            print("Goodbye")
            break

        elif command == "help":
            print_help()

        elif command == "show":
            game.print_tableau()

        elif command == "deal":
            if game.deal_from_stock():
                print("Dealt new row.")
            else:
                print("Cannot deal from stock.")
            game.print_tableau()

        elif command.startswith("move"):
            parts = command.split()

            if len(parts) != 4:
                print("Invalid move command. Use: move <from_col> <start_index> <to_col>")
                continue

            try:
                from_col = int(parts[1])
                start_index = int(parts[2])
                to_col = int(parts[3])
            except ValueError:
                print("Columns and index must be integers.")
                continue

            if 0 <= from_col < 10 and 0 <= to_col < 10:
                if game.move_stack(from_col, start_index, to_col):
                    print("Move successful.")
                else:
                    print("Invalid move.")
            else:
                print("Column numbers must be between 0 and 9.")

            game.print_tableau()

        else:
            print("Unknown command. Type 'help' for commands.")

play_game()