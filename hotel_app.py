"""
  Hotel Management System – Flask API Backend
  Table  : hotel_schema.hotel
  DB     : hoteldb (PostgreSQL)
  
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import psycopg2.extras

# ── App setup ─────
app = Flask(__name__)
CORS(app)

# ── DB config – change password if needed ─────
DB_CONFIG = {
    "host":     "localhost",
    "database": "hoteldb",
    "user":     "postgres",
    "password": "Sharvil@0911",   # PostgreSQL password
    "port":     "5432"
}

SCHEMA = "hotel_schema"

def get_db():
    """Open and return a database connection."""
    return psycopg2.connect(**DB_CONFIG)

def row_to_dict(row):
    """Convert a DB row to a JSON-friendly dict."""
    if row is None:
        return None
    return {
        "id":          row["id"],
        "guest_name":  row["guest_name"],
        "room_number": row["room_number"],
        "check_in":    str(row["check_in"]),
        "check_out":   str(row["check_out"]),
        "status":      row["status"]
    }


#  READ  –  GET /hotel

@app.route("/hotel", methods=["GET"])
def read_guests():
    search = request.args.get("search", "").strip()
    column = request.args.get("column", "guest_name")

    # Only allow safe column names
    allowed_columns = {"guest_name", "room_number", "status"}
    if column not in allowed_columns:
        column = "guest_name"

    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(f"SET search_path TO {SCHEMA}")

        if search:
            cur.execute(
                f"SELECT * FROM hotel WHERE CAST({column} AS TEXT) ILIKE %s ORDER BY id",
                (f"%{search}%",)
            )
        else:
            cur.execute("SELECT * FROM hotel ORDER BY id")

        rows = cur.fetchall()
        cur.close()
        conn.close()

        return jsonify([row_to_dict(r) for r in rows])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


#  CREATE  –  POST /hotel

@app.route("/hotel", methods=["POST"])
def create_guest():
    data = request.get_json()

    required = ["guest_name", "room_number", "check_in", "check_out", "status"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(f"SET search_path TO {SCHEMA}")

        cur.execute("""
            INSERT INTO hotel (guest_name, room_number, check_in, check_out, status)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data["guest_name"],
            data["room_number"],
            data["check_in"],
            data["check_out"],
            data["status"]
        ))

        new_row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({"message": "Guest created successfully", "guest": row_to_dict(new_row)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


#  UPDATE  –  PUT /hotel/<id>

@app.route("/hotel/<int:id>", methods=["PUT"])
def update_guest(id):
    data = request.get_json()

    allowed_fields = {"guest_name", "room_number", "check_in", "check_out", "status"}
    updates = {k: v for k, v in data.items() if k in allowed_fields and v}

    if not updates:
        return jsonify({"error": "No valid fields provided for update"}), 400

    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(f"SET search_path TO {SCHEMA}")

        # Fetch BEFORE state
        cur.execute("SELECT * FROM hotel WHERE id = %s", (id,))
        before = cur.fetchone()
        if before is None:
            return jsonify({"error": f"No guest found with ID {id}"}), 404

        # Build UPDATE query dynamically
        set_clause = ", ".join(f"{k} = %s" for k in updates)
        values     = list(updates.values()) + [id]

        cur.execute(f"UPDATE hotel SET {set_clause} WHERE id = %s", values)
        conn.commit()

        # Fetch AFTER state
        cur.execute("SELECT * FROM hotel WHERE id = %s", (id,))
        after = cur.fetchone()

        cur.close()
        conn.close()

        return jsonify({
            "message": "Guest updated successfully",
            "before":  row_to_dict(before),
            "after":   row_to_dict(after)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


#  DELETE  –  DELETE /hotel/<id>

@app.route("/hotel/<int:id>", methods=["DELETE"])
def delete_guest(id):
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(f"SET search_path TO {SCHEMA}")

        # Fetch before deleting so we can return it
        cur.execute("SELECT * FROM hotel WHERE id = %s", (id,))
        record = cur.fetchone()

        if record is None:
            return jsonify({"error": f"No guest found with ID {id}"}), 404

        cur.execute("DELETE FROM hotel WHERE id = %s", (id,))
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({
            "message": f"Guest #{id} deleted successfully",
            "deleted": row_to_dict(record)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Run server ──
if __name__ == "__main__":
    app.run(debug=True)
