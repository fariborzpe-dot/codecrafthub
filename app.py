"""CodeCraftHub: a simple REST API to manage personal learning courses.

Data is stored in a local JSON file (courses.json).
"""
import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)

# Configuration
DATA_FILE = 'courses.json'
VALID_STATUSES = ['Not Started', 'In Progress', 'Completed']
REQUIRED_FIELDS = ['name', 'description', 'target_date', 'status']


def load_courses():
    """Load all courses from the JSON file. Create the file if it is missing."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_courses(courses):
    """Write the course list back to the JSON file."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(courses, f, indent=2)


def get_next_id(courses):
    """Return the next free course id."""
    return max((c['id'] for c in courses), default=0) + 1


def validate_date(value):
    """Check that a date string uses the YYYY-MM-DD format."""
    try:
        datetime.strptime(value, '%Y-%m-%d')
        return True
    except (TypeError, ValueError):
        return False


def error(message, code):
    """Build a standard error response."""
    return jsonify({'success': False, 'error': message}), code


@app.route('/api/courses', methods=['GET'])
def get_courses():
    """Return every course."""
    courses = load_courses()
    return jsonify({'success': True, 'count': len(courses), 'courses': courses}), 200


@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """Return one course by id."""
    course = next((c for c in load_courses() if c['id'] == course_id), None)
    if course is None:
        return error(f'Course with id {course_id} not found', 404)
    return jsonify({'success': True, 'course': course}), 200


@app.route('/api/courses', methods=['POST'])
def add_course():
    """Create a new course."""
    data = request.get_json(silent=True)
    if not data:
        return error('Request body must be JSON', 400)
    missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
    if missing:
        return error(f'Missing required fields: {", ".join(missing)}', 400)
    if data['status'] not in VALID_STATUSES:
        return error(f'Invalid status. Use one of: {", ".join(VALID_STATUSES)}', 400)
    if not validate_date(data['target_date']):
        return error('Invalid target_date. Use format YYYY-MM-DD', 400)

    courses = load_courses()
    course = {
        'id': get_next_id(courses),
        'name': data['name'],
        'description': data['description'],
        'target_date': data['target_date'],
        'status': data['status'],
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    courses.append(course)
    save_courses(courses)
    return jsonify({'success': True, 'message': 'Course added successfully', 'course': course}), 201


@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    """Update one or more fields of a course."""
    data = request.get_json(silent=True)
    if not data:
        return error('Request body must be JSON', 400)
    courses = load_courses()
    course = next((c for c in courses if c['id'] == course_id), None)
    if course is None:
        return error(f'Course with id {course_id} not found', 404)
    if 'status' in data and data['status'] not in VALID_STATUSES:
        return error(f'Invalid status. Use one of: {", ".join(VALID_STATUSES)}', 400)
    if 'target_date' in data and not validate_date(data['target_date']):
        return error('Invalid target_date. Use format YYYY-MM-DD', 400)
    for field in REQUIRED_FIELDS:
        if field in data:
            course[field] = data[field]
    save_courses(courses)
    return jsonify({'success': True, 'message': 'Course updated successfully', 'course': course}), 200


@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    """Delete a course by id."""
    courses = load_courses()
    course = next((c for c in courses if c['id'] == course_id), None)
    if course is None:
        return error(f'Course with id {course_id} not found', 404)
    courses.remove(course)
    save_courses(courses)
    return jsonify({'success': True, 'message': 'Course deleted successfully'}), 200


@app.after_request
def add_cors_headers(response):
    """Allow the browser dashboard to call this API."""
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    return response


if __name__ == '__main__':
    load_courses()
    app.run(host='0.0.0.0', port=5000, debug=True)
