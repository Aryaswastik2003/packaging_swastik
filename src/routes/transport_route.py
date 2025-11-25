import uuid
import logging
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from src.models.fuel_model import fuels_list, Fuel, FuelUnit
from src.models.location_model import locations_list, Location
from src.models.price_model import truck_prices_list, TruckPrice
from src.models.trucks import trucks_list, Truck, TruckCategory
from src.services.mongo import mongo_db
from datetime import datetime
from src.controllers.truck_optimization_controller import optimize_truck_load
from src.models.box import create_box_from_dict

logger = logging.getLogger(__name__)
transport_route = Blueprint('transport', __name__)


# ===================== FUEL ROUTES =====================
@transport_route.route('/fuels', methods=['GET'])
def fuels():
    page = request.args.get('page', 1, type=int)
    per_page = 20

    all_fuels = fuels_list()
    total = len(all_fuels)

    start = (page - 1) * per_page
    end = start + per_page
    fuels_paginated = all_fuels[start:end]

    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/fuels.html',
                           fuels=fuels_paginated,
                           page=page,
                           total_pages=total_pages)


@transport_route.route('/fuels/create', methods=['GET', 'POST'])
def create_fuel():
    if request.method == 'POST':
        try:
            fuel_data = {
                'name': request.form.get('name'),
                'unit': request.form.get('unit'),
                'cost_per_unit': float(request.form.get('cost_per_unit')),
                'region': request.form.get('region'),
                'status': request.form.get('status', 'active')  # Add this line
            }

            # Insert into database
            mongo_db.insert_fuel(fuel_data)
            flash('Fuel created successfully!', 'success')
            return redirect(url_for('transport.fuels'))

        except Exception as e:
            flash(f'Error creating fuel: {str(e)}', 'error')

    return render_template('admin/fuel_form.html', fuel=None, fuel_units=FuelUnit)


@transport_route.route('/fuels/edit/<fuel_name>', methods=['GET', 'POST'])
def edit_fuel(fuel_name):
    # Get fuel by name
    fuel = None
    for f in fuels_list():
        if f.name == fuel_name:
            fuel = f
            break

    if not fuel:
        flash('Fuel not found!', 'error')
        return redirect(url_for('transport.fuels'))

    if request.method == 'POST':
        try:
            fuel_data = {
                'name': fuel_name,
                'unit': request.form.get('unit'),
                'cost_per_unit': float(request.form.get('cost_per_unit')),
                'region': request.form.get('region'),
                'status': request.form.get('status', 'active')  # Add this line
            }

            # Update in database
            mongo_db.update_fuel(fuel_name, fuel_data)
            flash('Fuel updated successfully!', 'success')
            return redirect(url_for('transport.fuels'))

        except Exception as e:
            flash(f'Error updating fuel: {str(e)}', 'error')

    return render_template('admin/fuel_form.html', fuel=fuel, fuel_units=FuelUnit)


# ===================== LOCATION ROUTES =====================
@transport_route.route('/locations', methods=['GET'])
def locations():
    page = request.args.get('page', 1, type=int)
    per_page = 20

    all_locations = locations_list()
    total = len(all_locations)

    start = (page - 1) * per_page
    end = start + per_page
    locations_paginated = all_locations[start:end]

    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/locations.html',
                           locations=locations_paginated,
                           page=page,
                           total_pages=total_pages)


@transport_route.route('/locations/create', methods=['GET', 'POST'])
def create_location():
    if request.method == 'POST':
        try:
            location_data = {
                'country': request.form['country'],
                'location': request.form['location']
            }

            # Insert into database
            mongo_db.insert_location(location_data)
            flash('Location created successfully!', 'success')
            return redirect(url_for('transport.locations'))

        except Exception as e:
            flash(f'Error creating location: {str(e)}', 'error')

    return render_template('admin/location_form.html', location=None)


@transport_route.route('/locations/edit/<location_key>', methods=['GET', 'POST'])
def edit_location(location_key):
    # Parse location key (format: "country_location")
    try:
        country, location_name = location_key.split('_', 1)
    except:
        flash('Invalid location key!', 'error')
        return redirect(url_for('transport.locations'))

    # Get location
    location = None
    for loc in locations_list():
        if loc.country == country and loc.location == location_name:
            location = loc
            break

    if not location:
        flash('Location not found!', 'error')
        return redirect(url_for('transport.locations'))

    if request.method == 'POST':
        try:
            new_data = {
                'country': request.form['country'],
                'location': request.form['location']
            }

            # Update in database
            mongo_db.update_location(country, location_name, new_data)
            flash('Location updated successfully!', 'success')
            return redirect(url_for('transport.locations'))

        except Exception as e:
            flash(f'Error updating location: {str(e)}', 'error')

    return render_template('admin/location_form.html', location=location)


# ===================== TRUCK ROUTES =====================
@transport_route.route('/trucks', methods=['GET'])
def trucks():
    page = request.args.get('page', 1, type=int)
    per_page = 20

    all_trucks = trucks_list()
    total = len(all_trucks)

    start = (page - 1) * per_page
    end = start + per_page
    trucks_paginated = all_trucks[start:end]

    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/trucks.html',
                           trucks=trucks_paginated,
                           page=page,
                           total_pages=total_pages)


@transport_route.route('/trucks/create', methods=['GET', 'POST'])
def create_truck():
    fuels = fuels_list()

    if request.method == 'POST':
        try:
            truck_data = {
                'name': request.form['name'],
                'category': request.form['category'],
                'fuel_type_name': request.form['fuel_type_name'],
                'weight_capacity_tonne': float(request.form['weight_capacity_tonne']),
                'container_length': float(request.form['container_length']),
                'container_width': float(request.form['container_width']),
                'container_height': float(request.form['container_height']),
                'emission_factor': {'ef_CO2': float(request.form['ef_CO2'])},
                'mileage_per_km': float(request.form['mileage_per_km'])
            }

            # Insert into database
            mongo_db.insert_truck(truck_data)
            flash('Truck created successfully!', 'success')
            return redirect(url_for('transport.trucks'))

        except Exception as e:
            flash(f'Error creating truck: {str(e)}', 'error')

    return render_template('admin/truck_form.html',
                           truck=None,
                           fuels=fuels,
                           truck_categories=TruckCategory)


@transport_route.route('/trucks/edit/<truck_key>', methods=['GET', 'POST'])
def edit_truck(truck_key):
    fuels = fuels_list()

    # Parse truck key (format: "name_length_width_height_fuel_type")
    try:
        parts = truck_key.split('_')
        if len(parts) < 5:
            flash('Invalid truck key format!', 'error')
            return redirect(url_for('transport.trucks'))

        # Find where the numeric dimensions start from the end
        length = None
        width = None
        height = None
        fuel_type = None

        for i in range(len(parts) - 3, 0, -1):
            try:
                length = float(parts[i])
                width = float(parts[i + 1])
                height = float(parts[i + 2])
                truck_name = '_'.join(parts[:i])
                fuel_type = '_'.join(parts[i + 3:])  # This is the fuel_type part
                break
            except:
                continue

        if length is None or width is None or height is None:
            flash('Invalid truck key format - could not parse dimensions!', 'error')
            return redirect(url_for('transport.trucks'))

    except Exception as e:
        flash(f'Invalid truck key: {str(e)}', 'error')
        return redirect(url_for('transport.trucks'))

    # Get truck by composite key (fuel_type maps to fuel_type_name in database)
    truck = None
    for t in trucks_list():
        truck_fuel_name = t.fuel_type.name if t.fuel_type else None
        if (t.name == truck_name and
                t.container_length == length and
                t.container_width == width and
                t.container_height == height and
                truck_fuel_name == (fuel_type if fuel_type != 'NULL' else None)):
            truck = t
            break

    if not truck:
        flash(f'Truck not found! Looking for: {truck_name} ({length}x{width}x{height}) fuel:{fuel_type}', 'error')
        return redirect(url_for('transport.trucks'))

    if request.method == 'POST':
        try:
            truck_data = {
                'name': truck.name,  # Keep original name
                'category': request.form['category'],
                'fuel_type_name': request.form['fuel_type_name'],
                'weight_capacity_tonne': float(request.form['weight_capacity_tonne']),
                'container_length': float(request.form['container_length']),
                'container_width': float(request.form['container_width']),
                'container_height': float(request.form['container_height']),
                'emission_factor': {'ef_CO2': float(request.form['ef_CO2'])},
                'mileage_per_km': float(request.form['mileage_per_km'])
            }

            # Update in database using composite key
            mongo_db.update_truck_by_full_composite_key(
                truck_name, length, width, height, fuel_type, truck_data
            )
            flash('Truck updated successfully!', 'success')
            return redirect(url_for('transport.trucks'))

        except Exception as e:
            flash(f'Error updating truck: {str(e)}', 'error')

    return render_template('admin/truck_form.html',
                           truck=truck,
                           fuels=fuels,
                           truck_categories=TruckCategory)


@transport_route.route('/trucks/delete/<truck_key>', methods=['POST'])
def delete_truck(truck_key):
    try:
        # Parse truck key (same logic as edit)
        parts = truck_key.split('_')
        if len(parts) < 5:
            flash('Invalid truck key format!', 'error')
            return redirect(url_for('transport.trucks'))

        length = None
        width = None
        height = None
        fuel_type = None

        for i in range(len(parts) - 3, 0, -1):
            try:
                length = float(parts[i])
                width = float(parts[i + 1])
                height = float(parts[i + 2])
                truck_name = '_'.join(parts[:i])
                fuel_type = '_'.join(parts[i + 3:])  # This extracts fuel_type
                break
            except:
                continue

        if length is None or width is None or height is None:
            flash('Invalid truck key format!', 'error')
            return redirect(url_for('transport.trucks'))

        success = mongo_db.delete_truck_by_full_composite_key(
            truck_name, length, width, height, fuel_type  # Passes fuel_type
        )
        if success:
            flash('Truck deleted successfully!', 'success')
        else:
            flash('Error deleting truck.', 'error')
    except Exception as e:
        flash(f'Error deleting truck: {str(e)}', 'error')

    return redirect(url_for('transport.trucks'))


# ===================== TRUCK PRICE ROUTES =====================
@transport_route.route('/truck-prices', methods=['GET'])
def truck_prices():
    page = request.args.get('page', 1, type=int)
    per_page = 20

    all_prices = truck_prices_list()
    total = len(all_prices)

    start = (page - 1) * per_page
    end = start + per_page
    prices_paginated = all_prices[start:end]

    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/truck_prices.html',
                           truck_prices=prices_paginated,
                           page=page,
                           total_pages=total_pages)


@transport_route.route('/truck-prices/create', methods=['GET', 'POST'])
def create_truck_price():
    fuels = fuels_list()
    locations = locations_list()

    if request.method == 'POST':
        try:
            price_data = {
                'source': request.form['source'],
                'destination': request.form['destination'],
                'size_in_feet': float(request.form['size_in_feet']),
                'weight_in_tonne': float(request.form['weight_in_tonne']),
                'price': float(request.form['price']),
                'distance_km': float(request.form['distance_km']),
                'fuel_type_name': request.form['fuel_type_name']
            }

            # Insert into database
            mongo_db.insert_truck_price(price_data)
            flash('Truck price created successfully!', 'success')
            return redirect(url_for('transport.truck_prices'))

        except Exception as e:
            flash(f'Error creating truck price: {str(e)}', 'error')

    return render_template('admin/truck_price_form.html',
                           truck_price=None,
                           fuels=fuels,
                           locations=locations)


@transport_route.route('/fuels/<fuel_name>/status', methods=['POST'])
def update_fuel_status(fuel_name):
    """Quick update fuel status from dropdown"""
    try:
        new_status = request.form.get('status')

        if new_status not in ['active', 'inactive']:
            flash('Invalid status value', 'error')
            return redirect(url_for('transport.fuels'))

        # Get existing fuel data
        from src.services.mongo import mongo_db
        fuels = mongo_db.get_fuels()  # This gets active fuels

        # For status changes, we need to query without status filter
        db = mongo_db.get_db()
        fuel_doc = db.fuels.find_one({"name": fuel_name})

        if not fuel_doc:
            flash(f'Fuel {fuel_name} not found', 'error')
            return redirect(url_for('transport.fuels'))

        # Update only status
        fuel_data = {
            'status': new_status,
            'updated_at': datetime.utcnow()
        }

        success = mongo_db.update_fuel(fuel_name, fuel_data, new_status)

        if success:
            flash(f'Fuel status updated to {new_status}', 'success')
        else:
            flash('Failed to update fuel status', 'error')

    except Exception as e:
        flash(f'Error updating status: {str(e)}', 'error')

    return redirect(url_for('transport.fuels'))


@transport_route.route('/truck-prices/edit/<price_key>', methods=['GET', 'POST'])
def edit_truck_price(price_key):
    fuels = fuels_list()
    locations = locations_list()

    # Parse price key and find the truck price
    # For simplicity, we'll use a combination of source, destination, and size
    truck_price = None
    for tp in truck_prices_list():
        tp_key = f"{tp.source}_{tp.destination}_{tp.size_in_feet}"
        if tp_key == price_key:
            truck_price = tp
            break

    if not truck_price:
        flash('Truck price not found!', 'error')
        return redirect(url_for('transport.truck_prices'))

    if request.method == 'POST':
        try:
            price_data = {
                'source': request.form['source'],
                'destination': request.form['destination'],
                'size_in_feet': float(request.form['size_in_feet']),
                'weight_in_tonne': float(request.form['weight_in_tonne']),
                'price': float(request.form['price']),
                'distance_km': float(request.form['distance_km']),
                'fuel_type_name': request.form['fuel_type_name']
            }

            # Update in database
            mongo_db.update_truck_price(price_key, price_data)
            flash('Truck price updated successfully!', 'success')
            return redirect(url_for('transport.truck_prices'))

        except Exception as e:
            flash(f'Error updating truck price: {str(e)}', 'error')

    return render_template('admin/truck_price_form.html',
                           truck_price=truck_price,
                           fuels=fuels,
                           locations=locations)


@transport_route.route('/truck-prices/delete/<price_key>', methods=['POST'])
def delete_truck_price(price_key):
    try:
        success = mongo_db.delete_truck_price(price_key)
        if success:
            flash('Truck price deleted successfully!', 'success')
        else:
            flash('Error deleting truck price.', 'error')
    except Exception as e:
        flash(f'Error deleting truck price: {str(e)}', 'error')

    return redirect(url_for('transport.truck_prices'))


@transport_route.route('/orphaned-records', methods=['GET'])
def orphaned_records():
    orphaned = mongo_db.get_orphaned_records()
    return render_template('admin/orphaned_records.html', orphaned=orphaned)


# # Add route for cleaning up orphaned records
# @transport_route.route('/cleanup-orphaned', methods=['POST'])
# def cleanup_orphaned():
#     try:
#         cleaned_count = mongo_db.cleanup_orphaned_records()
#         flash(f'Cleaned up {cleaned_count} orphaned records.', 'success')
#     except Exception as e:
#         flash(f'Error cleaning orphaned records: {str(e)}', 'error')
#
#     return redirect(url_for('transport.orphaned_records'))


# Add these routes to transport_routes.py

@transport_route.route('/reactivate-inactive', methods=['POST'])
def reactivate_inactive_records():
    """Reactivate all inactive records"""
    try:
        reactivated_count = mongo_db.reactivate_all_inactive_records()
        flash(f'Reactivated {reactivated_count} inactive records.', 'success')
    except Exception as e:
        flash(f'Error reactivating records: {str(e)}', 'error')

    return redirect(url_for('transport.orphaned_records'))


@transport_route.route('/cleanup-orphaned', methods=['POST'])
def cleanup_orphaned():
    """Permanently delete inactive records"""
    try:
        deleted_count = mongo_db.permanently_delete_inactive_records()
        flash(f'Permanently deleted {deleted_count} inactive records.', 'success')
    except Exception as e:
        flash(f'Error cleaning up records: {str(e)}', 'error')

    return redirect(url_for('transport.orphaned_records'))


# Update the delete confirmation routes to mention status change instead of deletion
@transport_route.route('/fuels/delete/<fuel_name>', methods=['GET', 'POST'])
def delete_fuel(fuel_name):
    if request.method == 'GET':
        dependencies = mongo_db.check_fuel_dependencies(fuel_name)
        return render_template('admin/confirm_deactivate_fuel.html',
                               fuel_name=fuel_name,
                               dependencies=dependencies)

    # POST - actual deactivation
    try:
        dependencies = mongo_db.check_fuel_dependencies(fuel_name)
        if dependencies['total'] > 0:
            flash(
                f"Warning: This will deactivate {dependencies['trucks']} trucks and {dependencies['truck_prices']} truck prices.",
                'warning')

        success = mongo_db.delete_fuel(fuel_name)  # This now does soft delete
        if success:
            flash('Fuel deactivated successfully! Dependent records have been deactivated.', 'success')
        else:
            flash('Error deactivating fuel.', 'error')
    except Exception as e:
        flash(f'Error deactivating fuel: {str(e)}', 'error')

    return redirect(url_for('transport.fuels'))


@transport_route.route('/locations/delete/<location_key>', methods=['GET', 'POST'])
def delete_location(location_key):
    try:
        country, location_name = location_key.split('_', 1)
    except:
        flash('Invalid location key!', 'error')
        return redirect(url_for('transport.locations'))

    if request.method == 'GET':
        dependencies = mongo_db.check_location_dependencies(location_name)
        return render_template('admin/confirm_deactivate_location.html',
                               location_key=location_key,
                               country=country,
                               location_name=location_name,
                               dependencies=dependencies)

    # POST - actual deactivation
    try:
        dependencies = mongo_db.check_location_dependencies(location_name)
        if dependencies['total'] > 0:
            flash(
                f"Warning: This will deactivate {dependencies['total']} truck prices.",
                'warning')

        success = mongo_db.delete_location(country, location_name)  # This now does soft delete
        if success:
            flash('Location deactivated successfully! Dependent records have been deactivated.', 'success')
        else:
            flash('Error deactivating location.', 'error')
    except Exception as e:
        flash(f'Error deactivating location: {str(e)}', 'error')

    return redirect(url_for('transport.locations'))


@transport_route.route('/optimize_truck_load', methods=['POST'])
def optimize_truck_load_route():
    """
    API endpoint to optimize truck loading based on box recommendation and logistics details
    """
    job_id = None
    try:
        data = request.json
        logger.info("Received truck optimization request")

        # Generate or get job_id
        job_id = data.get("job_id")
        current_logistic_details = data.get("logisticsDetails", None)
        if current_logistic_details is None:
            jsonify({
                'success': False,
                'error': f'Logistic Details not found in in payload'
            }), 404
        if not job_id:
            job_id = str(uuid.uuid4())
            logger.warning("No job_id provided, generated new one")

        # Validate job exists in database
        try:
            existing_job = mongo_db.get_job(job_id)
            if not existing_job:
                return jsonify({
                    'success': False,
                    'error': f'Job with job_id {job_id} not found in database'
                }), 404
            logger.info(f"✅ Found existing job {job_id}")
        except Exception as db_error:
            logger.error(f"⚠️ Database error while fetching job: {str(db_error)}")
            return jsonify({
                'success': False,
                'error': 'Database error while fetching job'
            }), 500

        # Extract recommended box details from insert design
        recommended_box_data = existing_job.get("insert_design", {}).get("response", {}).get("data", {}).get("recommendedOuterBox", None)
        if recommended_box_data is None:
            recommended_box_data = data.get("recommendedOuterBox", {})
        if not recommended_box_data:
            return jsonify({
                'success': False,
                'error': 'recommendedOuterBox data is required'
            }), 400

        # Extract box object
        box_data = recommended_box_data.get("box", {})
        if not box_data:
            return jsonify({
                'success': False,
                'error': 'box data not found in recommendedOuterBox'
            }), 400

        # Create Box object from data
        box = create_box_from_dict(box_data)

        # Extract box metrics
        parts_per_box = recommended_box_data.get("total_parts_in_box", 0)
        box_weight_kg = recommended_box_data.get("total_weight", 0)

        if parts_per_box == 0 or box_weight_kg == 0:
            return jsonify({
                'success': False,
                'error': 'Invalid box metrics: parts_per_box and total_weight must be greater than 0'
            }), 400

        # Extract logistics details
        logistics = data.get("logisticsDetails", {})

        # Route details
        route_details = logistics.get("routeDetails", {})
        source = route_details.get("sourceCity", "")
        destination = route_details.get("destinationCity", "")
        current_truck_type = route_details.get("currentTruckType", None)

        if not source or not destination:
            return jsonify({
                'success': False,
                'error': 'sourceCity and destinationCity are required in logisticsDetails.routeDetails'
            }), 400

        # Shipment details
        shipment_details = logistics.get("shipmentDetails", {})
        required_parts_oem = shipment_details.get("requiredQuantityAtOEM", {}).get("value", 0)

        if required_parts_oem == 0:
            return jsonify({
                'success': False,
                'error': 'requiredQuantityAtOEM must be greater than 0'
            }), 400

        # Optional: Current packaging details for comparison
        current_packaging = data.get("currentPackagingDetails", {})
        packaging_cost_breakdown = recommended_box_data.get("cost_breakdown", {})

        # Run truck optimization
        result = optimize_truck_load(
            box=box,
            parts_per_box=parts_per_box,
            box_weight_kg=box_weight_kg,
            source=source,
            destination=destination,
            required_parts_per_shipment=required_parts_oem,
            current_truck_name=current_truck_type,
            packaging_cost_breakdown=packaging_cost_breakdown,
            current_logistic_details=current_logistic_details
        )

        if not result.get("success"):
            error_response = {
                'success': False,
                'error': result.get("error", "Truck optimization failed"),
                'job_id': job_id
            }

            # Update job with error
            try:
                mongo_db.update_job_with_truck_data(job_id, data, error_response)
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

            return jsonify(error_response), 400

        # Add job_id to response
        result['job_id'] = job_id

        # Update the existing job with truck optimization data
        try:
            result["status"] = "truck_optimized"
            mongo_db.update_job_with_truck_data(job_id, data, result)
            result["recommendedOuterBox"] = recommended_box_data
            logger.info(f"✅ Updated job {job_id} with truck optimization data")
        except Exception as db_error:
            logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return jsonify(result), 200

    except Exception as e:
        import traceback
        traceback.print_exc()

        error_response = {
            'success': False,
            'status': 'failed',
            'error': f'Server error: {str(e)}'
        }

        # Update job with error if job_id exists
        if job_id:
            try:
                mongo_db.update_job_with_truck_data(job_id, data if 'data' in locals() else {}, error_response)
            except Exception as db_error:
                logger.error(f"⚠️ Failed to update job in DB: {str(db_error)}")

        return jsonify(error_response), 500





























