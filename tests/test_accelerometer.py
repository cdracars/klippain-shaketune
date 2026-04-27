import unittest

from shaketune.helpers.accelerometer import Accelerometer


class _FakeResonanceTester:
    accel_chip_names = [
        ('xy', 'adxl345 toolhead'),
        ('xy', 'adxl345 scanner'),
        ('x', 'adxl345 x_only'),
        ('y', 'adxl345 y_only'),
    ]


class _FakePrinter:
    def __init__(self, raw_config=None):
        self._raw_config = raw_config or {}

    def lookup_object(self, name, default=None):
        if name == 'resonance_tester':
            return _FakeResonanceTester()
        if name == 'configfile':
            class _FakeConfigFile:
                status_raw_config = self._raw_config

            return _FakeConfigFile()
        if default is not None:
            return default
        if name != 'resonance_tester':
            raise KeyError(name)
        return _FakeResonanceTester()


class AccelerometerSelectionTests(unittest.TestCase):
    def test_find_axis_accelerometers_returns_all_matching_chips_for_x(self):
        printer = _FakePrinter()

        chips = Accelerometer.find_axis_accelerometers(printer, 'x')

        self.assertEqual(
            chips,
            ['adxl345 toolhead', 'adxl345 scanner', 'adxl345 x_only'],
        )

    def test_find_axis_accelerometers_returns_all_matching_chips_for_y(self):
        printer = _FakePrinter()

        chips = Accelerometer.find_axis_accelerometers(printer, 'y')

        self.assertEqual(
            chips,
            ['adxl345 toolhead', 'adxl345 scanner', 'adxl345 y_only'],
        )

    def test_find_axis_accelerometers_prefers_resonance_tester_accel_chips_config(self):
        printer = _FakePrinter(
            raw_config={
                'resonance_tester': {
                    'accel_chips': 'adxl345 toolhead, adxl345 scanner',
                }
            }
        )

        chips = Accelerometer.find_axis_accelerometers(printer, 'x')

        self.assertEqual(chips, ['adxl345 toolhead', 'adxl345 scanner'])


if __name__ == '__main__':
    unittest.main()