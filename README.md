# CodeCraftHub

A small REST API for tracking the courses you are learning. Built with Python and Flask, storing data in a JSON file.

## Setup
```
pip install -r requirements.txt
python app.py
```
The API runs on http://localhost:5000.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | /api/courses | List all courses |
| GET | /api/courses/<id> | Get one course |
| POST | /api/courses | Add a course |
| PUT | /api/courses/<id> | Update a course |
| DELETE | /api/courses/<id> | Delete a course |

Course fields: name, description, target_date (YYYY-MM-DD), status (Not Started, In Progress, Completed). id and created_at are set automatically.

## Learning dashboard
The `dashboard/index.html` file is a single-page dashboard generated with Bolt.new. It calls the API above to list, add, edit and delete courses.

Run the API first, then open `dashboard/index.html` in a browser.
