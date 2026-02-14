from flask import Flask, request, jsonify
from sqlalchemy import create_engine, text
from datetime import datetime
import uuid

app = Flask(__name__)

engine = create_engine("sqlite:///gold.db", echo=False)


# ---------------------------------------
# CREATE - ساخت سفر جدید
# ---------------------------------------
@app.route("/rides", methods=["POST"])
def create_ride():
    data = request.json

    try:
        booking_id = "BK-" + uuid.uuid4().hex[:8].upper()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hour = datetime.now().hour
        day_of_week = datetime.now().strftime("%A")
        month = datetime.now().strftime("%B")

        with engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO dataset_gold (
                    Booking_ID,
                    Customer_ID,
                    Timestamp,
                    Booking_Status,
                    Vehicle_Type,
                    Hour,
                    Day_of_Week,
                    Month,
                    Payment_Method,
                    Customer_Rating
                )
                VALUES (
                    :booking_id,
                    :customer_id,
                    :timestamp,
                    'Completed',
                    :vehicle_type,
                    :hour,
                    :day_of_week,
                    :month,
                    :payment_method,
                    :customer_rating
                )
            """), {
                "booking_id": booking_id,
                "customer_id": data["Customer_ID"],
                "timestamp": timestamp,
                "vehicle_type": data["Vehicle_Type"],
                "hour": hour,
                "day_of_week": day_of_week,
                "month": month,
                "payment_method": data["Payment_Method"],
                "customer_rating": data.get("Customer_Rating", None)
            })

        return jsonify({
            "message": "Ride created successfully",
            "Booking_ID": booking_id
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------
# READ - لیست سفرها (با فیلتر Customer_ID)
# ---------------------------------------
@app.route("/rides", methods=["GET"])
def get_rides():
    customer_id = request.args.get("customer_id")

    with engine.connect() as conn:
        if customer_id:
            result = conn.execute(
                text("SELECT * FROM dataset_gold WHERE Customer_ID = :cid"),
                {"cid": customer_id}
            )
        else:
            result = conn.execute(text("SELECT * FROM dataset_gold"))

        rides = [dict(row._mapping) for row in result]

    return jsonify(rides)


# ---------------------------------------
# UPDATE - تغییر وضعیت سفر
# ---------------------------------------
@app.route("/rides/<int:ride_id>/status", methods=["PUT"])
def update_status(ride_id):
    data = request.json
    new_status = data.get("Booking_Status")

    if not new_status:
        return jsonify({"error": "Booking_Status required"}), 400

    with engine.begin() as conn:
        result = conn.execute(text("""
            UPDATE dataset_gold
            SET Booking_Status = :status
            WHERE id = :id
        """), {
            "status": new_status,
            "id": ride_id
        })

        if result.rowcount == 0:
            return jsonify({"error": "Ride not found"}), 404

    return jsonify({"message": "Status updated successfully"})


# ---------------------------------------
# DELETE - حذف سفر
# ---------------------------------------
@app.route("/rides/<int:ride_id>", methods=["DELETE"])
def delete_ride(ride_id):
    with engine.begin() as conn:
        result = conn.execute(text("""
            DELETE FROM dataset_gold
            WHERE id = :id
        """), {"id": ride_id})

        if result.rowcount == 0:
            return jsonify({"error": "Ride not found"}), 404

    return jsonify({"message": "Ride deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)
