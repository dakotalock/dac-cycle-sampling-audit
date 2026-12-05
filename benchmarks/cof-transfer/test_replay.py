import unittest
from replay import area, max_phase_error


class ReplayTests(unittest.TestCase):
    def test_constant_deficit(self):
        self.assertEqual(max_phase_error([390]*21,10,400),0)

    def test_identical_grid(self):
        self.assertEqual(max_phase_error([400,399,390],1,400),0)

    def test_morrow_pulse(self):
        y=[400-100*max(0,1-abs(t-45)/2) for t in range(101)]
        self.assertEqual(area(y,range(101),400),200)
        self.assertEqual(max_phase_error(y,10,400),4)

    def test_reference_shift(self):
        self.assertEqual(area([390]*12, [0,3,11], 410)
                         -area([390]*12,[0,3,11],400),110)
