from dataclasses import dataclass
from typing import Tuple


@dataclass
class Insert:
    type: str
    gsm_or_thickness: str
    thickness: float
    weight_kg: float
    cost_per_kg: float
    note: str
    units_per_insert: int
    matrix: Tuple[int, int]
    cell_dims: Tuple[float, float, float]
    outer_dims: Tuple[float, float, float]
    part_orientation: Tuple[int, int, int]
    volume_efficiency: float
    standing_category: str
    insert_weight_per_layer: float = 0.0
    insert_volume_per_layer: float = 0.0

    def get_total_cost(self) -> float:
        return self.weight_kg * self.cost_per_kg