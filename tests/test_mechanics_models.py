import unittest
from research.mechanics_models import (
    assess_mechanics_consistency,
    axial_angle_diff,
    normalize_mechanism,
    stress_intensity_proxy,
)


class MechanicsTests(unittest.TestCase):
    def setUp(self):
        self.damage = {
            'mask_width_px': 100,
            'mask_height_px': 100,
            'threshold': 0.5,
            'crack_detected': True,
            'crack_pixels': 50,
            'crack_area_percent': 0.5,
            'connected_regions_8': 1,
            'bounding_box': {'x': 10, 'y': 10, 'width_px': 20, 'height_px': 20},
            'dominant_orientation_deg': 45.0,
        }

    def test_normalize_mechanism(self):
        self.assertEqual(normalize_mechanism('Diagonal shear cracking'), 'shear')
        self.assertEqual(normalize_mechanism('Flexural bending crack'), 'flexure')
        self.assertEqual(normalize_mechanism('Rebar corrosion'), 'corrosion')
        self.assertEqual(normalize_mechanism('Unrecognized phenomenon'), 'unknown')

    def test_axial_angle_diff(self):
        self.assertAlmostEqual(axial_angle_diff(175.0, 5.0), 10.0)
        self.assertAlmostEqual(axial_angle_diff(0.0, 90.0), 90.0)

    def test_stress_intensity_proxy(self):
        k = stress_intensity_proxy(100.0, 10.0)
        self.assertGreater(k, 15.0)
        with self.assertRaises(ValueError):
            stress_intensity_proxy(-10.0, 10.0)

    def test_shear_orientation_and_fracture_consistent(self):
        res = assess_mechanics_consistency(
            'Diagonal shear cracking',
            self.damage,
            engineering_context={'physical_scale_mm_per_pixel': 0.5},
            structural_context={
                'member_axis_deg': 0.0,
                'stress_range_mpa': 80.0,
                'threshold_delta_k_mpa_sqrt_m': 5.0,
            },
        )
        self.assertEqual(res['canonical_mechanism'], 'shear')
        self.assertEqual(res['orientation_check']['status'], 'consistent')
        self.assertEqual(res['fracture_check']['status'], 'consistent')
        self.assertEqual(res['overall_consistency'], 'consistent')

    def test_flexure_conflicting_orientation(self):
        res = assess_mechanics_consistency(
            'flexure',
            self.damage,
            structural_context={'member_axis_deg': 45.0},
        )
        self.assertEqual(res['orientation_check']['status'], 'conflicting')
        self.assertEqual(res['overall_consistency'], 'conflicting')

    def test_corrosion_nde_check(self):
        res = assess_mechanics_consistency(
            'corrosion',
            self.damage,
            nde_measurements={'half_cell_potential_mv': -410},
        )
        self.assertEqual(res['nde_check']['status'], 'consistent')
        self.assertEqual(res['overall_consistency'], 'consistent')


if __name__ == '__main__':
    unittest.main()
