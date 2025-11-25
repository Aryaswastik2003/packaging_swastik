import logging
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from src.services.auth import hash_password, verify_password, login_required
from src.services.mongo import mongo_db
from src.models.box import create_box_from_dict, BOXES, box_list
from src.models.separators import Separator, SEPARATORS
from datetime import datetime

logger = logging.getLogger(__name__)
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        admin = mongo_db.get_admin(email)
        if admin and verify_password(password, admin['password_hash']):
            session['admin_email'] = email
            session['admin_roles'] = admin.get('roles', ['all'])
            flash('Login successful!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password', 'error')

    return render_template('admin/login.html')


@admin_bp.route('/logout')
def logout():
    session.pop('admin_email', None)
    session.pop('admin_roles', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin.login'))


# Add these routes to your admin_route.py file

# CONTACT REQUESTS
@admin_bp.route('/contact-requests')
@login_required
def contact_requests():
    page = int(request.args.get('page', 1))
    per_page = 10
    skip = (page - 1) * per_page
    status_filter = request.args.get('status', '')

    result = mongo_db.get_contact_requests(skip=skip, limit=per_page, status=status_filter if status_filter else None)
    contacts = result['contacts']
    total = result['total']
    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/contact_requests.html',
                         contacts=contacts,
                         page=page,
                         total_pages=total_pages,
                         status_filter=status_filter,
                         total=total)


@admin_bp.route('/contact-requests/update-status', methods=['POST'])
@login_required
def update_contact_status():
    try:
        data = request.json
        email_id = data.get('email_id')
        created_at = datetime.fromisoformat(data.get('created_at').replace('Z', '+00:00'))
        status = data.get('status')

        if mongo_db.update_contact_status(email_id, created_at, status):
            return jsonify({'success': True, 'message': 'Status updated successfully'})
        else:
            return jsonify({'success': False, 'error': 'Failed to update status'}), 500
    except Exception as e:
        logger.error(f"Error updating contact status: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@admin_bp.route('/contact-requests/delete', methods=['POST'])
@login_required
def delete_contact_request():
    try:
        data = request.json
        email_id = data.get('email_id')
        created_at = datetime.fromisoformat(data.get('created_at').replace('Z', '+00:00'))

        if mongo_db.delete_contact_request(email_id, created_at):
            return jsonify({'success': True, 'message': 'Contact request deleted'})
        else:
            return jsonify({'success': False, 'error': 'Failed to delete'}), 500
    except Exception as e:
        logger.error(f"Error deleting contact request: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


# Update the dashboard route to include contact requests count
# Update your dashboard route in admin_route.py

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    try:
        # Check if transport blueprint is available
        transport_available = False
        try:
            from flask import current_app
            # Try to check if transport routes exist
            with current_app.app_context():
                current_app.url_map.bind('').build('transport.fuels', {})
            transport_available = True
        except:
            transport_available = False

        stats = {
            # Existing stats
            'total_boxes': mongo_db.get_db().boxes.count_documents({}),
            'total_separators': mongo_db.get_db().separators.count_documents({}),
            'total_jobs': mongo_db.get_db().jobs.count_documents({}),
            'total_contacts': mongo_db.get_db().contact_requests.count_documents({}),
            'new_contacts': mongo_db.get_db().contact_requests.count_documents({"status": "new"}),

            # Transport availability flag
            'transport_available': transport_available
        }

        # Add transport stats only if transport is available
        if transport_available:
            try:
                from src.models.fuel_model import fuels_list
                from src.models.location_model import locations_list
                from src.models.trucks import trucks_list
                from src.models.price_model import truck_prices_list

                stats.update({
                    'total_fuels': len(fuels_list()),
                    'total_locations': len(locations_list()),
                    'total_trucks': len(trucks_list()),
                    'total_truck_prices': len(truck_prices_list()),
                    'orphaned_count': sum(len(v) for v in mongo_db.get_orphaned_records().values()) if hasattr(mongo_db,
                                                                                                               'get_orphaned_records') else 0
                })
            except Exception as e:
                logger.warning(f"Error loading transport stats: {e}")
                stats.update({
                    'total_fuels': 0,
                    'total_locations': 0,
                    'total_trucks': 0,
                    'total_truck_prices': 0,
                    'orphaned_count': 0
                })

        return render_template('admin/dashboard.html', stats=stats)

    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        # Fallback stats if something goes wrong
        stats = {
            'total_boxes': 0,
            'total_separators': 0,
            'total_jobs': 0,
            'total_contacts': 0,
            'new_contacts': 0,
            'transport_available': False
        }
        return render_template('admin/dashboard.html', stats=stats)

# BOXES CRUD
@admin_bp.route('/boxes')
@login_required
def boxes():
    page = int(request.args.get('page', 1))
    per_page = 10
    skip = (page - 1) * per_page

    boxes = list(mongo_db.get_db().boxes.find({}, {"_id": 0}).skip(skip).limit(per_page))
    total = mongo_db.get_db().boxes.count_documents({})
    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/boxes.html', boxes=boxes, page=page, total_pages=total_pages)


@admin_bp.route('/boxes/create', methods=['GET', 'POST'])
@login_required
def create_box():
    if request.method == 'POST':
        try:
            box_data = {
                'box_type': request.form.get('box_type'),
                'dims': [int(request.form.get('dim_l')), int(request.form.get('dim_w')),
                         int(request.form.get('dim_h'))],
                'internal_dims': [int(request.form.get('int_l')), int(request.form.get('int_w')),
                                  int(request.form.get('int_h'))],
                'capacity_kg': float(request.form.get('capacity_kg')),
                'empty_weight_kg': float(request.form.get('empty_weight_kg', 0)),
                'asset_cost': float(request.form.get('asset_cost', 0)),
                'weight_limit_per_part_kg': float(request.form.get('weight_limit_per_part_kg', 0)),
                'required_forklift': request.form.get('required_forklift', 'optional'),
                'image': request.form.get('image', '')
            }

            box_data[
                'box_key'] = f"{box_data['box_type']}_{box_data['dims'][0]}x{box_data['dims'][1]}x{box_data['dims'][2]}"

            mongo_db.get_db().boxes.insert_one(box_data)
            flash('Box created successfully!', 'success')
            return redirect(url_for('admin.boxes'))
        except Exception as e:
            flash(f'Error creating box: {str(e)}', 'error')

    return render_template('admin/box_form.html', box=None)


@admin_bp.route('/boxes/edit/<box_key>', methods=['GET', 'POST'])
@login_required
def edit_box(box_key):
    if request.method == 'POST':
        try:
            update_data = {
                'capacity_kg': float(request.form.get('capacity_kg')),
                'empty_weight_kg': float(request.form.get('empty_weight_kg', 0)),
                'asset_cost': float(request.form.get('asset_cost', 0)),
                'weight_limit_per_part_kg': float(request.form.get('weight_limit_per_part_kg', 0)),
                'required_forklift': request.form.get('required_forklift', 'optional'),
                'image': request.form.get('image', '')
            }

            mongo_db.get_db().boxes.update_one({'box_key': box_key}, {'$set': update_data})
            flash('Box updated successfully!', 'success')
            return redirect(url_for('admin.boxes'))
        except Exception as e:
            flash(f'Error updating box: {str(e)}', 'error')

    box = mongo_db.get_db().boxes.find_one({'box_key': box_key}, {"_id": 0})
    return render_template('admin/box_form.html', box=box)


@admin_bp.route('/boxes/delete/<box_key>', methods=['POST'])
@login_required
def delete_box(box_key):
    try:
        mongo_db.get_db().boxes.delete_one({'box_key': box_key})
        flash('Box deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting box: {str(e)}', 'error')
    return redirect(url_for('admin.boxes'))


# SEPARATORS CRUD
@admin_bp.route('/separators')
@login_required
def separators():
    page = int(request.args.get('page', 1))
    per_page = 10
    skip = (page - 1) * per_page

    separators = list(mongo_db.get_db().separators.find({}, {"_id": 0}).skip(skip).limit(per_page))
    total = mongo_db.get_db().separators.count_documents({})
    total_pages = (total + per_page - 1) // per_page

    return render_template('admin/separators.html', separators=separators, page=page, total_pages=total_pages)


@admin_bp.route('/separators/create', methods=['GET', 'POST'])
@login_required
def create_separator():
    if request.method == 'POST':
        try:
            sep_data = {
                'thickness': int(request.form.get('thickness')),
                'gsm': int(request.form.get('gsm')),
                'min_kg': float(request.form.get('min_kg')),
                'max_kg': float(request.form.get('max_kg')),
                'cost_per_kg': float(request.form.get('cost_per_kg')),
                'weight_kg': None
            }

            mongo_db.get_db().separators.insert_one(sep_data)
            flash('Separator created successfully!', 'success')
            return redirect(url_for('admin.separators'))
        except Exception as e:
            flash(f'Error creating separator: {str(e)}', 'error')

    return render_template('admin/separator_form.html', separator=None)


@admin_bp.route('/separators/edit/<int:gsm>', methods=['GET', 'POST'])
@login_required
def edit_separator(gsm):
    if request.method == 'POST':
        try:
            update_data = {
                'thickness': int(request.form.get('thickness')),
                'min_kg': float(request.form.get('min_kg')),
                'max_kg': float(request.form.get('max_kg')),
                'cost_per_kg': float(request.form.get('cost_per_kg'))
            }

            mongo_db.get_db().separators.update_one({'gsm': gsm}, {'$set': update_data})
            flash('Separator updated successfully!', 'success')
            return redirect(url_for('admin.separators'))
        except Exception as e:
            flash(f'Error updating separator: {str(e)}', 'error')

    separator = mongo_db.get_db().separators.find_one({'gsm': gsm}, {"_id": 0})
    return render_template('admin/separator_form.html', separator=separator)


@admin_bp.route('/separators/delete/<int:gsm>', methods=['POST'])
@login_required
def delete_separator(gsm):
    try:
        mongo_db.get_db().separators.delete_one({'gsm': gsm})
        flash('Separator deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting separator: {str(e)}', 'error')
    return redirect(url_for('admin.separators'))


# RATE LIMITS CONFIG
@admin_bp.route('/rate-limits', methods=['GET', 'POST'])
@login_required
def rate_limits():
    if request.method == 'POST':
        try:
            config = {
                'user_daily_limit': int(request.form.get('user_daily_limit')),
                'global_daily_limit': int(request.form.get('global_daily_limit'))
            }

            mongo_db.get_db().rate_limits_config.update_one({}, {'$set': config}, upsert=True)
            flash('Rate limits updated successfully!', 'success')
        except Exception as e:
            flash(f'Error updating rate limits: {str(e)}', 'error')

    config = mongo_db.get_db().rate_limits_config.find_one({}, {"_id": 0})
    return render_template('admin/rate_limits.html', config=config)


# JOBS MANAGEMENT
@admin_bp.route('/jobs')
@login_required
def jobs():
    page = int(request.args.get('page', 1))
    per_page = 20
    skip = (page - 1) * per_page

    # Get filter parameters
    status_filter = request.args.get('status', '')
    email_filter = request.args.get('email', '')

    # Build query
    query = {}
    if status_filter:
        query['status'] = status_filter
    if email_filter:
        query['user_email'] = {'$regex': email_filter, '$options': 'i'}

    # Get jobs with pagination
    jobs = list(mongo_db.get_db().jobs.find(
        query,
        {"_id": 0}
    ).sort("created_at", -1).skip(skip).limit(per_page))

    total = mongo_db.get_db().jobs.count_documents(query)
    total_pages = (total + per_page - 1) // per_page

    # Get unique statuses and emails for filters
    statuses = mongo_db.get_db().jobs.distinct('status')

    return render_template('admin/jobs.html',
                           jobs=jobs,
                           page=page,
                           total_pages=total_pages,
                           statuses=statuses,
                           current_status=status_filter,
                           current_email=email_filter)


@admin_bp.route('/jobs/<job_id>')
@login_required
def view_job(job_id):
    job = mongo_db.get_db().jobs.find_one({"job_id": job_id}, {"_id": 0})

    if not job:
        flash('Job not found', 'error')
        return redirect(url_for('admin.jobs'))

    return render_template('admin/job_detail.html', job=job)