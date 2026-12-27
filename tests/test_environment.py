import unittest

from backend.environment import analyze_environment, build_ai_prompt


class EnvironmentTests(unittest.TestCase):
    def test_soil_classification_boundaries(self):
        self.assertEqual(analyze_environment(25, 45, 15, 50)["soil_status"], "DRY")
        self.assertEqual(analyze_environment(25, 45, 16, 50)["soil_status"], "DRYISH")
        self.assertEqual(analyze_environment(25, 45, 35, 50)["soil_status"], "DRYISH")
        self.assertEqual(analyze_environment(25, 45, 36, 50)["soil_status"], "MOIST")
        self.assertEqual(analyze_environment(25, 45, 70, 50)["soil_status"], "MOIST")
        self.assertEqual(analyze_environment(25, 45, 71, 50)["soil_status"], "WET")

    def test_light_classification_boundaries(self):
        self.assertEqual(analyze_environment(25, 45, 50, 20)["light_status"], "DARK")
        self.assertEqual(analyze_environment(25, 45, 50, 21)["light_status"], "DIM")
        self.assertEqual(analyze_environment(25, 45, 50, 40)["light_status"], "DIM")
        self.assertEqual(analyze_environment(25, 45, 50, 41)["light_status"], "MODERATE")
        self.assertEqual(analyze_environment(25, 45, 50, 70)["light_status"], "MODERATE")
        self.assertEqual(analyze_environment(25, 45, 50, 71)["light_status"], "BRIGHT")

    def test_light_does_not_change_overall_status(self):
        dark = analyze_environment(25, 45, 50, 0)
        bright = analyze_environment(25, 45, 50, 100)
        self.assertEqual(dark["overall_status"], "NORMAL")
        self.assertEqual(bright["overall_status"], "NORMAL")

    def test_prompt_labels_relative_measurements_correctly(self):
        env = analyze_environment(25, 45, 50, 20)
        prompt = build_ai_prompt(env)
        self.assertIn("not a lux measurement", prompt.lower())
        self.assertIn("universal soil-water percentage", prompt.lower())


if __name__ == "__main__":
    unittest.main()
