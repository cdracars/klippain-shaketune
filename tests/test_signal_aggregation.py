import unittest
from unittest import mock

import numpy as np

from shaketune.graph_creators.computations.belts_computation import BeltsComputation
from shaketune.graph_creators.computations.vibrations_computation import VibrationsComputation


class _FakeCalibrationData:
    def __init__(self, label):
        self.label = label
        self.added = []
        self.freq_bins = np.array([0.0, 50.0, 100.0])
        self.psd_sum = np.array([1.0, 2.0, 3.0])

    def add_data(self, other):
        self.added.append(other)

    def get_psd(self, axis='all'):
        return self.psd_sum


class BeltsAggregationTests(unittest.TestCase):
    @mock.patch('shaketune.graph_creators.computations.belts_computation.process_accelerometer_data_compat')
    @mock.patch('shaketune.graph_creators.computations.belts_computation.get_shaper_calibrate_module')
    def test_aggregate_belt_measurements_combines_same_belt_entries(
        self,
        mock_get_shaper_calibrate_module,
        mock_process_accelerometer_data,
    ):
        first_a = _FakeCalibrationData('belt_A_first')
        second_a = _FakeCalibrationData('belt_A_second')
        belt_b = _FakeCalibrationData('belt_B')
        mock_get_shaper_calibrate_module.return_value = (object(), object())
        mock_process_accelerometer_data.side_effect = [first_a, second_a, belt_b]
        computation = BeltsComputation(
            measurements=[
                {'name': 'belt_A_chip1_20240101_000000', 'samples': [(0.0, 0.0, 0.0, 0.0)]},
                {'name': 'belt_A_chip2_20240101_000000', 'samples': [(0.0, 1.0, 1.0, 1.0)]},
                {'name': 'belt_B_chip1_20240101_000000', 'samples': [(0.0, 2.0, 2.0, 2.0)]},
            ],
            kinematics='corexy',
            max_freq=200.0,
            test_params=None,
            max_scale=None,
            st_version='test',
        )

        grouped = computation._aggregate_measurements()

        self.assertEqual(list(grouped.keys()), ['belt_A', 'belt_B'])
        self.assertIs(grouped['belt_A'], first_a)
        self.assertEqual(first_a.added, [second_a])
        self.assertIs(grouped['belt_B'], belt_b)


class VibrationsAggregationTests(unittest.TestCase):
    @mock.patch('shaketune.graph_creators.computations.vibrations_computation.process_accelerometer_data_compat')
    @mock.patch('shaketune.graph_creators.computations.vibrations_computation.get_shaper_calibrate_module')
    def test_aggregate_measurements_combines_duplicate_angle_speed_entries(
        self,
        mock_get_shaper_calibrate_module,
        mock_process_accelerometer_data,
    ):
        first = _FakeCalibrationData('first')
        second = _FakeCalibrationData('second')
        mock_get_shaper_calibrate_module.return_value = (object(), object())
        mock_process_accelerometer_data.side_effect = [first, second]
        computation = VibrationsComputation(
            measurements=[
                {'name': 'vib_an45_00sp100_00_chip1_20240101_000000', 'samples': [(0.0, 0.0, 0.0, 0.0)]},
                {'name': 'vib_an45_00sp100_00_chip2_20240101_000000', 'samples': [(0.0, 1.0, 1.0, 1.0)]},
            ],
            kinematics='corexy',
            accel=3000.0,
            max_freq=200.0,
            motors=None,
            st_version='test',
        )

        grouped = computation._aggregate_measurements()

        self.assertEqual(list(grouped.keys()), [(45.0, 100.0)])
        self.assertIs(grouped[(45.0, 100.0)], first)
        self.assertEqual(first.added, [second])


if __name__ == '__main__':
    unittest.main()