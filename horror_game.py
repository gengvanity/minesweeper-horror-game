import pygame
import random
import math
import sys
import numpy as np

# Initialize Pygame
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# Constants
WIDTH, HEIGHT = 1200, 800
FPS = 60
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
DARK_RED = (139, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
GREEN = (0, 255, 0)

# Game states
MENU = 0
PLAYING = 1
JUMPSCARE = 2
WIN = 3
GAME_OVER = 4

# Minesweeper settings
GRID_SIZE = 16  # 16x16 grid
CELL_SIZE = 35
GRID_OFFSET_X = (WIDTH - GRID_SIZE * CELL_SIZE) // 2
GRID_OFFSET_Y = 150
NUM_MINES = 40

class HorrorMinesweeper:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Minesweeper: The Dark Field")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.font_tiny = pygame.font.Font(None, 24)
        
        self.state = MENU
        
        # Jumpscare variables
        self.jumpscare_timer = 0
        self.jumpscare_duration = 90  # frames
        self.jumpscare_triggered = False
        
        # Atmosphere variables
        self.flicker_timer = 0
        self.ambient_darkness = 0
        self.heartbeat_timer = 0
        self.tension_level = 0
        
        # Minesweeper grid
        self.grid = []
        self.revealed = []
        self.flagged = []
        self.first_click = True
        self.game_won = False
        self.game_lost = False
        
        # Number colors for minesweeper
        self.number_colors = [
            (0, 0, 255),      # 1 - Blue
            (0, 128, 0),      # 2 - Green
            (255, 0, 0),      # 3 - Red
            (0, 0, 128),      # 4 - Dark Blue
            (128, 0, 0),      # 5 - Dark Red
            (0, 128, 128),    # 6 - Teal
            (0, 0, 0),        # 7 - Black
            (128, 128, 128),  # 8 - Gray
        ]
        
        # Sound variables
        self.jumpscare_sound = None
        self.heartbeat_sound = None
        self.last_heartbeat_time = 0
        self.heartbeat_interval = 3000  # milliseconds
        
        # Generate sounds
        self.generate_sounds()
        
        self.init_game()
    
    def generate_sounds(self):
        """Generate sound effects programmatically"""
        sample_rate = 22050
        
        # Generate jumpscare sound (loud, sudden noise)
        duration = 0.5  # seconds
        samples = int(sample_rate * duration)
        jumpscare_samples = np.zeros((samples, 2), dtype=np.int16)
        
        # Create a harsh, sudden sound (mix of frequencies)
        for i in range(samples):
            t = float(i) / sample_rate
            # Mix multiple frequencies for a harsh sound
            value = int(32767 * 0.8 * (
                math.sin(2 * math.pi * 200 * t) * 0.3 +
                math.sin(2 * math.pi * 400 * t) * 0.3 +
                math.sin(2 * math.pi * 800 * t) * 0.2 +
                random.uniform(-0.2, 0.2)  # Add noise
            ))
            # Apply envelope (sudden attack, quick decay)
            envelope = 1.0 if t < 0.1 else max(0, 1.0 - (t - 0.1) * 2)
            value = int(value * envelope)
            value = max(-32768, min(32767, value))
            jumpscare_samples[i] = [value, value]
        
        self.jumpscare_sound = pygame.sndarray.make_sound(jumpscare_samples)
        self.jumpscare_sound.set_volume(0.7)
        
        # Generate heartbeat sound (thump-thump)
        heartbeat_duration = 0.3
        heartbeat_samples = int(sample_rate * heartbeat_duration)
        heartbeat_data = np.zeros((heartbeat_samples, 2), dtype=np.int16)
        
        for i in range(heartbeat_samples):
            t = float(i) / sample_rate
            # Create a low-frequency thump
            value = int(32767 * 0.4 * math.sin(2 * math.pi * 60 * t))
            # Apply envelope (quick attack and decay)
            envelope = math.exp(-t * 8)  # Exponential decay
            value = int(value * envelope)
            value = max(-32768, min(32767, value))
            heartbeat_data[i] = [value, value]
        
        self.heartbeat_sound = pygame.sndarray.make_sound(heartbeat_data)
        self.heartbeat_sound.set_volume(0.3)
    
    def init_game(self):
        """Initialize the minesweeper grid"""
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.revealed = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.flagged = [[False for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.first_click = True
        self.game_won = False
        self.game_lost = False
        self.tension_level = 0
    
    def place_mines(self, exclude_row, exclude_col):
        """Place mines randomly, avoiding the first clicked cell"""
        mines_placed = 0
        while mines_placed < NUM_MINES:
            row = random.randint(0, GRID_SIZE - 1)
            col = random.randint(0, GRID_SIZE - 1)
            
            # Don't place mine on first click or if already a mine
            if (row == exclude_row and col == exclude_col) or self.grid[row][col] == -1:
                continue
            
            self.grid[row][col] = -1  # -1 represents a mine
            mines_placed += 1
        
        # Calculate numbers
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] != -1:
                    count = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = row + dr, col + dc
                            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                                if self.grid[nr][nc] == -1:
                                    count += 1
                    self.grid[row][col] = count
    
    def reveal_cell(self, row, col):
        """Reveal a cell and auto-reveal adjacent cells if it's a 0"""
        if row < 0 or row >= GRID_SIZE or col < 0 or col >= GRID_SIZE:
            return
        if self.revealed[row][col] or self.flagged[row][col]:
            return
        
        self.revealed[row][col] = True
        
        # If it's a mine, trigger jumpscare with sound
        if self.grid[row][col] == -1:
            self.game_lost = True
            self.state = JUMPSCARE
            self.jumpscare_timer = 0
            # Play jumpscare sound
            if self.jumpscare_sound:
                self.jumpscare_sound.play()
            return
        
        # If it's 0, reveal adjacent cells
        if self.grid[row][col] == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    self.reveal_cell(row + dr, col + dc)
    
    def check_win(self):
        """Check if all non-mine cells are revealed"""
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] != -1 and not self.revealed[row][col]:
                    return False
        return True
    
    def get_cell_from_pos(self, pos):
        """Convert mouse position to grid coordinates"""
        x, y = pos
        x -= GRID_OFFSET_X
        y -= GRID_OFFSET_Y
        
        if x < 0 or y < 0:
            return None, None
        
        col = x // CELL_SIZE
        row = y // CELL_SIZE
        
        if row >= 0 and row < GRID_SIZE and col >= 0 and col < GRID_SIZE:
            return row, col
        return None, None
    
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # Title with flickering effect
        flicker = random.randint(0, 10) < 2
        if flicker:
            title = self.font_large.render("MINESWEEPER", True, DARK_RED)
            subtitle = self.font_medium.render("THE DARK FIELD", True, DARK_RED)
        else:
            title = self.font_large.render("MINESWEEPER", True, RED)
            subtitle = self.font_medium.render("THE DARK FIELD", True, RED)
        
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 150))
        subtitle_rect = subtitle.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)
        
        # Instructions
        instructions = [
            "Navigate the dark field...",
            "Left Click: Reveal cell",
            "Right Click: Flag/Unflag",
            "Avoid the mines...",
            "",
            "Press SPACE to start",
            "Press ESC to quit"
        ]
        
        y_offset = HEIGHT//2
        for i, line in enumerate(instructions):
            text = self.font_small.render(line, True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, y_offset + i * 35))
            self.screen.blit(text, text_rect)
    
    def draw_playing(self):
        # Dark background with atmosphere
        darkness = 20 + self.ambient_darkness
        self.screen.fill((darkness, darkness, darkness))
        
        # Flickering light effect
        self.flicker_timer += 1
        if self.flicker_timer % 40 < 2:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(30)
            overlay.fill(WHITE)
            self.screen.blit(overlay, (0, 0))
        
        # Title
        title = self.font_medium.render("THE DARK FIELD", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH//2, 30))
        self.screen.blit(title, title_rect)
        
        # Calculate remaining mines
        flags_placed = sum(sum(row) for row in self.flagged)
        remaining_mines = NUM_MINES - flags_placed
        
        # Display info
        info_text = self.font_small.render(f"Mines: {remaining_mines} | Grid: {GRID_SIZE}x{GRID_SIZE}", True, WHITE)
        self.screen.blit(info_text, (50, 70))
        
        # Tension indicator
        if self.tension_level > 0:
            tension_text = self.font_tiny.render("Tension rising...", True, RED)
            self.screen.blit(tension_text, (50, 100))
        
        # Draw grid
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = GRID_OFFSET_X + col * CELL_SIZE
                y = GRID_OFFSET_Y + row * CELL_SIZE
                rect = pygame.Rect(x, y, CELL_SIZE - 1, CELL_SIZE - 1)
                
                if self.flagged[row][col]:
                    # Draw flag
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.rect(self.screen, RED, rect, 2)
                    flag_text = self.font_tiny.render("F", True, RED)
                    flag_rect = flag_text.get_rect(center=(x + CELL_SIZE//2, y + CELL_SIZE//2))
                    self.screen.blit(flag_text, flag_rect)
                elif self.revealed[row][col]:
                    # Draw revealed cell
                    if self.grid[row][col] == -1:
                        # Mine (shouldn't see this unless game over)
                        pygame.draw.rect(self.screen, RED, rect)
                        mine_text = self.font_tiny.render("*", True, BLACK)
                        mine_rect = mine_text.get_rect(center=(x + CELL_SIZE//2, y + CELL_SIZE//2))
                        self.screen.blit(mine_text, mine_rect)
                    elif self.grid[row][col] > 0:
                        # Number
                        pygame.draw.rect(self.screen, (200, 200, 200), rect)
                        pygame.draw.rect(self.screen, GRAY, rect, 1)
                        num = str(self.grid[row][col])
                        color = self.number_colors[min(self.grid[row][col] - 1, 7)]
                        num_text = self.font_tiny.render(num, True, color)
                        num_rect = num_text.get_rect(center=(x + CELL_SIZE//2, y + CELL_SIZE//2))
                        self.screen.blit(num_text, num_rect)
                    else:
                        # Empty cell
                        pygame.draw.rect(self.screen, (220, 220, 220), rect)
                        pygame.draw.rect(self.screen, GRAY, rect, 1)
                else:
                    # Hidden cell
                    pygame.draw.rect(self.screen, DARK_GRAY, rect)
                    pygame.draw.rect(self.screen, GRAY, rect, 1)
        
        # Heartbeat effect (visual indicator of tension)
        self.heartbeat_timer += 1
        heartbeat_visual_interval = max(60, 180 - self.tension_level)  # Faster as tension increases
        if self.heartbeat_timer % heartbeat_visual_interval < 15:
            pulse = pygame.Surface((WIDTH, HEIGHT))
            pulse.set_alpha(20 + self.tension_level * 2)
            pulse.fill(RED)
            self.screen.blit(pulse, (0, 0))
        
        # Instructions at bottom
        hint = self.font_tiny.render("Left Click: Reveal | Right Click: Flag | ESC: Menu", True, GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - 30))
        self.screen.blit(hint, hint_rect)
    
    def draw_jumpscare(self):
        # Intense red screen with scary text
        intensity = min(255, 200 + self.jumpscare_timer * 2)
        self.screen.fill((intensity, 0, 0))
        
        # Scary messages that change
        messages = [
            "BOOM!",
            "YOU HIT A MINE!",
            "IT'S TOO LATE...",
            "THE DARKNESS CONSUMES YOU"
        ]
        
        message_idx = min(self.jumpscare_timer // 20, len(messages) - 1)
        message = messages[message_idx]
        
        # Flickering text
        if random.randint(0, 2) == 0:
            text = self.font_large.render(message, True, BLACK)
        else:
            text = self.font_large.render(message, True, WHITE)
        
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.screen.blit(text, text_rect)
        
        # Intense flickering effect
        if random.randint(0, 2) == 0:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.fill(BLACK)
            overlay.set_alpha(150)
            self.screen.blit(overlay, (0, 0))
        
        # Show game over message
        if self.jumpscare_timer > 60:
            game_over = self.font_medium.render("GAME OVER", True, WHITE)
            game_over_rect = game_over.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))
            self.screen.blit(game_over, game_over_rect)
            
            restart = self.font_small.render("Press R to restart or ESC to quit", True, WHITE)
            restart_rect = restart.get_rect(center=(WIDTH//2, HEIGHT//2 + 160))
            self.screen.blit(restart, restart_rect)
    
    def draw_win(self):
        self.screen.fill(BLACK)
        
        win_text = self.font_large.render("YOU SURVIVED!", True, GREEN)
        win_rect = win_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
        self.screen.blit(win_text, win_rect)
        
        sub_text = self.font_medium.render("You cleared the dark field", True, WHITE)
        sub_rect = sub_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
        self.screen.blit(sub_text, sub_rect)
        
        restart_text = self.font_small.render("Press R to restart or ESC to quit", True, GRAY)
        restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))
        self.screen.blit(restart_text, restart_rect)
    
    def update(self):
        if self.state == JUMPSCARE:
            self.jumpscare_timer += 1
            if self.jumpscare_timer >= self.jumpscare_duration:
                self.state = GAME_OVER
        
        # Update atmosphere
        self.ambient_darkness = int(5 * math.sin(pygame.time.get_ticks() / 800))
        
        # Increase tension as more cells are revealed
        if self.state == PLAYING:
            revealed_count = sum(sum(row) for row in self.revealed)
            total_cells = GRID_SIZE * GRID_SIZE
            self.tension_level = min(50, int((revealed_count / total_cells) * 50))
            
            # Play heartbeat sound - frequency increases with tension
            current_time = pygame.time.get_ticks()
            # Base interval decreases as tension increases (heart beats faster)
            base_interval = 3000  # 3 seconds at start
            tension_factor = self.tension_level / 50.0  # 0 to 1
            # Interval ranges from 3000ms (slow) to 1000ms (fast) based on tension
            self.heartbeat_interval = int(base_interval - (tension_factor * 2000))
            
            # Play heartbeat if enough time has passed
            if current_time - self.last_heartbeat_time >= self.heartbeat_interval:
                if self.heartbeat_sound:
                    # Adjust volume based on tension (louder as tension increases)
                    volume = 0.2 + (tension_factor * 0.3)  # 0.2 to 0.5
                    self.heartbeat_sound.set_volume(volume)
                    self.heartbeat_sound.play()
                self.last_heartbeat_time = current_time
            
            # Check win condition
            if self.check_win() and not self.game_lost:
                self.game_won = True
                self.state = WIN
    
    def reset_game(self):
        self.state = MENU
        self.init_game()
        self.jumpscare_timer = 0
        self.jumpscare_triggered = False
        self.last_heartbeat_time = 0
        self.heartbeat_interval = 3000
    
    def run(self):
        running = True
        
        while running:
            self.clock.tick(FPS)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == MENU or self.state == WIN or self.state == GAME_OVER:
                            running = False
                        elif self.state == PLAYING:
                            self.state = MENU
                    
                    elif self.state == MENU:
                        if event.key == pygame.K_SPACE:
                            self.state = PLAYING
                            self.init_game()
                    
                    elif self.state == WIN or self.state == GAME_OVER:
                        if event.key == pygame.K_r:
                            self.reset_game()
                
                elif event.type == pygame.MOUSEBUTTONDOWN and self.state == PLAYING:
                    pos = pygame.mouse.get_pos()
                    row, col = self.get_cell_from_pos(pos)
                    
                    if row is not None and col is not None:
                        if event.button == 1:  # Left click - reveal
                            if self.first_click:
                                self.place_mines(row, col)
                                self.first_click = False
                            
                            if not self.flagged[row][col]:
                                self.reveal_cell(row, col)
                        
                        elif event.button == 3:  # Right click - flag
                            if not self.revealed[row][col]:
                                self.flagged[row][col] = not self.flagged[row][col]
            
            self.update()
            
            # Draw current state
            if self.state == MENU:
                self.draw_menu()
            elif self.state == PLAYING:
                self.draw_playing()
            elif self.state == JUMPSCARE:
                self.draw_jumpscare()
            elif self.state == WIN:
                self.draw_win()
            elif self.state == GAME_OVER:
                self.draw_jumpscare()  # Show jumpscare screen
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    try:
        print("Initializing game...")
        game = HorrorMinesweeper()
        print("Game initialized. Starting main loop...")
        game.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
