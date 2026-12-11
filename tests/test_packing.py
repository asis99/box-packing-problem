import pytest

from app.catalogue import load_catalogue
from app.packing import Item, UnpackableItemError, pack

CAT = load_catalogue()


def item(i, w, h, l, wt=1):
    return Item(i, w, h, l, wt)


def test_example_from_brief_fits_in_one_box():
    boxes = pack([item(123, 10, 10, 10, 5), item(125, 5, 5, 10, 10)], CAT)
    assert len(boxes) == 1
    assert boxes[0].box_type.name == "B"  # smallest-volume box that works (B < A)


def test_rotation_is_allowed():
    # 400x300x300 only fits box C when rotated to 300w x 400h x 300l
    assert len(pack([item(1, 400, 300, 300)], CAT)) == 1


def test_eight_cubes_fit_one_big_box_nine_need_two():
    assert len(pack([item(i, 150, 150, 150) for i in range(8)], CAT)) == 1
    assert len(pack([item(i, 150, 150, 150) for i in range(9)], CAT)) == 2


def test_weight_limit_forces_extra_box():
    items = [item(i, 10, 10, 10, 800) for i in range(4)]  # C holds 3 by weight
    assert len(pack(items, CAT)) == 2


def test_no_box_exceeds_weight_and_every_item_packed_once():
    items = [item(i, 50 + i, 40, 60, 300 + i) for i in range(30)]
    boxes = pack(items, CAT)
    packed = sorted(i.id for b in boxes for i in b.items)
    assert packed == sorted(i.id for i in items)
    assert all(b.total_weight <= b.box_type.max_weight for b in boxes)


def test_oversized_item_raises():
    with pytest.raises(UnpackableItemError) as e:
        pack([item(7, 500, 500, 500), item(8, 1, 1, 1)], CAT)
    assert e.value.item_ids == [7]


def test_overweight_item_raises():
    with pytest.raises(UnpackableItemError):
        pack([item(1, 10, 10, 10, 5000)], CAT)
