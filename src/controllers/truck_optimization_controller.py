import logging
import math
from typing import List, Dict, Any, Tuple
from datetime import datetime

from src.models.fuel_model import fuels_list
from src.models.price_model import truck_prices_list
from src.models.trucks import trucks_list, Truck
from src.models.box import Box
from src.utils.utils import make_serializable

logger = logging.getLogger(__name__)


def calculate_truck_emission(payload_kg: float, distance_km: float, emission_factor: float) -> float:
    """Calculate total CO2 emission: payload * distance * emission_factor"""
    return (payload_kg * distance_km * emission_factor) / 1000  # Convert to tCO2e


def fit_boxes_in_truck(box_dims: Tuple[int, int, int],
                       truck_container: Tuple[float, float, float],
                       box_weight_kg: float,
                       truck_weight_capacity_kg: float,
                       allow_partial_top: bool = True) -> Dict[str, Any]:
    """
    Fit boxes in truck container with constraint checking after each box addition
    Only considers height stacking with 0° and 90° rotations

    Args:
        box_dims: (length, width, height) in mm
        truck_container: (length, width, height) in meters
        box_weight_kg: Weight of one box in kg
        truck_weight_capacity_kg: Maximum weight capacity of truck in kg
        allow_partial_top: Always True for truck optimization

    Returns:
        Dictionary with fitting details
    """
    # Convert truck dimensions from meters to mm
    truck_L_mm = truck_container[0] * 304.8  # 1 foot = 304.8 mm
    truck_W_mm = truck_container[1] * 304.8
    truck_H_mm = truck_container[2] * 304.8

    # Calculate truck volume in mm³
    truck_volume_mm3 = truck_L_mm * truck_W_mm * truck_H_mm

    box_L, box_W, box_H = box_dims
    box_volume_mm3 = box_L * box_W * box_H

    best_fit = {
        "boxes_per_layer": 0,
        "layers": 0,
        "total_boxes": 0,
        "rotation": "0°",
        "layout": (0, 0, 0),  # (cols, rows, layers)
        "constraint_hit": None,  # Track which constraint was hit first
        "truck_volume_mm3": truck_volume_mm3
    }

    # Try both orientations: 0° and 90°
    orientations = [
        ("0°", box_L, box_W),
        ("90°", box_W, box_L)
    ]

    for rotation, length, width in orientations:
        # Check if box fits in truck floor dimensions
        if length > truck_L_mm or width > truck_W_mm or box_H > truck_H_mm:
            continue

        # Calculate how many boxes fit per layer (floor arrangement)
        cols = int(truck_L_mm // length)
        rows = int(truck_W_mm // width)
        boxes_per_layer = cols * rows

        if boxes_per_layer == 0:
            continue

        # Calculate maximum possible layers based on height
        max_layers_by_height = int(truck_H_mm // box_H)

        if max_layers_by_height == 0:
            continue

        # Now add boxes layer by layer and check constraints
        total_boxes = 0
        actual_layers = 0
        constraint_hit = None

        # First, add full layers
        for layer in range(1, max_layers_by_height + 1):
            boxes_in_this_config = boxes_per_layer * layer

            # Check weight constraint
            total_weight = boxes_in_this_config * box_weight_kg
            if total_weight > truck_weight_capacity_kg:
                # Weight exceeded - go back to previous layer and add partial
                if layer == 1:
                    # Even first layer exceeds weight - add boxes one by one
                    total_boxes = 0
                    actual_layers = 1
                else:
                    # Use previous full layer
                    total_boxes = boxes_per_layer * (layer - 1)
                    actual_layers = layer - 1

                constraint_hit = "weight"
                break

            # Check volume constraint
            total_volume = boxes_in_this_config * box_volume_mm3
            if total_volume > truck_volume_mm3:
                # Volume exceeded - use previous layer
                if layer == 1:
                    total_boxes = 0
                    actual_layers = 1
                else:
                    total_boxes = boxes_per_layer * (layer - 1)
                    actual_layers = layer - 1

                constraint_hit = "volume"
                break

            # Check height constraint
            current_height = layer * box_H
            if current_height > truck_H_mm:
                # This shouldn't happen as we pre-calculated max_layers_by_height
                constraint_hit = "height"
                break

            # All constraints satisfied for this full layer
            total_boxes = boxes_in_this_config
            actual_layers = layer

        # Now try to add boxes one-by-one in partial top layer if allowed
        if allow_partial_top and constraint_hit in [None, "height"]:
            # Check if we have room for more boxes (height-wise)
            remaining_height = truck_H_mm - (actual_layers * box_H)

            if remaining_height >= box_H:
                # We can fit another full layer
                for extra_box in range(1, boxes_per_layer + 1):
                    boxes_to_test = total_boxes + extra_box

                    # Check weight constraint for each additional box
                    total_weight = boxes_to_test * box_weight_kg
                    if total_weight > truck_weight_capacity_kg:
                        # Can't add this box - stop
                        constraint_hit = "weight"
                        break

                    # Check volume constraint
                    total_volume = boxes_to_test * box_volume_mm3
                    if total_volume > truck_volume_mm3:
                        # Can't add this box - stop
                        constraint_hit = "volume"
                        break

                    # Box fits - add it
                    total_boxes = boxes_to_test
                    actual_layers = math.ceil(total_boxes / boxes_per_layer) if boxes_per_layer > 0 else 0

                # If we added a full extra layer, mark as height constraint satisfied
                if total_boxes == boxes_per_layer * (actual_layers):
                    constraint_hit = "height" if constraint_hit is None else constraint_hit

        # Handle case where even partial top layer is adding boxes within weight limit
        elif allow_partial_top and constraint_hit == "weight":
            # We stopped because weight was exceeded - add boxes one by one to partial layer
            max_boxes_by_weight = int(truck_weight_capacity_kg / box_weight_kg)

            if max_boxes_by_weight > total_boxes:
                # We can add more boxes in partial layer
                for extra_box in range(1, boxes_per_layer + 1):
                    boxes_to_test = total_boxes + extra_box

                    if boxes_to_test > max_boxes_by_weight:
                        # Can't add more boxes
                        break

                    # Check if height allows (partial layer should be within height already)
                    test_layers = math.ceil(boxes_to_test / boxes_per_layer) if boxes_per_layer > 0 else 0
                    if test_layers * box_H > truck_H_mm:
                        constraint_hit = "height"
                        break

                    # Box fits - add it
                    total_boxes = boxes_to_test
                    actual_layers = test_layers

        # Keep the best fit (max boxes)
        if total_boxes > best_fit["total_boxes"]:
            best_fit = {
                "boxes_per_layer": boxes_per_layer,
                "layers": actual_layers,
                "total_boxes": total_boxes,
                "rotation": rotation,
                "layout": (cols, rows, actual_layers),
                "constraint_hit": constraint_hit,
                "truck_volume_mm3": truck_volume_mm3
            }

    return best_fit


def optimize_truck_load(
        box: Box,
        parts_per_box: int,
        box_weight_kg: float,
        source: str,
        destination: str,
        required_parts_per_shipment: int,
        current_truck_name: str = None,
        packaging_cost_breakdown: dict = {},
        current_logistic_details: dict = {},
) -> Dict[str, Any]:
    """
    Main function to optimize truck loading

    Args:
        box: Selected box from recommendation
        parts_per_box: Number of parts per box
        box_weight_kg: Total weight of one filled box
        source: Source city
        destination: Destination city
        required_parts_per_shipment: Total parts needed per shipment
        current_truck_name: Name of current truck being used

    Returns:
        Dictionary with all truck recommendations
    """
    try:
        # Calculate required boxes
        required_boxes = math.ceil(required_parts_per_shipment / parts_per_box)
        shipment_details = current_logistic_details.get("shipmentDetails", {})
        route_distance=None
        oem_duration = shipment_details.get("currentNumberOfShipments", {}).get('unit', None)

        # Get available routes and trucks
        available_routes = truck_prices_list()
        available_trucks = trucks_list()

        # Filter routes by source and destination
        route_prices = [
            r for r in available_routes
            if r.source.upper() == source.upper() and
               r.destination.upper() == destination.upper()
        ]

        if not route_prices:
            return {
                "success": False,
                "error": f"No routes found from {source} to {destination}"
            }

        # Get unique truck sizes from routes
        available_truck_sizes = {}
        for route in route_prices:
            size_key = route.size_in_feet
            if size_key not in available_truck_sizes:
                available_truck_sizes[size_key] = route

        # Filter trucks based on route availability
        viable_trucks = []
        for truck in available_trucks:
            # Convert truck container_length from meters to feet
            truck_length_feet = truck.container_length

            # Find matching route price
            matching_route = None
            for route in route_prices:
                # Check if truck length matches route size (with tolerance)
                if float(truck_length_feet) == float(route.size_in_feet) :  # 2 feet tolerance
                    # Check weight capacity
                    if truck.weight_capacity_tonne >= route.weight_in_tonne:
                        if truck.fuel_type == route.fuel_type:
                            matching_route = route
                            break

            if matching_route:
                viable_trucks.append({
                    "truck": truck,
                    "route": matching_route
                })

        if not viable_trucks:
            return {
                "success": False,
                "error": "No viable trucks found for this route and weight requirements"
            }

        # Calculate optimization for each truck
        truck_options = []

        for item in viable_trucks:
            truck = item["truck"]
            route = item["route"]

            # Fit boxes in truck
            fit_result = fit_boxes_in_truck(
                box_dims=box.dims,
                truck_container=(truck.container_length, truck.container_width, truck.container_height),
                box_weight_kg=box_weight_kg,
                truck_weight_capacity_kg=truck.weight_capacity_tonne * 1000,  # Convert tonne to kg
                allow_partial_top=True
            )

            if fit_result["total_boxes"] == 0:
                continue

            boxes_per_truck = fit_result["total_boxes"]

            # Calculate shipments needed
            shipments_needed = math.ceil(required_boxes / boxes_per_truck)

            # Calculate payload (already validated in fit_result)
            payload_per_truck = boxes_per_truck * box_weight_kg

            # Calculate costs
            cost_per_shipment = route.price
            total_shipment_cost = cost_per_shipment * shipments_needed
            route_distance=route.distance_km

            # Calculate emissions
            emission_factor = truck.emission_factor.get("ef_CO2", 0.3)
            emission_per_shipment = calculate_truck_emission(
                payload_per_truck,
                route.distance_km,
                emission_factor
            )
            total_emissions = emission_per_shipment * shipments_needed

            # Calculate per part metrics
            total_parts_shipped = boxes_per_truck * parts_per_box * shipments_needed
            cost_per_part_shipment = total_shipment_cost / total_parts_shipped if total_parts_shipped > 0 else 0
            emission_per_part = total_emissions / total_parts_shipped if total_parts_shipped > 0 else 0

            # Space utilization
            truck_volume = fit_result["truck_volume_mm3"]
            box_volume = box.dims[0] * box.dims[1] * box.dims[2]
            used_volume = box_volume * boxes_per_truck
            space_utilization = (used_volume / truck_volume) * 100 if truck_volume > 0 else 0

            per_shipment_packaging_cost = boxes_per_truck * packaging_cost_breakdown.get("total_cost_per_box", 0)
            cost_per_part_packaging = (per_shipment_packaging_cost) / total_parts_shipped

            cost_per_part = cost_per_part_shipment + cost_per_part_packaging

            truck_option = {
                "truck_name": truck.name,
                "truck_category": truck.category.value,
                "fuel_type": truck.fuel_type.name,
                "is_current_truck": truck.name == current_truck_name,
                "truck_dimensions": {
                    "length": {"value": truck.container_length * 304.8, "unit": "mm"},
                    "width": {"value": truck.container_width * 304.8, "unit": "mm"},
                    "height": {"value": truck.container_height * 304.8, "unit": "mm"}
                },
                "weight_capacity": {"value": truck.weight_capacity_tonne, "unit": "tonne"},
                "fitting_details": {
                    "boxes_per_shipment": boxes_per_truck,
                    "boxes_per_layer": fit_result["boxes_per_layer"],
                    "layers": fit_result["layers"],
                    "rotation": fit_result["rotation"],
                    "layout": fit_result["layout"],
                    "constraint_hit": fit_result.get("constraint_hit", "none")  # Which constraint limited capacity
                },
                "shipment_metrics": {
                    "shipments_needed": shipments_needed,
                    "parts_per_shipment": boxes_per_truck * parts_per_box,
                    "total_parts_shipped": total_parts_shipped
                },
                "cost_metrics": {
                    "cost_per_shipment": {"value": round(cost_per_shipment, 2), "currency": "INR"},
                    "total_shipment_cost": {"value": round(total_shipment_cost, 2), "currency": "INR"},
                    "cost_per_part_shipment": {"value": round(cost_per_part_shipment, 2), "currency": "INR"},
                    "cost_per_part_packaging": {"value": round(cost_per_part_packaging, 2), "currency": "INR"},
                    "cost_per_part": {"value": round(cost_per_part, 2), "currency": "INR"},
                    "per_shipment_packaging_cost": {"value": round(per_shipment_packaging_cost, 2), "currency": "INR"}
                },
                "emission_metrics": {
                    "emission_per_shipment": {"value": round(emission_per_shipment, 3), "unit": "tCO2e"},
                    "total_emissions": {"value": round(total_emissions, 3), "unit": "tCO2e"},
                    "emission_per_part": {"value": round(emission_per_part, 6), "unit": "tCO2e"},
                },
                "efficiency_metrics": {
                    "space_utilization": {"value": round(space_utilization, 2), "unit": "%"},
                    "weight_utilization": {
                        "value": round((payload_per_truck / (truck.weight_capacity_tonne * 1000)) * 100, 2),
                        "unit": "%"}
                },
                "route_details": {
                    "distance": {"value": route.distance_km, "unit": "km"},
                    "source": source,
                    "destination": destination
                },
                "truck_type": {truck.category.name: truck.category.value},
                # Store raw values for sorting
                "_raw_cost": total_shipment_cost,
                "_raw_emission": total_emissions,
                "_raw_cost_per_part": cost_per_part,
                "_raw_emission_per_part": emission_per_part,
                "_raw_space_util": space_utilization
            }

            truck_options.append(truck_option)

        if not truck_options:
            return {
                "success": False,
                "error": "No trucks can accommodate the box dimensions or weight"
            }

        # Sort and categorize trucks
        all_trucks_by_cost = sorted(truck_options, key=lambda x: x["_raw_cost"])
        for truck in all_trucks_by_cost:
            details = {
                "truck_name": truck["truck_name"],
                "space_utilization": truck["efficiency_metrics"]["space_utilization"]["value"],
                "boxes_per_shipment": truck["fitting_details"]["boxes_per_shipment"],
                "parts_per_shipment": truck["shipment_metrics"]["parts_per_shipment"],
                "cost_per_part": truck["cost_metrics"]["cost_per_part"]["value"],
                "shipment_cost": truck["cost_metrics"]["total_shipment_cost"]["value"],
                "total_emissions": truck["emission_metrics"]["total_emissions"]["value"],
                "is_fitsol_recommended": None,
                "is_current_truck": None,
                "is_most_sustainable": None,
                "is_cost_effective": None,
                "shipments_needed": truck["shipment_metrics"]["shipments_needed"],
                "cost_per_part_shipment": truck["cost_metrics"]["cost_per_part_shipment"]["value"],
                "cost_per_part_packaging": truck["cost_metrics"]["cost_per_part_packaging"]["value"],
                "per_shipment_packaging_cost": truck["cost_metrics"]["per_shipment_packaging_cost"]["value"],
                "total_shipment_cost": truck["cost_metrics"]["total_shipment_cost"]["value"],
                "truck_type": truck["truck_type"],

            }
            truck["details"] =  details
        truck=None

        # Best on cost (Fitsol recommended)
        best_cost = all_trucks_by_cost[0]

        # Best sustainable (lowest emissions)
        best_sustainable = min(truck_options, key=lambda x: x["_raw_emission"])

        # Balanced (normalize cost and emission, find best combined score)
        if len(truck_options) > 1:
            max_cost = max(t["_raw_cost"] for t in truck_options)
            min_cost = min(t["_raw_cost"] for t in truck_options)
            max_emission = max(t["_raw_emission"] for t in truck_options)
            min_emission = min(t["_raw_emission"] for t in truck_options)

            cost_range = max_cost - min_cost if max_cost != min_cost else 1
            emission_range = max_emission - min_emission if max_emission != min_emission else 1

            for truck in truck_options:
                cost_norm = (truck["_raw_cost"] - min_cost) / cost_range
                emission_norm = (truck["_raw_emission"] - min_emission) / emission_range
                truck["_balanced_score"] = (cost_norm + emission_norm) / 2

            best_balanced = min(truck_options, key=lambda x: x["_balanced_score"])
        else:
            best_balanced = truck_options[0]

        # Current truck
        current_truck_option = None
        if current_truck_name:
            for truck in truck_options:
                if truck["is_current_truck"]:
                    current_truck_option = truck
                    break

        # Clean up raw sorting fields from final output
        for truck in [best_cost, best_sustainable, best_balanced]:
            for key in ["_raw_cost", "_raw_emission", "_raw_cost_per_part",
                        "_raw_emission_per_part", "_raw_space_util", "_balanced_score"]:
                truck.pop(key, None)

        for truck in all_trucks_by_cost:
            for key in ["_raw_cost", "_raw_emission", "_raw_cost_per_part",
                        "_raw_emission_per_part", "_raw_space_util", "_balanced_score"]:
                truck.pop(key, None)

        if current_truck_option:
            for key in ["_raw_cost", "_raw_emission", "_raw_cost_per_part",
                        "_raw_emission_per_part", "_raw_space_util", "_balanced_score"]:
                current_truck_option.pop(key, None)

        # Generate comparison table
        comparison_data = []
        for truck in [best_cost, current_truck_option, best_sustainable, best_balanced]:  # Top 5 trucks
            if truck is None:
                continue

            comparison_data.append({
                "truck_name": truck["truck_name"],
                "space_utilization": truck["efficiency_metrics"]["space_utilization"]["value"],
                "boxes_per_shipment": truck["fitting_details"]["boxes_per_shipment"],
                "parts_per_shipment": truck["shipment_metrics"]["parts_per_shipment"],
                "cost_per_part": truck["cost_metrics"]["cost_per_part"]["value"],
                "shipment_cost": truck["cost_metrics"]["total_shipment_cost"]["value"],
                "total_emissions": truck["emission_metrics"]["total_emissions"]["value"],
                "is_fitsol_recommended": truck["truck_name"] == best_cost["truck_name"],
                "is_current_truck": truck.get("is_current_truck", False),
                "is_most_sustainable": truck["truck_name"] == best_sustainable["truck_name"],
                "is_cost_effective": truck["truck_name"] == best_cost["truck_name"],
                "shipments_needed": truck["shipment_metrics"]["shipments_needed"],
                "cost_per_part_shipment": truck["cost_metrics"]["cost_per_part_shipment"]["value"],
                "cost_per_part_packaging": truck["cost_metrics"]["cost_per_part_packaging"]["value"],
                "per_shipment_packaging_cost": truck["cost_metrics"]["per_shipment_packaging_cost"]["value"],
                "total_shipment_cost": truck["cost_metrics"]["total_shipment_cost"]["value"],
                "truck_type": truck["truck_type"],

            })
        if current_truck_option is None:

            truck_name = current_logistic_details.get("routeDetails", {}).get('currentTruckType', None)

            required_quantity_at_OEM =shipment_details.get("requiredQuantityAtOEM", None)
            current_total_box_per_shipment = shipment_details.get("currentTotalBoxesPerShipment", {}).get('value', None)
            current_quantity_of_autoparts_per_shipment = shipment_details.get("currentQuantityOfAutopartsPerShipment", {}).get('value', None)
            current_single_shipment_cost = shipment_details.get("currentSingleShipmentCost", {}).get('value', None)
            current_no_of_shipments = shipment_details.get("currentNumberOfShipments", {}).get('value', None)
            cost_per_part = None
            per_shipment_packaging_cost=None
            cost_per_part_packaging=None
            total_shipment_cost=None
            total_emissions=None
            cost_per_part_shipment=None
            if current_total_box_per_shipment and box_weight_kg and current_no_of_shipments and route_distance:
                payload_per_truck = round(current_total_box_per_shipment * box_weight_kg, 2)
                emission_factor = float(shipment_details.get("emissionFactor", 0.3))
                emission_per_shipment = calculate_truck_emission(
                    payload_per_truck,
                    route_distance,
                    emission_factor
                )
                total_emissions = round(emission_per_shipment * current_no_of_shipments, 2)

            if current_quantity_of_autoparts_per_shipment and current_single_shipment_cost:
                cost_per_part_shipment = round(current_single_shipment_cost / current_quantity_of_autoparts_per_shipment, 2)

            if current_total_box_per_shipment :
                per_shipment_packaging_cost = round(current_total_box_per_shipment * packaging_cost_breakdown.get("total_cost_per_box", 0), 2)
                cost_per_part_packaging = round((per_shipment_packaging_cost) / current_quantity_of_autoparts_per_shipment, 2)
            if current_single_shipment_cost and per_shipment_packaging_cost:
                total_shipment_cost = round(per_shipment_packaging_cost + current_single_shipment_cost, 2)
            if cost_per_part_packaging and cost_per_part_shipment:
                cost_per_part=round(cost_per_part_shipment + cost_per_part_packaging, 2)


            current_truck_option={
                "truck_name": truck_name,
                "space_utilization": None,
                "boxes_per_shipment": current_total_box_per_shipment,
                "parts_per_shipment": current_quantity_of_autoparts_per_shipment,
                "cost_per_part": cost_per_part,
                "shipment_cost": current_single_shipment_cost,
                "total_emissions": total_emissions,
                "is_fitsol_recommended": False,
                "is_current_truck": True,
                "is_most_sustainable": False,
                "is_cost_effective": False,
                "shipments_needed": current_no_of_shipments,
                "cost_per_part_shipment": cost_per_part_shipment,
                "cost_per_part_packaging": cost_per_part_packaging,
                "per_shipment_packaging_cost": per_shipment_packaging_cost,
                "total_shipment_cost": total_shipment_cost,
                "truck_type": None

            }
            comparison_data.append(current_truck_option)


        for truck in [best_cost, best_sustainable, best_balanced]:
            comp = {
                "total_cost_per_part": {"value": None, "condition": None},
                "cost_per_part_per_shipment": {"value": None, "condition": None},
                "no_of_shipment_changes": {"value": None, "condition": None},
                "oem_duration": oem_duration
            }

            if truck.get("cost_metrics", {}).get("cost_per_part", {}).get("value", None) and current_truck_option["cost_per_part"]:
                diff = truck.get("cost_metrics", {}).get("cost_per_part", {}).get("value", None)-current_truck_option["cost_per_part"]
                comp["total_cost_per_part"]["value"] = abs(round((diff / current_truck_option["cost_per_part"])*100, 2))
                comp["total_cost_per_part"]["condition"] = "less" if diff < 0 else "greater"
            if truck.get("cost_metrics", {}).get("cost_per_part_shipment", {}).get("value", None) and current_truck_option["cost_per_part_shipment"]:
                diff = truck.get("cost_metrics", {}).get("cost_per_part_shipment", {}).get("value", None)-current_truck_option["cost_per_part_shipment"]
                comp["cost_per_part_per_shipment"]["value"] = abs(round((diff / current_truck_option["cost_per_part_shipment"])*100, 2))
                comp["cost_per_part_per_shipment"]["condition"] = "less" if diff < 0 else "greater"
            if truck.get("shipment_metrics", {}).get("shipments_needed", None) and current_truck_option["shipments_needed"]:
                diff = truck.get("shipment_metrics", {}).get("shipments_needed", None) - current_truck_option["shipments_needed"]
                comp["no_of_shipment_changes"]["value"] = abs(diff)
                comp["no_of_shipment_changes"]["condition"] = "less" if diff < 0 else "greater"
            truck["percentage_changes"] = comp

        for truck in all_trucks_by_cost:
            if truck.get("cost_metrics", {}).get("cost_per_part", {}).get("value", None) and current_truck_option[
                "cost_per_part"]:
                diff = truck.get("cost_metrics", {}).get("cost_per_part", {}).get("value", None) - current_truck_option["cost_per_part"]
                comp["total_cost_per_part"]["value"] = abs(round((diff / current_truck_option["cost_per_part"]) * 100, 2))
                comp["total_cost_per_part"]["condition"] = "less" if diff < 0 else "greater"
            if truck.get("cost_metrics", {}).get("cost_per_part_shipment", {}).get("value", None) and current_truck_option["cost_per_part_shipment"]:
                diff = truck.get("cost_metrics", {}).get("cost_per_part_shipment", {}).get("value", None) - current_truck_option["cost_per_part_shipment"]
                comp["cost_per_part_per_shipment"]["value"] = abs(round((diff / current_truck_option["cost_per_part_shipment"]) * 100, 2))
                comp["cost_per_part_per_shipment"]["condition"] = "less" if diff < 0 else "greater"
            if truck.get("shipment_metrics", {}).get("shipments_needed", None) and current_truck_option["shipments_needed"]:
                diff = truck.get("shipment_metrics", {}).get("shipments_needed", None) - current_truck_option["shipments_needed"]
                comp["no_of_shipment_changes"]["value"] = abs(diff)
                comp["no_of_shipment_changes"]["condition"] = "less" if diff < 0 else "greater"
            truck["percentage_changes"] = comp

        result = {
            "success": True,
            "truck_recommendations": {
                "fitsol_recommended": best_cost,  # Best on cost
                "most_sustainable": best_sustainable,
                "balanced": best_balanced,
                "current_truck": current_truck_option,
                "all_trucks_sorted_by_cost": all_trucks_by_cost,
                "comparison_table": comparison_data
            },
            "optimization_summary": {
                "required_boxes_per_shipment": required_boxes,
                "required_parts_per_shipment": required_parts_per_shipment,
                "route": f"{source} to {destination}",
                "box_used": {
                    "type": box.box_type,
                    "dimensions": box.dims,
                    "weight_per_box": {"value": round(box_weight_kg, 2), "unit": "kg"}
                }
            },
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

        return result

    except Exception as e:
        logger.error(f"Error in truck optimization: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": f"Truck optimization error: {str(e)}"
        }