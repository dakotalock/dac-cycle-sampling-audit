from pathlib import Path
from zipfile import ZipFile
import unittest
from audit import audit,pulses,ppm_change

class Tests(unittest.TestCase):
    def test_complete_and_incomplete_edges(self):
        self.assertEqual(pulses([(0,0),(5,4),(10,4),(15,0),(20,4),(25,4)]),
                         [(5,15,True),(20,25,False)])
        self.assertEqual(pulses([(0,0),(5,4),(30,4),(35,0)]),[(5,35,False)])

    def test_blank_window_cannot_turn_into_zero_ppm(self):
        ts=list(range(60,601,60))
        y=[30 if t<180 else 55 for t in ts]
        self.assertEqual(ppm_change(ts,y,180,420),25)
        self.assertIsNone(ppm_change(ts,y,750,950))

    def test_pinned_archive_coverage(self):
        p=Path(__file__).with_name("joule.zip")
        if not p.is_file():
            self.skipTest("Download the source archive to test all recorded rows")
        with ZipFile(p) as f:
            d=audit(f)
        self.assertEqual(d["electrical_rows"],208465)
        self.assertEqual(d["complete_electrical"],864)
        self.assertEqual(d["co2_rows_in_electrical_log"],0)
        self.assertEqual(d["sensor_last_before_electrical"],"2023-11-29 14:18:53")
        self.assertEqual(d["sensor_first_after_electrical"],"2024-01-20 03:18:38")
        self.assertEqual(len(d["other_aranet_exports"]),7)
        self.assertTrue(all(x["co2_rows_in_electrical_log"]==0 for x in d["other_aranet_exports"]))
        self.assertTrue(all(x["scoreable"]==0 and x["late_median_ppm"] is None for x in d["offsets"]))
