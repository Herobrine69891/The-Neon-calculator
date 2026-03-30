import pygame
import sys
import random

# --- Constants ---
WIDTH, HEIGHT = 800, 400
FPS = 60

# --- Colors ---
BG_COLOR = (10, 10, 15)       
NEON_CYAN = (0, 255, 255)     
NEON_PINK = (255, 20, 147)    
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)           # Fixed: Added missing color!

class FlameParticle:
    def __init__(self, x, y, base_y):
        self.x = x
        self.base_y = base_y
        self.y = y
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-2, -5)
        self.life = random.randint(30, 60)
        self.max_life = self.life
        self.size = random.uniform(5, 8)
        self.start_size = self.size

    def update(self):
        self.life -= 1
        self.x += self.vx
        self.y += self.vy
        self.size = (self.life / self.max_life) * self.start_size
        self.vy *= 0.98

def draw_neon_text(surface, text, font, color, x, y):
    glow_color = (max(0, color[0]-150), max(0, color[1]-150), max(0, color[2]-150))
    for dx in [-2, -1, 1, 2]:
        for dy in [-2, -1, 1, 2]:
            if dx != 0 or dy != 0:
                glow_surf = font.render(text, True, glow_color)
                surface.blit(glow_surf, (x + dx, y + dy))
    core_surf = font.render(text, True, color)
    surface.blit(core_surf, (x, y))

def draw_side_flames(surface, particles, state):
    emission_rate = 5 if state == "CALCULATING" else 2
    for _ in range(emission_rate):
        particles.append(FlameParticle(random.uniform(5, 10), HEIGHT, HEIGHT))
        particles.append(FlameParticle(random.uniform(WIDTH - 10, WIDTH - 5), HEIGHT, HEIGHT))

    new_particle_list = []
    for p in particles:
        p.update()
        if p.life > 0:
            new_particle_list.append(p)
            glow_color = (0, 0, max(0, int(255 * (p.life / p.max_life))))
            core_color = (max(0, int(150 * (p.life / p.max_life))), 255, 255)
            pygame.draw.circle(surface, glow_color, (int(p.x), int(p.y)), int(p.size * 2))
            pygame.draw.circle(surface, core_color, (int(p.x), int(p.y)), int(p.size))
    return new_particle_list

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cyber-Calc v1.0")
    clock = pygame.time.Clock()
    
    font_large = pygame.font.SysFont("consolas", 48, bold=True)
    font_small = pygame.font.SysFont("consolas", 24, bold=True)
    
    state = "NAME_ENTRY"
    user_input = ""
    result = ""
    calc_start_time = 0
    
    cursor_visible = True
    cursor_timer = 0
    side_fire_particles = []
    
    running = True
    while running:
        screen.fill(BG_COLOR)
        current_time = pygame.time.get_ticks()
        side_fire_particles = draw_side_flames(screen, side_fire_particles, state)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN:
                if state == "NAME_ENTRY":
                    if event.key == pygame.K_RETURN and len(user_input.strip()) > 0:
                        player_name = user_input
                        user_input = ""
                        state = "PLAY"
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                    else:
                        if len(user_input) < 10 and event.unicode.isalnum():
                            user_input += event.unicode.upper()

                elif state == "PLAY":
                    if event.key == pygame.K_RETURN:
                        if user_input.strip() != "":
                            if all(c in "0123456789+-*/.()" for c in user_input):
                                state = "CALCULATING"
                                calc_start_time = current_time
                            else:
                                result = "INPUT BLOCKED"
                                state = "GAMEOVER"
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                    else:
                        if event.unicode in "0123456789+-*/.()":
                            user_input += event.unicode
                
                elif state == "GAMEOVER":
                    if event.key == pygame.K_r:
                        user_input = ""
                        result = ""
                        state = "NAME_ENTRY"

        if state == "CALCULATING":
            if current_time - calc_start_time >= 1000:
                try:
                    answer = eval(user_input)
                    if isinstance(answer, float) and answer.is_integer():
                        answer = int(answer)
                    result = str(answer)
                    state = "PLAY"
                except ZeroDivisionError:
                    result = "DIVIDE BY ZERO ERR"
                    state = "GAMEOVER"
                except Exception:
                    result = "SYNTAX ERR"
                    state = "GAMEOVER"

        header_y = 50
        draw_neon_text(screen, "CYBER-CALC v1.0", font_small, NEON_PINK, 60, header_y)
        pygame.draw.line(screen, NEON_CYAN, (60, header_y + 30), (WIDTH - 60, header_y + 30), 2)
        
        if state == "NAME_ENTRY":
            draw_neon_text(screen, "ENTER YOUR ID", font_large, NEON_PINK, 200, 150)
            draw_neon_text(screen, user_input + "_", font_large, WHITE, 300, 210)
            draw_neon_text(screen, "[PRESS ENTER]", font_small, GREEN, 300, 320)

        elif state == "PLAY":
            cursor_timer += clock.get_time()
            if cursor_timer > 500: cursor_visible = not cursor_visible; cursor_timer = 0
            prompt = "INPUT> "
            draw_neon_text(screen, prompt, font_large, NEON_CYAN, 70, 170)
            input_x = 70 + font_large.size(prompt)[0]
            draw_neon_text(screen, user_input, font_large, WHITE, input_x, 170)
            if cursor_visible:
                cur_x = input_x + font_large.size(user_input)[0] + 5
                pygame.draw.rect(screen, NEON_CYAN, (cur_x, 175, 20, 40))
            if result != "":
                draw_neon_text(screen, "OUTPUT: " + result, font_small, NEON_PINK, 70, 240)
                
        elif state == "CALCULATING":
            draw_neon_text(screen, "PROCESSING...", font_large, NEON_PINK, 200, 170)
            
        elif state == "GAMEOVER":
            draw_neon_text(screen, result, font_large, (255, 0, 0), 200, 170)
            draw_neon_text(screen, "[PRESS 'R' TO REBOOT]", font_small, WHITE, 250, 320)

        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()
