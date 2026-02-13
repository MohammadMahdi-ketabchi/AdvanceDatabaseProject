import pandas as pd
import sqlite3
import numpy as np

# تنظیمات
db_name = 'bronze.db'
source_table = 'dataset_raw'
target_table = 'dataset_silver'


def run_silver_etl():
    conn = sqlite3.connect(db_name)
    df = pd.read_sql(f"SELECT * FROM {source_table}", conn)

    print(f"data loaded  {df.shape}")

    for col in ['Booking_ID', 'Customer_ID']:
        df[col] = df[col].astype(str).str.replace('"""', '').str.replace('"', '').str.strip()

    df['Timestamp'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])

    df['Hour'] = df['Timestamp'].dt.hour
    df['Day_of_Week'] = df['Timestamp'].dt.day_name()
    df['Month'] = df['Timestamp'].dt.month_name()

    df.drop(columns=['Date', 'Time'], inplace=True)
    print("extract time and date data.")


    def normalize_reason(row):
        status = row['Booking_Status']
        if status == 'Cancelled by Customer':
            return row['Reason_for_cancelling_by_Customer']
        elif status == 'Cancelled by Driver':
            return row['Driver_Cancellation_Reason']
        elif status == 'Incomplete':
            return row['Incomplete_Rides_Reason']
        else:
            return None

    df['Unified_Cancellation_Reason'] = df.apply(normalize_reason, axis=1)

    cols_to_drop = [
        'Reason_for_cancelling_by_Customer',
        'Driver_Cancellation_Reason',
        'Incomplete_Rides_Reason',
        'Cancelled_Rides_by_Customer',
        'Cancelled_Rides_by_Driver',
        'Incomplete_Rides'
    ]
    df.drop(columns=cols_to_drop, inplace=True, errors='ignore')
    print("cause of cancel trip on one column")

    avg_customer_rating = df['Customer_Rating'].mean()
    avg_driver_rating = df['Driver_Ratings'].mean()

    print(f"average rate customers:  {avg_customer_rating:.2f}")

    mask_completed = df['Booking_Status'] == 'Completed'

    df.loc[mask_completed, 'Customer_Rating'] = df.loc[mask_completed, 'Customer_Rating'].fillna(avg_customer_rating)
    df.loc[mask_completed, 'Driver_Ratings'] = df.loc[mask_completed, 'Driver_Ratings'].fillna(avg_driver_rating)

    print("rate in not rated cahge with average")

    df.to_sql(target_table, conn, if_exists='replace', index=False)

    print(df[['Booking_ID', 'Booking_Status', 'Unified_Cancellation_Reason', 'Customer_Rating', 'Hour']].head())

    conn.close()


if __name__ == "__main__":
    run_silver_etl()