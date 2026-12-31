"""Offscreen checks for the kitchen continuity and restart state."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from panda3d.core import loadPrcFileData

loadPrcFileData("", "window-type offscreen\naudio-library-name null")
from core.game_manager import GameManager


def main():
    app = GameManager()
    try:
        house = app.story.house
        assert house.grocery_state == "available"
        assert not house.fridge_open
        house._pick_up_groceries()
        assert house.grocery_state == "carrying"
        house._use_fridge()
        for _ in range(20):
            house.update(0.05)
        assert house.fridge_angle == 100.0
        house._use_fridge()
        assert house.grocery_state == "stored"
        assert house.fridge_open
        house._use_fridge()
        assert not house.fridge_open
        app.story._scene5_mid()
        assert house.fridge_open
        house._use_fridge()
        assert not house.fridge_open
        house.reset_kitchen()
        assert house.grocery_state == "available"
        assert not house.fridge_open
        print("Kitchen continuity checks passed")
    finally:
        app.destroy()


if __name__ == "__main__":
    main()
