from app import create_app
from app.extensions import db

app = create_app()

@app.route("/api/health")
def health():

    try:
        db.session.execute(db.text("SELECT 1"))

        return {
            "message": "Flask application connected to MySQL successfully"
        }, 200

    except Exception as e:
        return {
            "error": str(e)
        }, 500


if __name__ == "__main__":
    app.run(debug=True)