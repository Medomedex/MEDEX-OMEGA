import unittest

from medex_engineering.unit_validator import (
    convert,
    compatible,
    validate_unit,
)


class UnitValidatorTests(unittest.TestCase):

    def check_conversion(self, value, src, dst, expected):
        result = convert(value, src, dst)
        self.assertTrue(result["success"])
        self.assertAlmostEqual(
            result["result"], expected, places=7
        )

    def test_length(self):
        self.check_conversion(1000, "mm", "m", 1)

    def test_mass(self):
        self.check_conversion(1000, "g", "kg", 1)

    def test_power(self):
        self.check_conversion(2, "kW", "W", 2000)

    def test_voltage(self):
        self.check_conversion(5000, "mV", "V", 5)

    def test_current(self):
        self.check_conversion(2500, "mA", "A", 2.5)

    def test_resistance(self):
        self.check_conversion(2, "kohm", "ohm", 2000)

    def test_pressure(self):
        self.check_conversion(1, "MPa", "Pa", 1e6)

    def test_area(self):
        self.check_conversion(1, "m**2", "cm**2", 10000)

    def test_volume(self):
        self.check_conversion(1, "m**3", "liter", 1000)

    def test_speed(self):
        self.check_conversion(36, "km/h", "m/s", 10)

    def test_energy(self):
        self.check_conversion(1, "kWh", "J", 3600000)

    def test_temperature_kelvin(self):
        self.check_conversion(0, "degC", "K", 273.15)

    def test_temperature_fahrenheit(self):
        self.check_conversion(32, "degF", "degC", 0)

    def test_flow(self):
        self.check_conversion(
            60, "liter/min", "liter/s", 1
        )

    def test_force(self):
        self.check_conversion(2, "kN", "N", 2000)

    def test_ohms_law_dimensions(self):
        self.assertTrue(compatible("V/ohm", "A"))

    def test_power_dimensions(self):
        self.assertTrue(compatible("V*A", "W"))

    def test_pressure_dimensions(self):
        self.assertTrue(compatible("N/m**2", "Pa"))

    def test_incompatible_dimensions(self):
        self.assertFalse(compatible("kg", "m"))

    def test_invalid_conversion(self):
        self.assertFalse(
            validate_unit(10, "kg", "V")["success"]
        )

    def test_unknown_unit(self):
        self.assertFalse(
            validate_unit(1, "unknownunit", "m")["success"]
        )

    def test_empty_unit(self):
        self.assertFalse(
            validate_unit(1, "", "m")["success"]
        )

    def test_boolean_rejected(self):
        self.assertFalse(
            validate_unit(True, "m", "cm")["success"]
        )

    def test_infinity_rejected(self):
        self.assertFalse(
            validate_unit(float("inf"), "m", "cm")["success"]
        )

    def test_nan_rejected(self):
        self.assertFalse(
            validate_unit(float("nan"), "m", "cm")["success"]
        )

    def test_large_value_rejected(self):
        self.assertFalse(
            validate_unit(1e101, "m", "cm")["success"]
        )


if __name__ == "__main__":
    unittest.main()
