# Blogging Platform API

A simple blog backend built with Flask and SQlite.
It exposes a JSON REST API for creating, reading, updating, deleting, and searching blog posts.

Created for https://roadmap.sh/projects/blogging-platform-api

___

## Tech Stack

- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite (local ```blog.db```)

___

## Setup

```bash
# Clone the repo
git clone https://github.com/<your-username>/blogging_platform_api.git
cd blogging_platform_api

# Create and activate virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

The API will be available at http://127.0.0.1:5000/.

___

## Post model

Each post has the following fields:

- ```id``` - integer
- ```title``` - string
- ```content``` - string
- ```category``` - string
- ```tags``` - array of strings
- ```createdAt``` - ISO 8601 UTC datetime string
- ```updatedAt``` - ISO 8601 UTC datetime string

___

## Endpoints

Create post

- POST ```/post```
- Body:

```json
{
  "title": "My First Blog Post",
  "content": "This is the content of my first blog post.",
  "category": "Technology",
  "tags": ["Tech", "Programming"]
}
```
- Responses: 

    - ```201 Created``` with created post
    - ```400 Bad Request``` with validation errors

List posts (with search)

- GET ```/posts/{id}```
- Optional query:```?term=tech``` (matches ```title```, ```content```, or ```category```)
- Responses
    - ```200 OK``` with post
    - ```400 Not Found``` if the post does not exist

Update post

- PUT ```/posts/{id}```
- Body: same shape as POST /posts
- Responses:
    - ```200 OK``` with updated post
    - ```400 Bad Request``` with validation errors
    - ```404 Not Found``` if the post does not exist

Delete post

- DELETE ```/posts/{id}```
- Responses:
    - ```204 No content``` on successful delete
    - ```404 Not Found``` if the post does not exist

