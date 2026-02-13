import pandas as pd
import sqlite3
import os

csv_file = 'Database.csv'
db_name = 'bronze.db'
table_name = 'dataset_raw'


def create_bronze_layer():
    try:
        df = pd.read_csv(csv_file)
        print(f"file read successfully")
        print(f" dimention : {df.shape}")
    except Exception as e:
        print(f"error : {e}")
        return

    df.columns = [c.strip().replace(' ', '_').replace('(', '').replace(')', '') for c in df.columns]

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        Date TEXT,
        Time TEXT,
        Booking_ID TEXT,
        Booking_Status TEXT,
        Customer_ID TEXT,
        Vehicle_Type TEXT,
        Cancelled_Rides_by_Customer INTEGER,
        Reason_for_cancelling_by_Customer TEXT,
        Cancelled_Rides_by_Driver INTEGER,
        Driver_Cancellation_Reason TEXT,
        Incomplete_Rides INTEGER,
        Incomplete_Rides_Reason TEXT,
        Booking_Value REAL,
        Ride_Distance REAL,
        Driver_Ratings REAL,
        Customer_Rating REAL,
        Payment_Method TEXT
    );
    """

    cursor.execute(create_table_query)

    cursor.execute(f"DELETE FROM {table_name}")

    df.to_sql(table_name, conn, if_exists='append', index=False)

    conn.commit()
    print(f"data inserted successfully")

    print("\n--- first five record ---")
    verification_df = pd.read_sql(f"SELECT * FROM {table_name} LIMIT 5", conn)
    print(verification_df)

    conn.close()


if __name__ == "__main__":
    create_bronze_layer()