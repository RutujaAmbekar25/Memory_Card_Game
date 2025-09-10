import pygame
import random
import time
import sys
import os

# Initialize pygame
pygame.init()

# Screen setup
WIDTH, HEIGHT = 600, 650   # Extra space for timer
ROWS, COLS = 4, 4   # 4x4 grid -> 8 pairs
CARD_SIZE = WIDTH // COLS
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Memory Card Game 🃏 (Images)")

# Colors
WHITE = (255, 255, 255)
BLUE = (70, 130, 180)
BLACK = (0, 0, 0)

# Font (for win text + timer)
font = pygame.font.SysFont("Arial", 36)
timer_font = pygame.font.SysFont("Arial", 24)

# Load images
image_folder = "images"
image_files = [f for f in os.listdir(image_folder) if f.endswith(".png")]
if len(image_files) < 8:
    print("Please add at least 8 PNG images in the 'images' folder!")
    pygame.quit()
    sys.exit()

def setup_game():
    """Setup cards for new game"""
    selected_images = image_files[:8] * 2
    random.shuffle(selected_images)

    cards = []
    index = 0
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            img_name = selected_images[index]   # assign image name as ID
            image = pygame.image.load(os.path.join(image_folder, img_name))
            image = pygame.transform.scale(image, (CARD_SIZE - 15, CARD_SIZE - 15))
            rect = pygame.Rect(c * CARD_SIZE, r * CARD_SIZE + 50, CARD_SIZE, CARD_SIZE)  # +50 for timer space
            row.append({
                "id": img_name,          # ✅ ID for match checking
                "image": image,
                "rect": rect,
                "revealed": False,
                "matched": False
            })
            index += 1
        cards.append(row)
    return cards

# Draw cards
def draw_cards(cards, start_time):
    screen.fill(WHITE)

    # Timer on top
    elapsed_time = int(time.time() - start_time)
    timer_text = timer_font.render(f"⏱ Time: {elapsed_time}s", True, BLACK)
    screen.blit(timer_text, (10, 10))

    # Draw cards with outline
    for r in range(ROWS):
        for c in range(COLS):
            card = cards[r][c]
            if card["revealed"] or card["matched"]:
                screen.blit(card["image"], (card["rect"].x + 7, card["rect"].y + 7))
            else:
                pygame.draw.rect(screen, BLUE, card["rect"])
            # Outline
            pygame.draw.rect(screen, BLACK, card["rect"], 2)

    pygame.display.update()

def game_loop():
    cards = setup_game()
    first_card = None
    second_card = None
    score = 0
    start_time = time.time()  # Start timer
    wait_time = 0  # Delay after second card
    running = True

    while running:
        draw_cards(cards, start_time)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and wait_time == 0:
                pos = pygame.mouse.get_pos()
                for r in range(ROWS):
                    for c in range(COLS):
                        card = cards[r][c]
                        if card["rect"].collidepoint(pos) and not card["revealed"] and not card["matched"]:
                            card["revealed"] = True
                            if first_card is None:
                                first_card = (r, c)
                            elif second_card is None:
                                second_card = (r, c)
                                wait_time = pygame.time.get_ticks()

        # Check match after short delay
        if first_card and second_card and wait_time:
            now = pygame.time.get_ticks()
            if now - wait_time > 800:  # 0.8 sec delay
                r1, c1 = first_card
                r2, c2 = second_card
                card1 = cards[r1][c1]
                card2 = cards[r2][c2]

                if card1["id"] == card2["id"]:   # ✅ Compare by ID, not image object
                    card1["matched"] = True
                    card2["matched"] = True
                    score += 1
                else:
                    card1["revealed"] = False
                    card2["revealed"] = False

                first_card = None
                second_card = None
                wait_time = 0

        # Win condition
        if score == (ROWS * COLS // 2):
            elapsed_time = int(time.time() - start_time)
            screen.fill(WHITE)
            win_text = font.render(f"  🎉 You Win! 🎉", True, BLACK)
            time_text = font.render(f"Time: {elapsed_time}s", True, BLACK)
            restart_text = timer_font.render("Press SPACE to Restart", True, BLACK)
            screen.blit(win_text, (WIDTH // 2 - 120, HEIGHT // 2 - 60))
            screen.blit(time_text, (WIDTH // 2 - 80, HEIGHT // 2))
            screen.blit(restart_text, (WIDTH // 2 - 120, HEIGHT // 2 + 50))
            pygame.display.update()

            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        waiting = False
                        game_loop()   # restart new game
            running = False

        pygame.display.update()

# Start game
game_loop()
