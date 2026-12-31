"""Entry point for 6TWELVE."""

from core.game_manager import GameManager


def main():
    app = GameManager()
    app.run()


if __name__ == "__main__":
    main()
