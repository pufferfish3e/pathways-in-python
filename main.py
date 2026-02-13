from src.game_app import GameApp
from dotenv import load_dotenv


def main():
    """Entry point for the application."""
    # Load environment variables from .env file
    load_dotenv()
    
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()
