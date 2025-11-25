from flask import Blueprint, request, jsonify

from src.configs.config import ORIENTATIONS
from src.optimizer import recommend_boxes, recommend_boxes_for_ui
from src.optimizer import enhance_recommendation_with_3d_coords
from src.optimizer import enhance_recommendation_with_3d_coords
from src.models.trucks import get_truck_for_visualization
from src.visualizations import (
    generate_matrix_visualization_html,
    generate_truck_visualization_html,
    generate_3d_visualization_html
)

optimize_bp = Blueprint('optimize', __name__)

@optimize_bp.route('/optimize', methods=['POST'])
def optimize():
    try:
        data = request.json
        print("Received data:", data)

        part_length = int(data['part_length'])
        part_width = int(data['part_width'])
        part_height = int(data['part_height'])
        part_weight = float(data['part_weight'])
        fragility = data['fragility']
        stacking_allowed = data.get('stacking_allowed', True)
        orientation_restriction = data.get('orientation_restriction', 'None')
        if orientation_restriction in ORIENTATIONS:
            orientation_restriction = [orientation_restriction]
        annual_parts = int(data['annual_parts'])

        forklift_available = data.get('forklift_available', False)
        forklift_capacity = float(data['forklift_capacity']) if forklift_available and data.get('forklift_capacity') else None
        forklift_dim = None
        if forklift_available and data.get('forklift_length'):
            forklift_dim = (
                int(data['forklift_length']),
                int(data['forklift_width']),
                int(data['forklift_height'])
            )

        source = data.get('source', '')
        destination = data.get('destination', '')
        route_percentages = {}
        if data.get('highway'):
            route_percentages['Highway'] = float(data.get('highway_pct', 0))
        if data.get('semi_urban'):
            route_percentages['Semi-Urban'] = float(data.get('semi_urban_pct', 0))
        if data.get('village'):
            route_percentages['Village'] = float(data.get('village_pct', 0))

        part_dim = (part_length, part_width, part_height)
        result = recommend_boxes_for_ui(
            part_dim, part_weight, stacking_allowed, fragility,
            forklift_available, forklift_capacity, forklift_dim,
            annual_parts, orientation_restriction
        )

        if 'system_recommendation' not in result:
            return jsonify({'success': False, 'error': 'No suitable packaging found', 'rejection_log': result.get('rejection_log', {})})
        
        truck = None
        if data.get('truck_name'):
            from src.models.trucks import truck_list
            for t in truck_list():
                if t.truck_type == data['truck_name']:
                    truck = t
                    break

        elif data.get('truck_type'):
            # Map old truck types to your truck names
            truck_name_map = {
                '9T Truck': 'Eicher Pro 6049',
                '16T Truck': 'BharatBenz 1617R',
                '22T Truck': 'Ashok Leyland 3118',
                'Tata Ace': 'Mahindra Bolero Pickup',
                'HCV': 'Tata Prima 4938.S'
            }   
            mapped_name = truck_name_map.get(data['truck_type'], data['truck_type'])
            truck = get_truck_for_visualization(mapped_name)     
        if truck:                                                                                                                                                                                                                               
            result = enhance_recommendation_with_3d_coords(result, truck=truck)

          
        system_rec = result['system_recommendation']
        box_details = system_rec['box_details']
        insert_details = system_rec['insert_details']
        separator_details = system_rec['separator_details']
        cost_breakdown = system_rec['cost_breakdown']

        matrix_viz_html = generate_matrix_visualization_html(
            insert_details['part_orientation'],
            insert_details['cell_dims'],
            insert_details['matrix'][0],
            insert_details['matrix'][1],
            insert_details,
            box_details
        )

        viz_3d_html = generate_3d_visualization_html(
            insert_details['part_orientation'],
            insert_details['cell_dims'],
            insert_details['matrix'][0],
            insert_details['matrix'][1],
            insert_details,
            box_details
        )

        # truck_recommendations = []
        # truck_viz_html = None
        # if source and destination and route_percentages:
        #     truck_recommendations = optimize_truck_loading(system_rec, source, destination, route_percentages)
        #     if truck_recommendations:
        #         truck_viz_html = generate_truck_visualization_html(truck_recommendations[0], box_details)

        return jsonify({
            'success': True,
            'box_details': box_details,
            'insert_details': insert_details,
            'separator_details': separator_details,
            'cost_breakdown': cost_breakdown,
            'alternative_options': result.get('alternative_options', [])[:4],
            'visualization_3d': system_rec.get('visualization_3d', {}),  # ADD THIS
            'matrix_viz_html': matrix_viz_html,
            'viz_3d_html': viz_3d_html,
            'truck_recommendations': [],
            'truck_viz_html': "",
            'inputs': {'part_weight': part_weight},
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500
