# ============================================================================
# FILE: src/routes/visualization_route.py
# Updated to work with your existing Truck model
# ============================================================================

from flask import Blueprint, request, jsonify
from src.models.box import box_list
from src.models.trucks import (
    truck_list_for_visualization, 
    get_truck_for_visualization,
    TruckForVisualization
)
from src.optimizer import calculate_box_3d_coordinates
from src.utils.utils import make_serializable

visualization_bp = Blueprint('visualization', __name__)


@visualization_bp.route('/api/truck-visualization', methods=['POST'])
def get_truck_visualization():
    """
    Generate 3D coordinates for truck loading visualization
    
    Request Body:
    {
        "box_type": "Foldable Crate",
        "box_dimensions": [600, 400, 235],  # [L, W, H] in mm
        "box_weight": 7.5,  # in kg
        "truck_name": "Tata Prima 4938.S"  # OR truck_dimensions
    }
    
    Response:
    {
        "success": true,
        "data": {
            "box_dimensions": {...},
            "truck_dimensions": {...},
            "base_layer": [...],
            "total_layers": 7,
            "boxes_per_layer": 77,
            "total_boxes": 539,
            "utilization": {...}
        }
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body is required'
            }), 400
        
        # Get box
        box = None
        if 'box_dimensions' in data and data['box_dimensions']:
            # Find box by dimensions
            box_dims = tuple(data['box_dimensions'])
            for b in box_list():
                if b.dims == box_dims:
                    box = b
                    break
        elif 'box_type' in data:
            # Find first box of this type
            for b in box_list():
                if b.box_type == data['box_type']:
                    box = b
                    break
        
        if not box:
            return jsonify({
                'success': False,
                'error': 'Box not found. Provide valid box_dimensions or box_type'
            }), 404
        
        # Get truck - Updated for your model
        truck = None
        
        # Option 1: By truck name (your model uses names like "Tata Prima 4938.S")
        if 'truck_name' in data and data['truck_name']:
            truck = get_truck_for_visualization(data['truck_name'])
        
        # Option 2: By custom dimensions (for testing)
        elif 'truck_dimensions' in data and data['truck_dimensions']:
            truck_dims = tuple(data['truck_dimensions'])
            payload = data.get('truck_payload', 10000)
            
            # Create temporary visualization truck
            truck = TruckForVisualization(
                name=data.get('truck_name', 'Custom Truck'),
                dims=truck_dims,
                payload_kg=payload,
                truck_type='Custom'
            )
        
        # Option 3: Legacy 'truck_type' parameter (map to truck names)
        elif 'truck_type' in data:
            # Try to find by name
            truck = get_truck_for_visualization(data['truck_type'])
            
            # If not found, try common mappings
            if not truck:
                truck_name_map = {
                    '9T Truck': 'Eicher Pro 6049',  # Adjust to your actual truck names
                    '16T Truck': 'BharatBenz 1617R',
                    '22T Truck': 'Ashok Leyland 3118',
                    'Tata Ace': 'Mahindra Bolero Pickup'
                }
                mapped_name = truck_name_map.get(data['truck_type'])
                if mapped_name:
                    truck = get_truck_for_visualization(mapped_name)
        
        if not truck:
            # Get available trucks for error message
            available_trucks = [t.name for t in truck_list_for_visualization()]
            return jsonify({
                'success': False,
                'error': f'Truck not found. Available trucks: {", ".join(available_trucks[:5])}...',
                'available_trucks': available_trucks
            }), 404
        
        # Calculate coordinates
        coords_data = calculate_box_3d_coordinates(box, truck=truck)
        
        # Calculate weight utilization
        box_weight = data.get('box_weight', 0)
        if box_weight > 0 and 'total_boxes' in coords_data:
            total_weight = coords_data['total_boxes'] * box_weight
            weight_util = (total_weight / truck.payload_kg) * 100
            
            coords_data['utilization'] = {
                'volume_percent': coords_data.get('volume_utilization_percent', 0),
                'weight_percent': round(weight_util, 2),
                'total_weight_kg': round(total_weight, 2),
                'truck_payload_kg': truck.payload_kg
            }
        
        # Add truck info to response
        coords_data['truck_info'] = {
            'name': truck.name,
            'type': truck.truck_type,
            'payload_kg': truck.payload_kg
        }
        
        # Make serializable
        response_data = make_serializable(coords_data)
        
        return jsonify({
            'success': True,
            'data': response_data
        }), 200
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@visualization_bp.route('/api/box-coordinates', methods=['POST'])
def get_box_coordinates():
    """
    Get 3D coordinates for a specific box (without truck)
    
    Request Body:
    {
        "box_type": "Foldable Crate",
        "box_dimensions": [600, 400, 235]
    }
    """
    try:
        data = request.get_json()
        
        # Find box
        box = None
        if 'box_dimensions' in data:
            box_dims = tuple(data['box_dimensions'])
            for b in box_list():
                if b.dims == box_dims:
                    box = b
                    break
        elif 'box_type' in data:
            for b in box_list():
                if b.box_type == data['box_type']:
                    box = b
                    break
        
        if not box:
            return jsonify({
                'success': False,
                'error': 'Box not found'
            }), 404
        
        coords_data = calculate_box_3d_coordinates(box)
        
        return jsonify({
            'success': True,
            'data': make_serializable(coords_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@visualization_bp.route('/api/available-trucks', methods=['GET'])
def get_available_trucks():
    """
    Get list of all available trucks for visualization
    
    Response:
    {
        "success": true,
        "trucks": [
            {
                "name": "Tata Prima 4938.S",
                "dimensions_mm": [6100, 2500, 2800],
                "payload_kg": 49000,
                "category": "HCV"
            },
            ...
        ]
    }
    """
    try:
        from src.models.trucks import trucks_list as get_main_trucks
        
        main_trucks = get_main_trucks()
        trucks_info = []
        
        for truck in main_trucks:
            trucks_info.append({
                'name': truck.name,
                'dimensions_mm': [
                    int(truck.container_length * 1000),
                    int(truck.container_width * 1000),
                    int(truck.container_height * 1000)
                ],
                'payload_kg': truck.weight_capacity_tonne * 1000,
                'category': truck.category.value,
                'fuel_type': truck.fuel_type.name
            })
        
        return jsonify({
            'success': True,
            'trucks': trucks_info,
            'total': len(trucks_info)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500