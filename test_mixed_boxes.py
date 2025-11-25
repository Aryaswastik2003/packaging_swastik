from types import SimpleNamespace
from src.optimizer import calculate_mixed_boxes_per_truck

# Create dummy Box and Truck objects
box = SimpleNamespace(dims=(100, 80, 50))     # (L,W,H)
truck = SimpleNamespace(dims=(500, 240, 200)) # (L,W,H)

result = calculate_mixed_boxes_per_truck(box, truck)
print("Total boxes:", result)
