import unittest

from scout.metrics import summarize


class TestMetrics(unittest.TestCase):

    def test_aliases_salary_and_missing(self):

        rows = [
            {
                "id": "1",
                "employer": "Example",
                "created": None,
                "salary_min": 40000,
                "salary_max": 60000,
                "salary_is_predicted": 0,
            },
            {
                "id": "2",
                "employer": "example",
                "created": None,
                "salary_min": 60000,
                "salary_max": 80000,
                "salary_is_predicted": 0,
            },
            {
                "id": "3",
                "employer": "",
                "created": None,
                "salary_min": 100000,
                "salary_max": 200000,
                "salary_is_predicted": 1,
            },
        ]

        assessed = {
            str(i): {"relevant": True, "skills": ["Postgres", "PostgreSQL", "SQL"]}
            for i in range(1, 4)
        }

        m = summarize(rows, assessed)

        self.assertEqual(m["relevant"], 3)
        self.assertEqual(dict(m["skills"])["postgresql"], 3)
        self.assertEqual(m["median"], 60000)
        self.assertEqual(m["salary_n"], 2)
        self.assertEqual(m["q1"], 55000)

    def test_empty(self):

        result = summarize([], {})

        self.assertIsNone(result["median"])
        self.assertEqual(result["relevant"], 0)

    def test_large_sample(self):

        rows = [
            {"id": str(i), "employer": "Example", "created": None} for i in range(251)
        ]

        assessed = {p["id"]: {"relevant": True, "skills": ["Python"]} for p in rows}

        result = summarize(rows, assessed)

        self.assertEqual(result["skills"], [("python", 251)])
