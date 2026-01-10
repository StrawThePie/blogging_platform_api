from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


def validate_post_payload(data):
    errors = {}

    if "title" not in data or not isinstance(data["title"], str) or not data["title"].strip():
        errors["title"] = "Title is required and must be a non-empty string."

    if "content" not in data or not isinstance(data["content"], str) or not data["content"].strip():
        errors["content"] = "Content is required and must be a non-empty string."

    if "category" not in data or not isinstance(data["category"], str) or not data["category"].strip():
        errors["category"] = "Category is required and must be a non-empty string."

    if "tags" not in data or not isinstance(data["tags"], list) or not all(
        isinstance(t, str) and t.strip() for t in data["tags"]
    ):
        errors["tags"] = "Tags are required and must be an array of non-empty strings."

    return errors


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///blog.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    class Post(db.Model):
        __tablename__ = "posts"

        id = db.Column(db.Integer, primary_key=True)
        title = db.Column(db.String(255), nullable=False)
        content = db.Column(db.Text, nullable=False)
        category = db.Column(db.String(100), nullable=False)
        tags = db.Column(db.Text, nullable=False)  # JSON string
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        updated_at = db.Column(
            db.DateTime,
            nullable=False,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
        )

        def to_dict(self):
            return {
                "id": self.id,
                "title": self.title,
                "content": self.content,
                "category": self.category,
                "tags": json.loads(self.tags),
                "createdAt": self.created_at.replace(microsecond=0).isoformat() + "Z",
                "updatedAt": self.updated_at.replace(microsecond=0).isoformat() + "Z",
            }

    @app.route("/posts", methods=["POST"])
    def create_post():
        data = request.get_json(silent=True) or {}

        errors = validate_post_payload(data)
        if errors:
            return jsonify({"errors": errors}), 400

        now = datetime.utcnow()

        post = Post(
            title=data["title"].strip(),
            content=data["content"].strip(),
            category=data["category"].strip(),
            tags=json.dumps(data["tags"]),
            created_at=now,
            updated_at=now,
        )
        db.session.add(post)
        db.session.commit()

        return jsonify(post.to_dict()), 201

    @app.route("/posts", methods=["GET"])
    def list_posts():
        term = request.args.get("term", type=str)

        query = Post.query
        if term:
            like = f"%{term}%"
            query = query.filter(
                db.or_(
                    Post.title.ilike(like),
                    Post.content.ilike(like),
                    Post.category.ilike(like),
                )
            )

        posts = query.order_by(Post.created_at.desc()).all()
        return jsonify([p.to_dict() for p in posts]), 200

    @app.route("/posts/<int:post_id>", methods=["GET"])
    def get_post(post_id):
        post = Post.query.get(post_id)
        if not post:
            return jsonify({"error": "Post not found"}), 404
        return jsonify(post.to_dict()), 200

    @app.route("/posts/<int:post_id>", methods=["PUT"])
    def update_post(post_id):
        data = request.get_json(silent=True) or {}

        errors = validate_post_payload(data)
        if errors:
            return jsonify({"errors": errors}), 400

        post = Post.query.get(post_id)
        if not post:
            return jsonify({"error": "Post not found"}), 404

        post.title = data["title"].strip()
        post.content = data["content"].strip()
        post.category = data["category"].strip()
        post.tags = json.dumps(data["tags"])
        post.updated_at = datetime.utcnow()

        db.session.commit()
        return jsonify(post.to_dict()), 200

    @app.route("/posts/<int:post_id>", methods=["DELETE"])
    def delete_post(post_id):
        post = Post.query.get(post_id)
        if not post:
            return jsonify({"error": "Post not found"}), 404

        db.session.delete(post)
        db.session.commit()

        return "", 204


    @app.route("/")
    def index():
        return {"message": "Blogging API"}

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
