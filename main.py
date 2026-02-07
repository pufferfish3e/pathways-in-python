"""
Main pygame application with bs4 and langchain integration.
"""
import pygame
import sys
from bs4 import BeautifulSoup
from langchain_core.messages import HumanMessage, SystemMessage
# hello guys hi aniq and kendrick!

class GameApp:
    """Main game application class."""
    
    def __init__(self, width=800, height=600):
        """Initialize the game."""
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pathways in Python")
        self.clock = pygame.time.Clock()
        self.running = True
        self.fps = 60
        
        # Colors
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.BLUE = (0, 100, 255)
        self.GREEN = (0, 255, 0)
        
        # Font
        self.font = pygame.font.Font(None, 36)
        
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.demo_bs4()
                elif event.key == pygame.K_l:
                    self.demo_langchain()
    
    def demo_bs4(self):
        """Demonstrate BeautifulSoup functionality."""
        # Example HTML parsing
        html_content = """
        <html>
            <body>
                <h1>Welcome to Pathways in Python</h1>
                <p>This is a pygame application with web scraping capabilities.</p>
            </body>
        </html>
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        title = soup.find('h1').text
        print(f"Parsed title: {title}")
        
    def demo_langchain(self):
        """Demonstrate LangChain functionality."""
        # Example langchain usage (placeholder - requires API keys for actual use)
        messages = [
            SystemMessage(content="You are a helpful assistant for a pygame application."),
            HumanMessage(content="How can I improve my pygame application?"),
        ]
        print(f"LangChain messages created: {len(messages)} messages")
        print("Note: To use LangChain with actual LLMs, configure API keys in .env file")
    
    def update(self):
        """Update game state."""
        pass
    
    def draw(self):
        """Draw the game screen."""
        self.screen.fill(self.BLACK)
        
        # Title
        title_text = self.font.render("Pathways in Python", True, self.WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Instructions
        instructions = [
            "Press SPACE to test BeautifulSoup",
            "Press L to test LangChain",
            "Press ESC to quit",
        ]
        
        y_offset = 250
        for i, instruction in enumerate(instructions):
            text = self.font.render(instruction, True, self.BLUE)
            text_rect = text.get_rect(center=(self.width // 2, y_offset + i * 50))
            self.screen.blit(text, text_rect)
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop."""
        print("Starting Pathways in Python...")
        print("Press SPACE to test BeautifulSoup")
        print("Press L to test LangChain")
        print("Press ESC to quit")
        
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        
        pygame.quit()
        sys.exit()


def main():
    """Entry point for the application."""
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()
