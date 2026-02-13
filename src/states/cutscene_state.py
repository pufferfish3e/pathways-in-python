"""Cutscene state implementation."""

import os
from moviepy import VideoFileClip
import pygame
import numpy as np
from .base_state import BaseState
from ..constants import *
from ..puzzles import Puzzle1CursedCleanup


class CutsceneState(BaseState):
    """Cutscene state that plays before the game starts."""
    
    def __init__(self, game_app):
        """Initialize the cutscene state."""
        super().__init__(game_app)

        # Fonts
        self.font_large = pygame.font.Font(FONT_PATH, FONT_SIZE_LARGE)
        self.font_small = pygame.font.Font(FONT_PATH, FONT_SIZE_SMALL)
        self.font_skip = pygame.font.Font(FONT_PATH, 20)

        # Cutscene timing (0–40 seconds)
        self.timer = 0
        self.duration = 40000
        self.skippable = True
        self.ended = False

        # Placeholder layout (rectangles only)
        # Videos will occupy full screen (placeholders match full width/height)
        self.video_width = self.width
        self.video_height = self.height

        # Unsettling moment timing (micro flicker/shift, < 1s)
        self.unsettle_start = 28700
        self.unsettle_end = 28780

        # Lightning flash timing
        self.lightning_start = 18200
        self.lightning_end = 18400

        # Video: first scene (cs1.mp4)
        self.cs1_clip = None
        self.cs1_error = None
        self.cs1_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "assets", "cs1.mp4")
        )
        self._load_cs1_video()

        # Video: second scene (cs2.mp4) - castle reveal
        self.cs2_clip = None
        self.cs2_error = None
        self.cs2_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "assets", "cs2.mp4")
        )
        self._load_cs2_video()

        # Video: third scene (cs3.mp4)
        self.cs3_clip = None
        self.cs3_error = None
        self.cs3_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "assets", "cs3.mp4")
        )
        self._load_cs3_video()

        # Video: fourth scene (cs4.mp4)
        self.cs4_clip = None
        self.cs4_error = None
        self.cs4_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "assets", "cs4.mp4")
        )
        self._load_cs4_video()

    def _load_cs1_video(self):
        """Load the first cutscene video using moviepy (if available)."""
        try:
            self.cs1_clip = VideoFileClip(self.cs1_path).without_audio()
        except Exception as exc:
            self.cs1_clip = None
            self.cs1_error = str(exc)

    def _load_cs2_video(self):
        """Load the second cutscene video using moviepy."""
        try:
            self.cs2_clip = VideoFileClip(self.cs2_path).without_audio()
        except Exception as exc:
            self.cs2_clip = None
            self.cs2_error = str(exc)

    def _load_cs3_video(self):
        """Load the third cutscene video using moviepy."""
        try:
            self.cs3_clip = VideoFileClip(self.cs3_path).without_audio()
        except Exception as exc:
            self.cs3_clip = None
            self.cs3_error = str(exc)

    def _load_cs4_video(self):
        """Load the fourth cutscene video using moviepy."""
        try:
            self.cs4_clip = VideoFileClip(self.cs4_path).without_audio()
        except Exception as exc:
            self.cs4_clip = None
            self.cs4_error = str(exc)
    
    def handle_events(self, event):
        """Handle cutscene input events."""
        if event.type == pygame.KEYDOWN:
            if self.skippable and (event.key == pygame.K_SPACE or event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE):
                self.skip_cutscene()
    
    def skip_cutscene(self):
        """Skip the cutscene and go to game."""
        print("Cutscene skipped")
        self._end_cutscene()
    
    def update(self):
        """Update cutscene logic."""
        self.timer += self.game_app.clock.get_time()

        # Auto-advance after duration
        if self.timer >= self.duration:
            self._end_cutscene()
    
    def draw(self):
        """Draw the cutscene screen."""
        t = self.timer

        # 0–3s: pure black
        if t < 3000:
            self.screen.fill(BLACK)
            return

        # Base screen
        self.screen.fill(BLACK)

        # 3–8s: first video scene (cs1.mp4)
        if 2000 <= t < 7000 and self.cs1_clip:
            frame_time = (t - 3000) / 1000.0
            self._draw_video_frame(self.cs1_clip, frame_time)

        # 3–4s: fade in from black
        if 2000 <= t < 3000:
            fade_in_alpha = int(255 * (1 - (t - 2000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_in_alpha), (0, 0, self.video_width, self.video_height))

        # 6–7s: fade out to black
        if 6000 <= t < 7000:
            fade_out_alpha = int(255 * ((t - 6000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_out_alpha), (0, 0, self.video_width, self.video_height))

        # 8–10s: black screen (no castle after first video)
        castle_alpha = 0

        # 11–15s: second video scene (cs2.mp4) - slow castle reveal
        if 14000 <= t < 19000 and self.cs2_clip:
            cs2_frame_time = (t - 14000) / 1000.0
            self._draw_video_frame(self.cs2_clip, cs2_frame_time)

        # 11–12s: fade in from black (second video)
        if 14000 <= t < 15000:
            fade_in_alpha = int(255 * (1 - (t - 14000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_in_alpha), (0, 0, self.video_width, self.video_height))

        # 14–15s: fade out to black (second video)
        if 18000 <= t < 19000:
            fade_out_alpha = int(255 * ((t - 18000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_out_alpha), (0, 0, self.video_width, self.video_height))

        # 16–18s: black screen (no castle after second video)
        castle_alpha = 0

        # 18–21s: slight zoom (scale up rectangle)
        if 18000 <= t <= 21000:
            zoom_factor = 1.0 + 0.06 * ((t - 18000) / 3000)
        elif t > 21000:
            zoom_factor = 1.06
        else:
            zoom_factor = 1.0

        castle_w = int(self.video_width * zoom_factor)
        castle_h = int(self.video_height * zoom_factor)
        castle_x = self.width // 2 - castle_w // 2
        castle_y = self.height // 2 - castle_h // 2

        # 20–23s: micro unsettling movement (1–2 px shift)
        if self.unsettle_start <= t <= self.unsettle_end:
            castle_x += 2
            castle_y -= 1

        # 10.5–11.5s: first line fades in/out (delayed, equal fade times)
        line1_alpha = self._fade_in_out(t, 8000, 11000)
        if line1_alpha > 0:
            self._draw_text("No one remembers when it appeared.", self.height // 2, line1_alpha)
        
        # 10.5–11.5s: first line fades in/out (delayed, equal fade times)
        line2_alpha = self._fade_in_out(t, 11000, 14000)
        if line2_alpha > 0:
            self._draw_text("It was just… there.", self.height // 2, line2_alpha)

        

        # Optional subtle static overlay 10.5–11.5s (rectangles only)
        # if 8000 <= t <= 11500:
        #     self._draw_rect_alpha((40, 40, 40, 30), (30, 40, 80, 6))
        #     self._draw_rect_alpha((40, 40, 40, 25), (self.width - 140, 120, 90, 5))
        #     self._draw_rect_alpha((40, 40, 40, 22), (120, self.height - 180, 100, 6))

        # 18–21s: lightning flash (brief)
        if self.lightning_start <= t <= self.lightning_end:
            self._draw_rect_alpha((180, 200, 255, 140), (0, 0, self.video_width, self.video_height))

        # 21–25s: second line fades in/out
        line2_alpha = self._fade_in_out(t, 20000, 24000)
        if line2_alpha > 0:
            self._draw_text("You drew closer.", self.height // 2, line2_alpha)

        # 25–30s: third video scene (cs3.mp4)
        if 25000 <= t < 30000 and self.cs3_clip:
            cs3_frame_time = (t - 25000) / 1000.0
            self._draw_video_frame(self.cs3_clip, cs3_frame_time)

        # 25–26s: fade in from black (third video)
        if 25000 <= t < 26000:
            fade_in_alpha = int(255 * (1 - (t - 25000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_in_alpha), (0, 0, self.video_width, self.video_height))

        # 29–31s: bridging text between videos
        line_bridge_alpha = self._fade_in_out(t, 30000, 33000)
        if line_bridge_alpha > 0:
            self._draw_text("The castle beckoned.", self.height // 2, line_bridge_alpha)

        # 30–35s: fourth video scene (cs4.mp4) - door slams
        if 33000 <= t < 38000 and self.cs4_clip:
            cs4_frame_time = (t - 33000) / 1000.0
            self._draw_video_frame(self.cs4_clip, cs4_frame_time)

        # 33–34s: fade in from black (fourth video)
        if 33000 <= t < 34000:
            fade_in_alpha = int(255 * (1 - (t - 33000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_in_alpha), (0, 0, self.video_width, self.video_height))

        # 37–38s: fade out to black (fourth video)
        if 37000 <= t < 38000:
            fade_out_alpha = int(255 * ((t - 37000) / 1000))
            self._draw_rect_alpha((0, 0, 0, fade_out_alpha), (0, 0, self.video_width, self.video_height))

        # 38–40s: final line fades in/out
        line3_alpha = self._fade_in_out(t, 38000, 40000)
        if line3_alpha > 0:
            self._draw_text("The door slammed shut behind you.", self.height // 2, line3_alpha)

        # Skip hint (faint)
        self._draw_text("Press SPACE to skip", self.height - 30, 160, size="skip", color=(120, 120, 120))

    def _draw_rect_alpha(self, color, rect):
        """Draw a rectangle with alpha using a temporary surface."""
        x, y, w, h = rect
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill(color)
        self.screen.blit(overlay, (x, y))

    def _draw_video_frame(self, clip, frame_time):
        """Render a moviepy frame to the screen."""
        try:
            if frame_time >= clip.duration:
                frame_time = clip.duration - (1.0 / max(1, int(clip.fps)))
            frame = clip.get_frame(frame_time)
            frame = np.transpose(frame, (1, 0, 2))
            surface = pygame.surfarray.make_surface(frame)
            surface = pygame.transform.smoothscale(surface, (self.video_width, self.video_height))
            self.screen.blit(surface, (0, 0))
        except Exception:
            self._draw_rect_alpha((18, 22, 30, 255), (0, 0, self.video_width, self.video_height))

    def _fade_alpha(self, t, start, end):
        """Linear fade-in alpha between start and end (ms)."""
        if t <= start:
            return 0
        if t >= end:
            return 255
        return int(255 * ((t - start) / (end - start)))

    def _fade_in_out(self, t, start, end):
        """Fade in then out between start and end (ms)."""
        mid = (start + end) / 2
        if t < start or t > end:
            return 0
        if t <= mid:
            return int(255 * ((t - start) / (mid - start)))
        return int(255 * (1 - ((t - mid) / (end - mid))))

    def _typewriter_text(self, text, t, start, duration):
        """Return substring based on elapsed time for typewriter effect."""
        if t <= start:
            return ""
        elapsed = min(duration, t - start)
        char_count = int((elapsed / duration) * len(text))
        return text[:char_count]

    def _draw_text(self, text, y, alpha, size="small", x_offset=0, color=WHITE):
        """Draw centered text with alpha."""
        if not text:
            return
        if size == "large":
            font = self.font_large
        elif size == "skip":
            font = self.font_skip
        else:
            font = self.font_small
        surface = font.render(text, True, color)
        surface.set_alpha(alpha)
        rect = surface.get_rect(center=(self.width // 2 + x_offset, y))
        self.screen.blit(surface, rect)
    
    def enter(self):
        """Reset cutscene when entering."""
        self.timer = 0
        self.ended = False
        print("Cutscene started")
    
    def exit(self):
        """Called when exiting cutscene."""
        if self.cs1_clip:
            self.cs1_clip.close()
        print("Cutscene ended")

    def _end_cutscene(self):
        """Transition to the first puzzle after the cutscene."""
        if self.ended:
            return
        self.ended = True
        
        # Mark that player is no longer first-time and save
        self.game_app.save_manager.mark_not_first_time()
        
        # Start first puzzle
        puzzle = Puzzle1CursedCleanup()
        self.game_app.start_puzzle(puzzle)
