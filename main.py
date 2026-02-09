"""
Pathways in Python - A pygame application with state management.

This is the main entry point for the game.
"""

from src.game_app import GameApp


def main():
    """Entry point for the application."""
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()
