import pandas as pd
import sqlite3
import numpy as np
from sqlalchemy import create_engine, text

source_db = 'bronze.db'
target_db = 'gold.db'
source_table = 'dataset_silver'
target_table = 'dataset_gold'


def create_gold_layer():
    conn_source = sqlite3.connect(source_db)
    try:
        df = pd.read_sql(f"SELECT * FROM {source_table}", conn_source)
        print(f"data loaded {len(df)}")
    except Exception as e:
        print(f"data not loaded {e}")
        return
    finally:
        conn_source.close()

    # ------------------------
    # Calculate Revenue_Per_Km
    # ------------------------
    df['Revenue_Per_Km'] = np.where(
        (df['Ride_Distance'] > 0) & (df['Booking_Value'].notnull()),
        df['Booking_Value'] / df['Ride_Distance'],
        None
    )

    df['Revenue_Per_Km'] = df['Revenue_Per_Km'].astype(float).round(2)

    # ------------------------
    # Database Connection
    # ------------------------
    engine = create_engine(f"sqlite:///{target_db}")

    with engine.begin() as conn:

        conn.execute(text(f"DROP TABLE IF EXISTS {target_table}"))

        create_table_query = f"""
        CREATE TABLE {target_table} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            Booking_ID TEXT,
            Customer_ID TEXT NOT NULL,
            Timestamp TEXT,
            Booking_Status TEXT,
            Vehicle_Type TEXT,

            Hour INTEGER,
            Day_of_Week TEXT,
            Month TEXT,

            Booking_Value REAL CHECK (Booking_Value >= 0),
            Ride_Distance REAL CHECK (Ride_Distance >= 0),
            Revenue_Per_Km REAL,
            Payment_Method TEXT,

            Driver_Ratings REAL CHECK (Driver_Ratings >= 0 AND Driver_Ratings <= 5),
            Customer_Rating REAL CHECK (Customer_Rating >= 0 AND Customer_Rating <= 5),

            Unified_Cancellation_Reason TEXT
        );
        """

        conn.execute(text(create_table_query))

    print("gold database created successfully")

    # ------------------------
    # Insert Data (بدون ستون id)
    # ------------------------
    df.to_sql(target_table, engine, if_exists='append', index=False)

    print(f"data stored to '{target_db}' successfully")

    # ------------------------
    # Check sample
    # ------------------------
    with engine.connect() as conn:
        check_df = pd.read_sql(
            f"""
            SELECT id, Booking_ID, Booking_Value, 
                   Ride_Distance, Revenue_Per_Km 
            FROM {target_table} 
            WHERE Revenue_Per_Km IS NOT NULL 
            LIMIT 5
            """,
            conn
        )

    print("\n--- sample data ---")
    print(check_df)


if __name__ == "__main__":
    create_gold_layer()
