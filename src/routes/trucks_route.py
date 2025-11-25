import logging
from zoneinfo import available_timezones

from flask import Blueprint, request, jsonify

from src.models.price_model import get_truck_prices_by_route
from src.models.trucks import trucks_list, get_trucks_list_json

logger = logging.getLogger(__name__)
trucks_route = Blueprint('trucks', __name__)

class GetTruckList:
    truck_fields_requires: list


@trucks_route.route('/truck_list', methods=['POST'])
def get_all_trucks():
    try:
        data = request.get_json() or {}
        fields = data.get('truck_fields_requires', [])
        trucks = get_trucks_list_json(fields)
        return jsonify({'success': True, 'data': trucks}), 200
    except Exception as e:
        logger.exception("Error fetching trucks")
        return jsonify({'success': False, 'message': str(e)}), 500



@trucks_route.route('/truck_list_buy_route', methods=['POST'])
def get_truck_list_buy_route():
    try:
        data = request.get_json() or {}
        fields = data.get('truck_fields_requires', [])
        source = data.get('source')
        destination = data.get('destination')
        if source is None or destination is None:
            return jsonify({'success': False, 'message': 'Source and Destination are required'}), 400
        routes = get_truck_prices_by_route(source, destination)
        valid_trucks = []
        trucks = get_trucks_list_json(fields)
        for truck in trucks:
            for route in routes:
                if float(truck["container_length"]) == float(route.size_in_feet):  # 2 feet tolerance
                    if truck["weight_capacity_tonne"] >= route.weight_in_tonne:
                        valid_trucks.append(truck)

        return jsonify({'success': True, 'data': valid_trucks}), 200
    except Exception as e:
        logger.exception("Error fetching trucks")
        return jsonify({'success': False, 'message': str(e)}), 500