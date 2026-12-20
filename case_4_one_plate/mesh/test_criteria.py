"""Regression tests for the 10% grid-independence selection rule."""
import unittest
from report import selection, TOLERANCE, cases


def converged(dp):
    return {'converged': True, 'mean_dp_Pa': float(dp)}


def failed(dp):
    return {'converged': False, 'mean_dp_Pa': float(dp)}


class SelectionTests(unittest.TestCase):
    def test_tolerance_is_ten_percent(self):
        self.assertEqual(TOLERANCE, 0.10)

    def test_exact_ten_percent_passes_and_coarsest_eligible_is_chosen(self):
        status = {'G1': converged(1100.0), 'G2': converged(1099.0),
                  'G3': converged(1050.0), 'G4': converged(950.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertAlmostEqual(errors['G1'], 0.10, places=15)
        self.assertLessEqual(errors['G1'], TOLERANCE + 1e-12)
        self.assertEqual(chosen, 'G1')

    def test_just_above_tolerance_fails(self):
        status = {'G1': converged(1100.0 + 1e-6), 'G2': converged(1099.0),
                  'G3': converged(1050.0), 'G4': converged(950.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertGreater(errors['G1'], TOLERANCE)
        self.assertEqual(chosen, 'G2')

    def test_unconverged_intermediate_excludes_itself_and_all_coarser(self):
        status = {'G1': converged(1100.0), 'G2': converged(1050.0),
                  'G3': failed(1000.0), 'G4': converged(950.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertNotIn('G3', errors)
        self.assertEqual(chosen, 'G4')

    def test_unconverged_second_coarsest_cannot_be_skipped(self):
        status = {'G1': converged(1100.0), 'G2': failed(1000.0),
                  'G3': converged(1050.0), 'G4': converged(950.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertNotIn('G2', errors)
        self.assertEqual(chosen, 'G3')

    def test_missing_intermediate_also_blocks_coarser_candidate(self):
        status = {'G1': converged(1100.0), 'G3': converged(1050.0),
                  'G4': converged(950.0), 'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertEqual(chosen, 'G3')

    def test_only_reference_within_tolerance_is_not_enough(self):
        status = {'G1': converged(1300.0), 'G2': converged(1250.0),
                  'G3': converged(1200.0), 'G4': converged(1150.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertEqual(set(errors), set(cases))
        self.assertIsNone(chosen)

    def test_failed_reference_blocks_any_verdict(self):
        status = {'G1': converged(1000.0), 'G2': converged(1000.0),
                  'G3': converged(1000.0), 'G4': converged(1000.0),
                  'G5': failed(900.0)}
        errors, chosen = selection(status)
        self.assertEqual(errors, {})
        self.assertIsNone(chosen)

    def test_finer_failed_grid_blocks_coarser_even_if_coarser_matches(self):
        status = {'G1': converged(1000.0), 'G2': converged(1000.0),
                  'G3': converged(1000.0), 'G4': converged(1000.0),
                  'G5': converged(1200.0)}
        errors, chosen = selection(status)
        self.assertIsNone(chosen)

    def test_finest_nonreference_unconverged_yields_no_choice(self):
        status = {'G1': converged(1000.0), 'G2': converged(1000.0),
                  'G3': converged(1000.0), 'G4': failed(1000.0),
                  'G5': converged(1000.0)}
        errors, chosen = selection(status)
        self.assertIsNone(chosen)
        self.assertNotIn('G4', errors)


if __name__ == '__main__':
    unittest.main(verbosity=2)
