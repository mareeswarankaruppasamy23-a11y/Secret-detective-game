import pygame
import sys
import math
import random

# Initialize Pygame
pygame.init()

# Screen & Visual Constants
WIDTH, HEIGHT = 1200, 760
FPS = 60

# Neon-Noir Color Palette
BG_DARK = (10, 14, 23)
PANEL_BG = (18, 25, 38)
PANEL_BORDER = (45, 65, 95)
NEON_CYAN = (0, 240, 255)
NEON_AMBER = (255, 185, 0)
NEON_RED = (255, 55, 95)
NEON_GREEN = (0, 230, 130)
TEXT_MAIN = (230, 238, 248)
TEXT_MUTED = (130, 148, 175)

# Fonts
FONT_TITLE = pygame.font.SysFont("consolas", 28, bold=True)
FONT_HEADER = pygame.font.SysFont("consolas", 20, bold=True)
FONT_BODY = pygame.font.SysFont("consolas", 16)
FONT_SMALL = pygame.font.SysFont("consolas", 14)
FONT_LARGE_NUM = pygame.font.SysFont("consolas", 32, bold=True)


class Particle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed_y = random.uniform(-0.4, -0.1)
        self.radius = random.randint(1, 2)
        self.alpha = random.randint(40, 130)

    def update(self):
        self.y += self.speed_y
        if self.y < 0:
            self.y = HEIGHT
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        s = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*NEON_CYAN, self.alpha), (self.radius, self.radius), self.radius)
        surface.blit(s, (self.x, self.y))


class Button:
    def __init__(self, rect, text, color=NEON_CYAN, filled=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.filled = filled
        self.hovered = False

    def draw(self, surface):
        self.hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        fill_alpha = 60 if self.hovered else (35 if self.filled else 15)
        
        btn_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(btn_surf, (*self.color, fill_alpha), btn_surf.get_rect(), border_radius=6)
        surface.blit(btn_surf, self.rect.topleft)
        
        border_w = 2 if self.hovered else 1
        pygame.draw.rect(surface, self.color, self.rect, border_w, border_radius=6)
        
        txt_surf = FONT_HEADER.render(self.text, True, TEXT_MAIN if self.hovered else self.color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class DetectiveGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("CHRONO-SLEUTH // Quantum Vault Heist")
        self.clock = pygame.time.Clock()
        self.particles = [Particle() for _ in range(55)]
        self.scanline_surf = self._create_scanlines()
        self.reset_case()

    def _create_scanlines(self):
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(0, HEIGHT, 4):
            pygame.draw.line(surf, (0, 0, 0, 35), (0, y), (WIDTH, y))
        return surf

    def reset_case(self):
        self.state = "PLAYING"  # PLAYING, WON, LOST
        self.time_left = 300.0  # 5 minutes IQ timer
        self.active_tab = 0
        
        # Case Data
        self.suspects = ["Dr. Aris", "Kira Vance", "M. Sterling"]
        self.keys = ["Alpha Key", "Beta Key", "Gamma Key"]
        self.alibis = ["Server Room", "Rooftop", "Cafeteria"]
        
        # Solution: Kira Vance used Gamma Key while claiming Cafeteria
        self.solution = {
            "culprit": "Kira Vance",
            "key": "Gamma Key",
            "alibi": "Cafeteria"
        }

        # Evidence Files
        self.evidence_tabs = [
            {
                "title": "01. INCIDENT BRIEF",
                "lines": [
                    "TARGET: Quantum Core Prototype Blueprint",
                    "TIME OF BREACH: 02:14 AM",
                    "",
                    "FACTS ESTABLISHED:",
                    "- Only ONE suspect breached the vault.",
                    "- Each suspect holds a unique cryptographic key.",
                    "- Each suspect claimed a different location at 02:14 AM.",
                    "- The culprit's key was used to bypass the firewall."
                ]
            },
            {
                "title": "02. WITNESS & SENSOR LOGS",
                "lines": [
                    "LOG A: Dr. Aris's biometric badge pinged the Rooftop",
                    "       door continuously from 02:00 AM to 02:30 AM.",
                    "",
                    "LOG B: The holder of the Alpha Key was seen drinking",
                    "       espresso in the Cafeteria, OR was in the Server Room.",
                    "       (Correction: Cafeteria cameras show NO Alpha Key).",
                    "",
                    "LOG C: M. Sterling does NOT possess the Gamma Key.",
                    "LOG D: Whoever was in the Server Room holds the Alpha Key."
                ]
            },
            {
                "title": "03. ENCRYPTED TERMINAL",
                "lines": [
                    "INTERCEPTED VAULT LOG (CAESAR SHIFT CIPHER):",
                    "Encrypted String:  J D P P D   N H B   E U H D F K",
                    "",
                    "HINT: Standard 3-letter forward alphabet shift (A -> D).",
                    "Use the Cipher Decoder below to reveal which key",
                    "triggered the vault breach!"
                ]
            }
        ]

        # Cipher State
        self.cipher_text = "JDPPD NHB EUHDFK"
        self.cipher_shift = 0
        
        # Logic Grid State: 0 = Unknown (?), 1 = Eliminated (X), 2 = Confirmed (✓)
        # Rows: Suspects (0..2), Cols: Keys (0..2) + Alibis (3..5)
        self.grid = [[0 for _ in range(6)] for _ in range(3)]
        
        # Final Accusation Selectors
        self.sel_suspect = 0
        self.sel_key = 0
        self.sel_alibi = 0

        # UI Buttons
        self.tab_buttons = [
            Button((30, 95, 220, 38), "01. BRIEFING", NEON_CYAN),
            Button((260, 95, 220, 38), "02. SENSOR LOGS", NEON_CYAN),
            Button((490, 95, 220, 38), "03. CIPHER LOG", NEON_AMBER),
        ]
        self.shift_minus_btn = Button((70, 420, 50, 40), "-", NEON_AMBER)
        self.shift_plus_btn = Button((240, 420, 50, 40), "+", NEON_AMBER)
        
        self.accuse_sus_btn = Button((755, 515, 395, 38), f"SUSPECT: {self.suspects[0]}", NEON_CYAN)
        self.accuse_key_btn = Button((755, 563, 395, 38), f"KEY USED: {self.keys[0]}", NEON_CYAN)
        self.accuse_ali_btn = Button((755, 611, 395, 38), f"CLAIMED ALIBI: {self.alibis[0]}", NEON_CYAN)
        self.submit_btn = Button((755, 665, 395, 50), "EXECUTE ARREST WARRANT", NEON_RED, filled=True)
        self.restart_btn = Button((WIDTH // 2 - 140, 480, 280, 50), "REBOOT SIMULATION", NEON_CYAN, filled=True)

    def decode_caesar(self, text, shift):
        result = []
        for char in text:
            if 'A' <= char <= 'Z':
                idx = (ord(char) - ord('A') - shift) % 26
                result.append(chr(ord('A') + idx))
            else:
                result.append(char)
        return "".join(result)

    def draw_panel(self, rect, title=None, border_color=PANEL_BORDER):
        r = pygame.Rect(rect)
        surf = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
        pygame.draw.rect(surf, (*PANEL_BG, 230), surf.get_rect(), border_radius=8)
        self.screen.blit(surf, r.topleft)
        pygame.draw.rect(self.screen, border_color, r, 1, border_radius=8)
        
        # Corner tech accents
        accent_len = 12
        pygame.draw.line(self.screen, NEON_CYAN, r.topleft, (r.left + accent_len, r.top), 2)
        pygame.draw.line(self.screen, NEON_CYAN, r.topleft, (r.left, r.top + accent_len), 2)
        pygame.draw.line(self.screen, NEON_CYAN, r.bottomright, (r.right - accent_len, r.bottom), 2)
        pygame.draw.line(self.screen, NEON_CYAN, r.bottomright, (r.right, r.bottom - accent_len), 2)

        if title:
            lbl = FONT_HEADER.render(title, True, NEON_CYAN)
            self.screen.blit(lbl, (r.left + 16, r.top + 12))
            pygame.draw.line(self.screen, PANEL_BORDER, (r.left + 16, r.top + 40), (r.right - 16, r.top + 40), 1)

    def draw_header(self):
        self.draw_panel((30, 20, WIDTH - 60, 60))
        title = FONT_TITLE.render("CHRONO-SLEUTH // QUANTUM VAULT HEIST", True, NEON_CYAN)
        self.screen.blit(title, (50, 35))

        mins = int(self.time_left) // 60
        secs = int(self.time_left) % 60
        timer_color = NEON_RED if self.time_left < 60 else NEON_AMBER
        timer_txt = FONT_TITLE.render(f"LOCKDOWN IN: {mins:02d}:{secs:02d}", True, timer_color)
        self.screen.blit(timer_txt, (WIDTH - 340, 35))

    def draw_evidence_section(self):
        for i, btn in enumerate(self.tab_buttons):
            btn.filled = (i == self.active_tab)
            btn.draw(self.screen)

        self.draw_panel((30, 145, 680, 360), self.evidence_tabs[self.active_tab]["title"])
        
        y_offset = 200
        for line in self.evidence_tabs[self.active_tab]["lines"]:
            color = NEON_AMBER if line.startswith("Encrypted") or line.startswith("FACTS") else TEXT_MAIN
            txt = FONT_BODY.render(line, True, color)
            self.screen.blit(txt, (50, y_offset))
            y_offset += 26

        # Interactive Cipher Decoder inside Tab 2 (index 2)
        if self.active_tab == 2:
            pygame.draw.rect(self.screen, (12, 18, 28), (50, 375, 640, 110), border_radius=6)
            pygame.draw.rect(self.screen, NEON_AMBER, (50, 375, 640, 110), 1, border_radius=6)
            
            lbl = FONT_SMALL.render("DECRYPTION SHIFT OFFSET:", True, TEXT_MUTED)
            self.screen.blit(lbl, (70, 390))
            
            self.shift_minus_btn.draw(self.screen)
            shift_val = FONT_LARGE_NUM.render(f"{self.cipher_shift:02d}", True, NEON_AMBER)
            self.screen.blit(shift_val, (160, 423))
            self.shift_plus_btn.draw(self.screen)

            decoded = self.decode_caesar(self.cipher_text, self.cipher_shift)
            dec_color = NEON_GREEN if self.cipher_shift == 3 else NEON_CYAN
            dec_lbl = FONT_SMALL.render("DECODED OUTPUT:", True, TEXT_MUTED)
            dec_txt = FONT_HEADER.render(decoded, True, dec_color)
            self.screen.blit(dec_lbl, (340, 395))
            self.screen.blit(dec_txt, (340, 428))

    def draw_logic_grid(self):
        self.draw_panel((30, 520, 680, 210), "DEDUCTION MATRIX (Click cells to toggle: ? -> X -> ✓)")
        
        headers = self.keys + self.alibis
        start_x, start_y = 185, 575
        cell_w, cell_h = 82, 42

        # Draw Column Headers
        for c, h_text in enumerate(headers):
            short_h = h_text.replace(" Key", "").replace(" Room", "")
            color = NEON_AMBER if c < 3 else NEON_CYAN
            txt = FONT_SMALL.render(short_h, True, color)
            txt_rect = txt.get_rect(center=(start_x + c * cell_w + cell_w // 2, start_y - 12))
            self.screen.blit(txt, txt_rect)

        # Draw Rows
        for r, sus in enumerate(self.suspects):
            row_y = start_y + r * cell_h
            sus_txt = FONT_BODY.render(sus, True, TEXT_MAIN)
            self.screen.blit(sus_txt, (50, row_y + 12))

            for c in range(6):
                cell_rect = pygame.Rect(start_x + c * cell_w + 4, row_y + 3, cell_w - 8, cell_h - 6)
                val = self.grid[r][c]
                
                if val == 0:
                    bg, sym, sym_col = (25, 35, 52), "?", TEXT_MUTED
                elif val == 1:
                    bg, sym, sym_col = (60, 20, 30), "X", NEON_RED
                else:
                    bg, sym, sym_col = (15, 65, 45), "✓", NEON_GREEN

                pygame.draw.rect(self.screen, bg, cell_rect, border_radius=4)
                pygame.draw.rect(self.screen, PANEL_BORDER, cell_rect, 1, border_radius=4)
                
                s_surf = FONT_HEADER.render(sym, True, sym_col)
                self.screen.blit(s_surf, s_surf.get_rect(center=cell_rect.center))

    def draw_right_sidebar(self):
        # Holographic Suspect Scanner Visual
        self.draw_panel((735, 95, 435, 350), "BIOMETRIC HOLO-SCANNER")
        
        cx, cy = 952, 250
        t = pygame.time.get_ticks() / 1000.0
        
        # Rotating radar rings
        for radius, speed, col in [(95, 1.2, NEON_CYAN), (70, -1.8, NEON_AMBER), (45, 2.5, NEON_CYAN)]:
            pygame.draw.circle(self.screen, (*col, 80), (cx, cy), radius, 1)
            angle = t * speed
            px = cx + math.cos(angle) * radius
            py = cy + math.sin(angle) * radius
            pygame.draw.circle(self.screen, col, (int(px), int(py)), 4)

        # Stylized suspect silhouette
        pygame.draw.circle(self.screen, NEON_CYAN, (cx, cy - 18), 18, 2)
        pygame.draw.arc(self.screen, NEON_CYAN, (cx - 32, cy + 5, 64, 50), 0, math.pi, 2)
        
        status_txt = FONT_SMALL.render(f"ANALYZING PROFILE: {self.suspects[self.sel_suspect].upper()}", True, NEON_AMBER)
        self.screen.blit(status_txt, status_txt.get_rect(center=(cx, cy + 125)))

        # Accusation Terminal
        self.draw_panel((735, 460, 435, 270), "FINAL ACCUSATION TERMINAL", NEON_RED)
        self.accuse_sus_btn.text = f"CULPRIT: {self.suspects[self.sel_suspect]}"
        self.accuse_key_btn.text = f"KEY USED: {self.keys[self.sel_key]}"
        self.accuse_ali_btn.text = f"ALIBI CLAIMED: {self.alibis[self.sel_alibi]}"

        self.accuse_sus_btn.draw(self.screen)
        self.accuse_key_btn.draw(self.screen)
        self.accuse_ali_btn.draw(self.screen)
        self.submit_btn.draw(self.screen)

    def draw_end_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 20, 225))
        self.screen.blit(overlay, (0, 0))

        box = pygame.Rect(WIDTH // 2 - 340, 200, 680, 360)
        border_col = NEON_GREEN if self.state == "WON" else NEON_RED
        self.draw_panel(box, "CASE RESOLUTION REPORT", border_col)

        if self.state == "WON":
            headline = FONT_TITLE.render("CASE SOLVED // WARRANT VERIFIED", True, NEON_GREEN)
            desc1 = FONT_BODY.render("Brilliant deduction, Detective. You cross-referenced the", True, TEXT_MAIN)
            desc2 = FONT_BODY.render("Caesar cipher (GAMMA KEY BREACH) with the sensor logs to", True, TEXT_MAIN)
            desc3 = FONT_BODY.render("prove Kira Vance infiltrated the vault from the Cafeteria.", True, TEXT_MAIN)
            score = int(self.time_left * 15)
            stat = FONT_HEADER.render(f"IQ EFFICIENCY SCORE: {score} PTS", True, NEON_AMBER)
        else:
            headline = FONT_TITLE.render("CASE FAILED // SECURITY LOCKDOWN", True, NEON_RED)
            desc1 = FONT_BODY.render("Your accusation failed verification or time expired.", True, TEXT_MAIN)
            desc2 = FONT_BODY.render("The real culprit wiped the quantum core and escaped.", True, TEXT_MAIN)
            desc3 = FONT_BODY.render("Hint: Decode the Cipher first, then eliminate by logs.", True, NEON_AMBER)
            stat = FONT_HEADER.render("STATUS: SUSPECT AT LARGE", True, NEON_RED)

        self.screen.blit(headline, headline.get_rect(center=(WIDTH // 2, 275)))
        self.screen.blit(desc1, desc1.get_rect(center=(WIDTH // 2, 325)))
        self.screen.blit(desc2, desc2.get_rect(center=(WIDTH // 2, 352)))
        self.screen.blit(desc3, desc3.get_rect(center=(WIDTH // 2, 379)))
        self.screen.blit(stat, stat.get_rect(center=(WIDTH // 2, 425)))
        self.restart_btn.draw(self.screen)

    def handle_grid_click(self, pos):
        start_x, start_y = 185, 575
        cell_w, cell_h = 82, 42
        for r in range(3):
            for c in range(6):
                cell_rect = pygame.Rect(start_x + c * cell_w + 4, start_y + r * cell_h + 3, cell_w - 8, cell_h - 6)
                if cell_rect.collidepoint(pos):
                    self.grid[r][c] = (self.grid[r][c] + 1) % 3

    def verify_accusation(self):
        chosen_sus = self.suspects[self.sel_suspect]
        chosen_key = self.keys[self.sel_key]
        chosen_ali = self.alibis[self.sel_alibi]

        if (chosen_sus == self.solution["culprit"] and
            chosen_key == self.solution["key"] and
            chosen_ali == self.solution["alibi"]):
            self.state = "WON"
        else:
            self.state = "LOST"

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            
            if self.state == "PLAYING":
                self.time_left -= dt
                if self.time_left <= 0:
                    self.time_left = 0
                    self.state = "LOST"

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.state == "PLAYING":
                    for i, btn in enumerate(self.tab_buttons):
                        if btn.is_clicked(event):
                            self.active_tab = i

                    if self.active_tab == 2:
                        if self.shift_minus_btn.is_clicked(event):
                            self.cipher_shift = (self.cipher_shift - 1) % 26
                        if self.shift_plus_btn.is_clicked(event):
                            self.cipher_shift = (self.cipher_shift + 1) % 26

                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.handle_grid_click(event.pos)

                    if self.accuse_sus_btn.is_clicked(event):
                        self.sel_suspect = (self.sel_suspect + 1) % len(self.suspects)
                    if self.accuse_key_btn.is_clicked(event):
                        self.sel_key = (self.sel_key + 1) % len(self.keys)
                    if self.accuse_ali_btn.is_clicked(event):
                        self.sel_alibi = (self.sel_alibi + 1) % len(self.alibis)
                    if self.submit_btn.is_clicked(event):
                        self.verify_accusation()
                else:
                    if self.restart_btn.is_clicked(event):
                        self.reset_case()

            # Render Frame
            self.screen.fill(BG_DARK)
            for p in self.particles:
                p.update()
                p.draw(self.screen)

            self.draw_header()
            self.draw_evidence_section()
            self.draw_logic_grid()
            self.draw_right_sidebar()

            if self.state != "PLAYING":
                self.draw_end_screen()

            # CRT Scanline Overlay
            self.screen.blit(self.scanline_surf, (0, 0))
            pygame.display.flip()


if __name__ == "__main__":
    game = DetectiveGame()
    game.run()
