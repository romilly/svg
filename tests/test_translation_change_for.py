"""translation_change_for(delta) says how much to change a drawable's last move_to
(or a new one, if it has none) so that it moves by delta on the page."""
import pytest

from svg.core import GroupedDrawable
from svg.point import Point
from svg.transform import Translation


def change(drawable, dx, dy):
    c = drawable.translation_change_for(Point(dx, dy))
    return pytest.approx(c.x), pytest.approx(c.y)


def moved_by(drawable, dx, dy):
    """Apply the change, as an editor would to the code, and see how far the origin moves."""
    before = drawable.location_of(Point(0, 0))
    c = drawable.translation_change_for(Point(dx, dy))
    translations = [t for t in drawable.transformations if isinstance(t, Translation)]
    if translations:
        translations[-1].vector = translations[-1].vector + c
    else:
        drawable.move_to(c)
    after = drawable.location_of(Point(0, 0))
    return pytest.approx(after.x - before.x), pytest.approx(after.y - before.y)


def test_without_rotation_the_change_is_the_move():
    g = GroupedDrawable().move_to(Point(30, 40))
    assert change(g, 5, -2) == (5, -2)


def test_after_a_rotation_the_change_is_turned_back():
    # after rotate(-90), move_to works in the rotated frame: +y there is +x on the page
    g = GroupedDrawable().rotate(-90, Point(40, 400)).move_to(Point(40, 400))
    assert change(g, 5, 0) == (0, 5)


def test_without_a_move_to_the_change_is_for_a_new_one_added_last():
    g = GroupedDrawable().rotate(90, Point(10, 10))
    assert change(g, 0, 3) == (3, 0)


def test_a_rotation_after_the_last_move_to_does_not_affect_the_change():
    g = GroupedDrawable().move_to(Point(30, 40)).rotate(45, Point(5, 5))
    assert change(g, 5, -2) == (5, -2)


def test_does_not_change_the_drawable():
    g = GroupedDrawable().rotate(-90, Point(40, 400)).move_to(Point(40, 400))
    g.translation_change_for(Point(5, 0))
    assert g.transformation() == GroupedDrawable().rotate(-90, Point(40, 400)).move_to(Point(40, 400)).transformation()


@pytest.mark.parametrize('make', [
    lambda: GroupedDrawable().move_to(Point(30, 40)),
    lambda: GroupedDrawable().rotate(-90, Point(40, 400)).move_to(Point(80, 400)),
    lambda: GroupedDrawable().rotate(30, Point(7, 3)).move_to(Point(1, 2)).rotate(15),
    lambda: GroupedDrawable().rotate(90, Point(10, 10)),
    lambda: GroupedDrawable(),
])
def test_applying_the_change_moves_the_drawable_by_the_delta(make):
    assert moved_by(make(), 12, -7) == (12, -7)
