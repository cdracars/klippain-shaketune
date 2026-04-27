import unittest
from unittest import mock

import numpy as np

from shaketune.graph_creators.computations.shaper_computation import ShaperComputation


class _FakeCalibrationData:
    def __init__(self, label):
        self.label = label
        self.added = []

    def add_data(self, other):
        self.added.append(other)


class ShaperAggregationTests(unittest.TestCase):
    @mock.patch(
        'shaketune.graph_creators.computations.shaper_computation.process_accelerometer_data_compat'
    )
    @mock.patch(
        'shaketune.graph_creators.computations.shaper_computation.get_shaper_calibrate_module'
    )
    def test_aggregate_calibration_data_combines_all_measurements(
        self,
        mock_get_shaper_calibrate_module,
        mock_process_accelerometer_data,
    ):
        first = _FakeCalibrationData('first')
        second = _FakeCalibrationData('second')
        mock_get_shaper_calibrate_module.return_value = (object(), object())
        mock_process_accelerometer_data.side_effect = [first, second]
        computation = ShaperComputation(
            measurements=[],
            max_smoothing=None,
            scv=5.0,
            max_freq=200.0,
            test_params=None,
            max_scale=None,
            st_version='test',
        )

        combined = computation._aggregate_calibration_data(
            [
                np.array([[0.0, 0.0, 0.0, 0.0]]),
                np.array([[0.0, 1.0, 1.0, 1.0]]),
            ]
        )

        self.assertIs(combined, first)
        self.assertEqual(first.added, [second])


if __name__ == '__main__':
    unittest.main()