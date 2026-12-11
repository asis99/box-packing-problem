from __future__ import annotations

from dataclasses import dataclass, field
from itertools import permutations


@dataclass(frozen=True)
class BoxType:
    name: str
    width: float
    height: float
    length: float
    max_weight: float

    @property
    def volume(self) -> float:
        return self.width * self.height * self.length


@dataclass(frozen=True)
class Item:
    id: int
    width: float
    height: float
    length: float
    weight: float

    @property
    def volume(self) -> float:
        return self.width * self.height * self.length

    @property
    def orientations(self) -> list[tuple[float, float, float]]:
        return sorted(set(permutations((self.width, self.height, self.length))))


@dataclass
class PackedBox:
    box_type: BoxType
    items: list[Item] = field(default_factory=list)

    @property
    def total_weight(self) -> float:
        return sum(i.weight for i in self.items)


class UnpackableItemError(ValueError):
    # inheriting from native ValueError because the build own customized error

    def __init__(self, item_ids: list[int]):
        self.item_ids = item_ids
        super().__init__(f"Items do not fit in any available box: {item_ids}")


def _fits_alone(item: Item, box: BoxType) -> bool:
    if item.weight > box.max_weight:
        return False
    return any(
        w <= box.width and h <= box.height and l <= box.length
        for w, h, l in item.orientations
    )


class _OpenBox:
    # A box being filled. Tracks placed cuboids and candidate corner points

    def __init__(self, box_type: BoxType):
        self.box_type = box_type
        self.items: list[Item] = []
        self.weight = 0.0
        self.packed_volume = 0.0
        self._placed: list[tuple[float, float, float, float, float, float]] = []
        self._points: list[tuple[float, float, float]] = [(0.0, 0.0, 0.0)]

    def _collides(self, x, y, z, w, h, l) -> bool:
        # Checking collision is happening or not while packing by measuring alsong x,y, z axis of catloguw boxes

        for px, py, pz, pw, ph, pl in self._placed:
            if (
                x < px + pw and x + w > px
                and y < py + ph and y + h > py 
                and z < pz + pl and z + l > pz
            ):
                return True
        return False

    def try_add(self, item: Item) -> bool:
        bt = self.box_type
        if self.weight + item.weight > bt.max_weight:
            return False
        
        # Lowest/back/left corner first keeps the packing compact.
        for x, y, z in sorted(self._points, key=lambda p: (p[1], p[2], p[0])):
            for w, h, l in item.orientations:
                if (
                    x + w <= bt.width
                    and y + h <= bt.height
                    and z + l <= bt.length
                    and not self._collides(x, y, z, w, h, l)
                ):
                    self._placed.append((x, y, z, w, h, l))
                    self._points.remove((x, y, z))
                    self._points += [(x + w, y, z), (x, y + h, z), (x, y, z + l)]
                    self.items.append(item)
                    self.weight += item.weight
                    self.packed_volume += item.volume
                    return True
        return False


def pack(items: list[Item], catalogue: list[BoxType]) -> list[PackedBox]:
    # Pack all items & return the boxes used !
    if not catalogue:
        raise ValueError("Box catalogue is empty")

    unpackable = [i.id for i in items if not any(_fits_alone(i, b) for b in catalogue)]
    if unpackable:
        raise UnpackableItemError(unpackable)

    remaining = sorted(items, key=lambda i: (-i.volume, -i.weight, i.id))
    result: list[PackedBox] = []

    while remaining:
        best: _OpenBox | None = None
        for bt in catalogue:
            candidate = _OpenBox(bt)
            for item in remaining:
                candidate.try_add(item)
            # it is like the code picks which candidate has most volume, if volumes are equal then
            # the code takes the smaller volume e,g -bt.volume is the parent box volume and -best.box_type.volume from box we are packing so always box packed volume will win
            if best is None or (round(candidate.packed_volume, 9), -bt.volume) > (round(best.packed_volume, 9), -best.box_type.volume):
                best = candidate
        # Every item fits some box alone, so the best candidate packs.
        # it is to test all the available containers and check if atleast one is fit in givens boxes if not something is wrong
        assert best is not None and best.items  
        packed_ids = {i.id for i in best.items}
        remaining = [i for i in remaining if i.id not in packed_ids]
        result.append(PackedBox(best.box_type, best.items))

    return result
