import unittest

from backend.validator import validate_reading


class ValidatorTests(unittest.TestCase):
    def test_valid_sensor_record(self):
        self.assertEqual(
            validate_reading(23.8, 66.1, 17, 399, 911, 12),
            (True, None),
        )

    def test_rejects_non_finite_values(self):
        self.assertFalse(validate_reading(float("nan"), 50, 40)[0])
        self.assertFalse(validate_reading(25, float("inf"), 40)[0])

    def test_rejects_out_of_range_adc(self):
        self.assertFalse(validate_reading(25, 50, 40, 1100, 500, 50)[0])
        self.assertFalse(validate_reading(25, 50, 40, 400, -1, 50)[0])

    def test_rejects_out_of_range_light_index(self):
        self.assertFalse(validate_reading(25, 50, 40, 400, 500, 101)[0])


if __name__ == "__main__":
    unittest.main()
