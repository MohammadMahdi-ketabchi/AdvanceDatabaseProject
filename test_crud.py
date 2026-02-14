import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# ---------------------------------
# 1 CREATE
# ---------------------------------
def test_create():
    print("\n--- CREATE RIDE ---")

    payload = {
        "Customer_ID": "CID99999",
        "Vehicle_Type": "Sedan",
        "Payment_Method": "UPI",
        "Customer_Rating": 4.7
    }

    response = requests.post(f"{BASE_URL}/rides", json=payload)

    print("Status Code:", response.status_code)
    print("Response:", response.json())

    return response.json().get("Booking_ID")


# ---------------------------------
# 2READ (ALL)
# ---------------------------------
def test_read_all():
    print("\n--- READ ALL RIDES ---")

    response = requests.get(f"{BASE_URL}/rides")

    print("Status Code:", response.status_code)
    print("Total rides:", len(response.json()))


# ---------------------------------
# 3READ (FILTER BY CUSTOMER)
# ---------------------------------
def test_read_by_customer(customer_id):
    print("\n--- READ RIDES BY CUSTOMER ---")

    response = requests.get(
        f"{BASE_URL}/rides",
        params={"customer_id": customer_id}
    )

    print("Status Code:", response.status_code)
    print("Filtered rides:", response.json())


# ---------------------------------
# 4 UPDATE STATUS
# ---------------------------------
def test_update_status(ride_id):
    print("\n--- UPDATE STATUS ---")

    payload = {
        "Booking_Status": "Cancelled"
    }

    response = requests.put(
        f"{BASE_URL}/rides/{ride_id}/status",
        json=payload
    )

    print("Status Code:", response.status_code)
    print("Response:", response.json())


# ---------------------------------
# 5 DELETE
# ---------------------------------
def test_delete(ride_id):
    print("\n--- DELETE RIDE ---")

    response = requests.delete(f"{BASE_URL}/rides/{ride_id}")

    print("Status Code:", response.status_code)
    print("Response:", response.json())


# ---------------------------------
# MAIN TEST FLOW
# ---------------------------------
if __name__ == "__main__":

    booking_id = test_create()

    test_read_all()

    test_read_by_customer("CID99999")


    rides = requests.get(f"{BASE_URL}/rides").json()
    last_ride_id = rides[-1]["id"]

    test_update_status(last_ride_id)

    test_delete(last_ride_id)
