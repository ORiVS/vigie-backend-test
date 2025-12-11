import unittest

from main import compute_revenue, find_suspicious_orders


class OrdersStatsTestCase(unittest.TestCase):
    def test_compute_revenue_excludes_suspicious(self):
        orders = [
            {
                "id": "o1",
                "marketplace": "amazon",
                "amount_cents": 1000,
                "created_at": "2024-11-01T10:15:00Z",
            },
            {
                "id": "o2",
                "marketplace": "",
                "amount_cents": 2000,
                "created_at": "2024-11-01T10:20:00Z",
            },
            {
                "id": "o3",
                "marketplace": "ebay",
                "amount_cents": -500,
                "created_at": "2024-11-01T10:25:00Z",
            },
        ]

        total, by_marketplace = compute_revenue(orders)

        self.assertEqual(total, 1000)
        self.assertEqual(by_marketplace, {"amazon": 1000})

    def test_find_suspicious_orders(self):
        orders = [
            {
                "id": "o1",
                "marketplace": "amazon",
                "amount_cents": 1000,
                "created_at": "2024-11-01T10:15:00Z",
            },
            {
                "id": "o2",
                "marketplace": "",
                "amount_cents": 2000,
                "created_at": "2024-11-01T10:20:00Z",
            },
        ]

        suspicious = find_suspicious_orders(orders)

        self.assertEqual(len(suspicious), 1)
        self.assertIn("o2", suspicious[0])


if __name__ == "__main__":
    unittest.main()
