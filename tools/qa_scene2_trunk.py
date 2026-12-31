"""Offscreen regression test for Scene 2 trunk and grocery interactions."""
from panda3d.core import loadPrcFileData

loadPrcFileData("", "window-type offscreen\naudio-library-name null\nwin-size 640 360")

from core.game_manager import GameManager


app = GameManager()
try:
    story = app.story
    story.jump_to_scene(2)

    assert story.scene == 2
    assert story.house.grocery_state == "in_trunk"
    assert not story.car.trunk_open

    story.car.root.setPos(*story.house.local_to_world(12.6, 4.6, 0.0))
    story.car.root.setH(story.house.root.getH(app.render))
    story.mode = "foot"
    story._camera_on_player()
    story._place_player_local(12.6, 2.2, 0.0)

    assert story._near_car_trunk()
    assert story.get_interaction_prompt(None) == "Press E to open the trunk"
    assert story.handle_interaction(None)
    assert story.car.trunk_open
    for _ in range(50):
        story.car.update_trunk(1 / 60)
    assert story.car.trunk_angle == 72.0
    assert not story.car.trunk_groceries.isHidden()

    assert story.get_interaction_prompt(None) == "Press E to take the grocery bags from the trunk"
    assert story.handle_interaction(None)
    assert story.house.grocery_state == "carrying"
    assert not story.car.trunk_open
    assert story.car.trunk_groceries.isHidden()

    for _ in range(50):
        story.car.update_trunk(1 / 60)

    story.house._use_fridge()
    assert story.house.fridge_open
    story.house._use_fridge()
    assert story.house.grocery_state == "stored"
    story.house._use_fridge()
    assert not story.house.fridge_open

    print("PASS Scene 2 trunk, E open/collect, and fridge storage", flush=True)
finally:
    app.destroy()
