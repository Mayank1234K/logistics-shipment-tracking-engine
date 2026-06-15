import pandas as pd
import json
import os
from datetime import datetime


def process_shipments(order_file, shipment_file):

    orders_df = pd.read_csv(order_file)
    shipments_df = pd.read_csv(shipment_file)

    valid_orders = set(orders_df["order_id"])

    shipment_report = []

    city_stats = {}
    delivered_count = 0
    total_delivery_cost = 0

    for _, row in shipments_df.iterrows():

        order_id = row["order_id"]

        # Invalid Order
        if order_id not in valid_orders:

            shipment_report.append({
                "shipment_id": row["shipment_id"],
                "order_id": order_id,
                "status": "REJECTED",
                "shipping_cost": 0
            })
            continue

        # Invalid Date
        try:
            datetime.strptime(
                str(row["shipment_date"]),
                "%Y-%m-%d"
            )
        except ValueError:

            shipment_report.append({
                "shipment_id": row["shipment_id"],
                "order_id": order_id,
                "status": "REJECTED",
                "shipping_cost": 0
            })
            continue

        # Invalid Shipping Cost
        if float(row["shipping_cost"]) <= 0:

            shipment_report.append({
                "shipment_id": row["shipment_id"],
                "order_id": order_id,
                "status": "REJECTED",
                "shipping_cost": 0
            })
            continue

        shipment_status = str(
            row["shipment_status"]
        ).upper()

        # Ignore Cancelled
        if shipment_status == "CANCELLED":
            continue

        city = row["destination_city"]

        # Analytics only for Delivered
        if shipment_status == "DELIVERED":

            delivered_count += 1

            cost = float(row["shipping_cost"])

            total_delivery_cost += cost

            if city not in city_stats:

                city_stats[city] = {
                    "deliveries": 0,
                    "total_cost": 0
                }

            city_stats[city]["deliveries"] += 1
            city_stats[city]["total_cost"] += cost

        shipment_report.append({

            "shipment_id": row["shipment_id"],
            "order_id": order_id,
            "destination_city": city,
            "shipment_status": shipment_status,
            "shipping_cost": row["shipping_cost"]

        })

    shipment_df = pd.DataFrame(
        shipment_report
    )

    summary = {
        "total_delivered_shipments":
            delivered_count,

        "total_delivery_cost":
            total_delivery_cost,

        "city_summary":
            city_stats
    }

    os.makedirs(
        "outputs",
        exist_ok=True
    )

    shipment_df.to_csv(
        "outputs/shipment_report.csv",
        index=False
    )

    with open(
        "outputs/city_summary.json",
        "w"
    ) as f:

        json.dump(
            summary,
            f,
            indent=4
        )

    return shipment_df, summary


if __name__ == "__main__":

    report, summary = process_shipments(
        "data/logistics_orders.csv",
        "data/logistics_shipments.csv"
    )

    print(report)
    print(summary)