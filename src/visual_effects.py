"""Visual effects system for atmospheric game elements."""

import pygame
import random
import math
from typing import List, Tuple


class Particle:
    """Base particle class for visual effects."""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, lifetime: int, color: Tuple[int, int, int]):
        """Initialize a particle.
        
        Args:
            x: X position
            y: Y position
            vx: X velocity
            vy: Y velocity
            lifetime: Frames until particle disappears
            color: RGB color tuple
        """
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.size = 2
    
    def update(self):
        """Update particle position and lifetime."""
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
    
    def is_alive(self) -> bool:
        """Check if particle is still alive."""
        return self.lifetime > 0
    
    def get_alpha(self) -> int:
        """Get alpha value based on lifetime (fade out)."""
        return int(255 * (self.lifetime / self.max_lifetime))
    
    def draw(self, surface: pygame.Surface):
        """Draw the particle."""
        alpha = self.get_alpha()
        if alpha > 0:
            # Create a surface with per-pixel alpha
            particle_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(particle_surf, color_with_alpha, (self.size, self.size), self.size)
            surface.blit(particle_surf, (int(self.x) - self.size, int(self.y) - self.size))


class ParticleSystem:
    """Manages a collection of particles."""
    
    def __init__(self):
        """Initialize the particle system."""
        self.particles: List[Particle] = []
    
    def add_particle(self, particle: Particle):
        """Add a particle to the system."""
        self.particles.append(particle)
    
    def update(self):
        """Update all particles and remove dead ones."""
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive():
                self.particles.remove(particle)
    
    def draw(self, surface: pygame.Surface):
        """Draw all particles."""
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        """Clear all particles."""
        self.particles.clear()


class CandleFlickerEffect:
    """Animated candle flame effect for library ambiance."""
    
    def __init__(self, x: int, y: int):
        """Initialize candle flicker effect at position.
        
        Args:
            x: X position of candle
            y: Y position of candle
        """
        self.x = x
        self.y = y
        self.particle_system = ParticleSystem()
        self.spawn_timer = 0
        self.spawn_rate = 3  # Spawn particle every N frames
    
    def update(self):
        """Update the candle flicker effect."""
        self.spawn_timer += 1
        
        # Spawn new flame particles
        if self.spawn_timer >= self.spawn_rate:
            self.spawn_timer = 0
            # Create flickering flame particle
            vx = random.uniform(-0.5, 0.5)
            vy = random.uniform(-1.5, -0.5)  # Upward movement
            lifetime = random.randint(20, 40)
            # Flame colors: orange to yellow
            colors = [
                (255, 147, 79),   # CANDLELIGHT_ORANGE
                (255, 191, 128),  # CANDLELIGHT_AMBER
                (255, 200, 100),  # Yellow-ish
            ]
            color = random.choice(colors)
            particle = Particle(self.x, self.y, vx, vy, lifetime, color)
            particle.size = random.randint(2, 4)
            self.particle_system.add_particle(particle)
        
        self.particle_system.update()
    
    def draw(self, surface: pygame.Surface):
        """Draw the candle flicker effect."""
        self.particle_system.draw(surface)


class DustMoteEffect:
    """Floating dust motes for atmospheric library feel."""
    
    def __init__(self, bounds: Tuple[int, int, int, int], num_motes: int = 30):
        """Initialize dust mote effect.
        
        Args:
            bounds: (x, y, width, height) area for dust motes
            num_motes: Number of dust particles
        """
        self.x, self.y, self.width, self.height = bounds
        self.particle_system = ParticleSystem()
        
        # Create initial dust motes
        for _ in range(num_motes):
            self._spawn_dust_mote()
    
    def _spawn_dust_mote(self):
        """Spawn a single dust mote."""
        x = random.uniform(self.x, self.x + self.width)
        y = random.uniform(self.y, self.y + self.height)
        vx = random.uniform(-0.2, 0.2)
        vy = random.uniform(-0.3, 0.1)  # Slight upward drift
        lifetime = random.randint(200, 400)  # Long-lived
        color = (200, 200, 200)  # Light gray dust
        particle = Particle(x, y, vx, vy, lifetime, color)
        particle.size = 1
        self.particle_system.add_particle(particle)
    
    def update(self):
        """Update dust motes and respawn as needed."""
        # Remove out-of-bounds particles
        for particle in self.particle_system.particles[:]:
            if (particle.x < self.x or particle.x > self.x + self.width or
                particle.y < self.y or particle.y > self.y + self.height):
                self.particle_system.particles.remove(particle)
                self._spawn_dust_mote()  # Replace with new one
        
        self.particle_system.update()
        
        # Maintain particle count
        while len(self.particle_system.particles) < 30:
            self._spawn_dust_mote()
    
    def draw(self, surface: pygame.Surface):
        """Draw dust motes."""
        self.particle_system.draw(surface)


class GlowOverlay:
    """Soft glow overlay for candlelight atmosphere."""
    
    def __init__(self, x: int, y: int, width: int, height: int, color: Tuple[int, int, int], intensity: float = 0.3):
        """Initialize glow overlay.
        
        Args:
            x: X position
            y: Y position
            width: Width of glow area
            height: Height of glow area
            color: RGB color of glow
            intensity: Glow intensity (0.0 to 1.0)
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.intensity = intensity
        self.pulse_timer = 0
    
    def update(self):
        """Update the glow effect (subtle pulse)."""
        self.pulse_timer += 0.05
    
    def draw(self, surface: pygame.Surface):
        """Draw the glow overlay."""
        # Create pulsing effect
        pulse = 0.8 + 0.2 * math.sin(self.pulse_timer)
        alpha = int(255 * self.intensity * pulse)
        
        # Create overlay surface
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Create radial gradient effect (approximate with circles)
        center_x = self.width // 2
        center_y = self.height // 2
        max_radius = max(self.width, self.height)
        
        for i in range(5):
            radius = int(max_radius * (1 - i * 0.2))
            circle_alpha = int(alpha * (1 - i * 0.2))
            color_with_alpha = (*self.color, circle_alpha)
            pygame.draw.circle(overlay, color_with_alpha, (center_x, center_y), radius)
        
        surface.blit(overlay, (self.x, self.y), special_flags=pygame.BLEND_RGBA_ADD)
