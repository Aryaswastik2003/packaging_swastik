import logging
from flask import Blueprint, request, jsonify
from datetime import datetime

from src.models.location_model import locations_list
from src.models.price_model import get_truck_prices_by_source
from src.services.mongo import mongo_db

logger = logging.getLogger(__name__)
location_route = Blueprint('location', __name__)


@location_route.route('/location_list', methods=['GET'])
def get_locations():
    try:
        locations = locations_list()
        return jsonify({
            'success': True,
            'data': locations
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@location_route.route('/destination_list', methods=['GET', 'POST'])
def get_destination_list():
    try:
        data = request.json
        source = data.get('source')
        if source is None:
            return jsonify({'success': False, 'message': 'Source is required'}), 400
        locations = locations_list()
        prices = get_truck_prices_by_source(source)
        available_destinations = []
        for price in prices:
            available_destinations.append(price.destination)
        valid_destinations = []
        for location in locations:
            if location.location in available_destinations:
                valid_destinations.append(location)
        return jsonify({
            'success': True,
            'data': list(set(valid_destinations))
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500