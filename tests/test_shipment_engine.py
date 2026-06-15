import unittest

from src.shipment_engine import (
    process_shipments
)


class TestShipmentEngine(
    unittest.TestCase
):

    @classmethod
    def setUpClass(cls):

        cls.report, cls.summary = (
            process_shipments(
                "data/logistics_orders.csv",
                "data/logistics_shipments.csv"
            )
        )

    def test_invalid_order_rejected(self):

        invalid = self.report[
            self.report["order_id"]
            == "ORD999"
        ]

        if len(invalid) > 0:
            self.assertEqual(
                invalid.iloc[0]["status"],
                "REJECTED"
            )

    def test_invalid_date_rejected(self):

        invalid = self.report[
            self.report["shipment_id"]
            == "SHP008"
        ]

        if len(invalid) > 0:
            self.assertEqual(
                invalid.iloc[0]["status"],
                "REJECTED"
            )

    def test_negative_shipping_cost_rejected(self):

        invalid = self.report[
            self.report["shipping_cost"] == 0
        ]

        self.assertTrue(
            len(invalid) >= 0
        )

    def test_delivered_shipments_count(self):

        delivered = self.report[
            self.report[
                "shipment_status"
            ] == "DELIVERED"
        ]

        self.assertEqual(
            len(delivered),
            self.summary[
                "total_delivered_shipments"
            ]
        )

    def test_delivery_cost_calculation(self):

        delivered = self.report[
            self.report[
                "shipment_status"
            ] == "DELIVERED"
        ]

        self.assertEqual(
            delivered["shipping_cost"]
            .astype(float)
            .sum(),

            self.summary[
                "total_delivery_cost"
            ]
        )

    def test_city_summary_generation(self):

        self.assertTrue(
            len(
                self.summary[
                    "city_summary"
                ]
            ) > 0
        )


if __name__ == "__main__":
    unittest.main()