import random
import pygame

pygame.init()

WIDTH = 1400
HEIGHT = 900
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spider Solitaire")

FONT = pygame.font.SysFont(None, 24)
BIG_FONT = pygame.font.SysFont(None, 32)

GREEN = (20, 120, 20)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
DARK_RED = (120, 30, 30)
GREY = (180, 180, 180)
YELLOW = (255, 220, 0)
BLUE = (80, 140, 255)

CARD_WIDTH = 90
CARD_HEIGHT = 120
FACE_DOWN_COLOUR = (40, 40, 120)

TOP_MARGIN = 80
LEFT_MARGIN = 40
COLUMN_GAP = 40
CARD_VERTICAL_GAP = 30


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

    def get_label(self):
        if not self.face_up:
            return "XX"
        names = {1: "A", 11: "J", 12: "Q", 13: "K"}
        rank_text = names.get(self.rank, str(self.rank))
        return f"{rank_text}{self.suit}"


class SpiderGame:
    def __init__(self):
        self.tableau = [[] for _ in range(10)]
        self.stock = self.create_deck()
        self.completed = []
        self.shuffle_deck()
        self.initial_deal()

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
        if not (0 <= from_col < 10 and 0 <= to_col < 10):
            return False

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

        if not dest[-1].face_up:
            return False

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


def get_card_rect(col_index, card_index):
    x = LEFT_MARGIN + col_index * (CARD_WIDTH + COLUMN_GAP)
    y = TOP_MARGIN + card_index * CARD_VERTICAL_GAP
    return pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)


def get_column_x(col_index):
    return LEFT_MARGIN + col_index * (CARD_WIDTH + COLUMN_GAP)


def draw_card(screen, card, rect, selected=False):
    if card.face_up:
        pygame.draw.rect(screen, WHITE, rect, border_radius=8)
        border_colour = YELLOW if selected else BLACK
        pygame.draw.rect(screen, border_colour, rect, 3, border_radius=8)

        text_colour = RED if card.suit == "H" else BLACK
        text_surface = FONT.render(card.get_label(), True, text_colour)
        screen.blit(text_surface, (rect.x + 10, rect.y + 10))
    else:
        pygame.draw.rect(screen, FACE_DOWN_COLOUR, rect, border_radius=8)
        border_colour = YELLOW if selected else WHITE
        pygame.draw.rect(screen, border_colour, rect, 3, border_radius=8)

        text_surface = FONT.render("XX", True, WHITE)
        screen.blit(text_surface, (rect.x + 10, rect.y + 10))


def draw_board(screen, game, selected_stack):
    screen.fill(GREEN)

    title = BIG_FONT.render("Spider Solitaire - 2 Suits", True, WHITE)
    screen.blit(title, (20, 20))

    stock_text = FONT.render(f"Stock: {len(game.stock)} cards", True, WHITE)
    screen.blit(stock_text, (20, HEIGHT - 40))

    completed_text = FONT.render(f"Completed runs: {len(game.completed)}", True, WHITE)
    screen.blit(completed_text, (220, HEIGHT - 40))

    deal_button = pygame.Rect(WIDTH - 160, 20, 120, 45)
    pygame.draw.rect(screen, BLUE, deal_button, border_radius=8)
    pygame.draw.rect(screen, WHITE, deal_button, 2, border_radius=8)
    deal_text = FONT.render("Deal", True, WHITE)
    screen.blit(deal_text, (deal_button.x + 40, deal_button.y + 13))

    for col_index, column in enumerate(game.tableau):
        x = get_column_x(col_index)

        col_label = FONT.render(str(col_index), True, WHITE)
        screen.blit(col_label, (x + 35, TOP_MARGIN - 30))

        if not column:
            empty_rect = pygame.Rect(x, TOP_MARGIN, CARD_WIDTH, CARD_HEIGHT)
            pygame.draw.rect(screen, GREY, empty_rect, 2, border_radius=8)
        else:
            for card_index, card in enumerate(column):
                rect = get_card_rect(col_index, card_index)

                is_selected = False
                if selected_stack is not None:
                    sel_col, sel_start = selected_stack
                    if col_index == sel_col and card_index >= sel_start:
                        is_selected = True

                draw_card(screen, card, rect, is_selected)

    if game.has_won():
        win_text = BIG_FONT.render("You Win!", True, YELLOW)
        screen.blit(win_text, (WIDTH // 2 - 60, 20))

    return deal_button


def get_clicked_card(game, mouse_pos):
    mx, my = mouse_pos

    for col_index, column in enumerate(game.tableau):
        if not column:
            continue

        for card_index in range(len(column) - 1, -1, -1):
            rect = get_card_rect(col_index, card_index)
            if rect.collidepoint(mx, my):
                return col_index, card_index

    return None


def get_clicked_column(mouse_pos):
    mx, my = mouse_pos

    for col_index in range(10):
        x = get_column_x(col_index)
        rect = pygame.Rect(x, TOP_MARGIN, CARD_WIDTH, HEIGHT - TOP_MARGIN - 60)
        if rect.collidepoint(mx, my):
            return col_index

    return None


def main():
    game = SpiderGame()
    clock = pygame.time.Clock()

    selected_stack = None
    message = "Click a face-up descending stack, then click destination column."
    running = True

    while running:
        deal_button = draw_board(SCREEN, game, selected_stack)

        message_surface = FONT.render(message, True, WHITE)
        SCREEN.blit(message_surface, (20, HEIGHT - 70))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos

                if deal_button.collidepoint(mouse_pos):
                    if game.deal_from_stock():
                        message = "Dealt a new row."
                        selected_stack = None
                    else:
                        message = "Cannot deal from stock."
                    continue

                clicked = get_clicked_card(game, mouse_pos)
                clicked_column = get_clicked_column(mouse_pos)

                if selected_stack is None:
                    if clicked is not None:
                        col_index, card_index = clicked
                        card = game.tableau[col_index][card_index]

                        if not card.face_up:
                            message = "That card is face down."
                            continue

                        stack = game.tableau[col_index][card_index:]
                        if not game.is_descending(stack):
                            message = "Selected stack is not descending."
                            continue

                        selected_stack = (col_index, card_index)
                        message = f"Selected stack from column {col_index}, index {card_index}."
                    else:
                        message = "Click a card to select a stack."

                else:
                    from_col, start_index = selected_stack

                    if clicked_column is None:
                        selected_stack = None
                        message = "Selection cleared."
                        continue

                    if game.move_stack(from_col, start_index, clicked_column):
                        message = f"Moved stack from column {from_col} to column {clicked_column}."
                    else:
                        message = "Invalid move."

                    selected_stack = None

        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()