import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hostel_checker import (ALLOW,DENY,REVIEW,NOT,AND,OR,decide,resident,visitor,
                            crowded_from_sensors,run_tests,consistency_check)

class LogicTests(unittest.TestCase):
    def test_not(self):
        self.assertIs(NOT(None),None); self.assertIs(NOT(True),False); self.assertIs(NOT(False),True)
    def test_and_or_unknown(self):
        self.assertIs(AND(False,None),False); self.assertIs(AND(True,None),None)
        self.assertIs(OR(True,None),True); self.assertIs(OR(False,None),None)
    def test_resident_allowed(self): self.assertEqual(decide(resident()).verdict,ALLOW)
    def test_visitor_allowed(self): self.assertEqual(decide(visitor()).verdict,ALLOW)
    def test_banned_denied(self): self.assertEqual(decide(resident(BAN=True)).verdict,DENY)
    def test_unknown_requires_review(self): self.assertEqual(decide(visitor(HST=None)).verdict,REVIEW)
    def test_sensor_threshold(self):
        self.assertTrue(crowded_from_sensors(1,1001))
        self.assertFalse(crowded_from_sensors(1,1000))
        self.assertFalse(crowded_from_sensors(0,1400))
    def test_all_scenarios(self): self.assertTrue(run_tests())
    def test_consistency(self): self.assertTrue(consistency_check())

if __name__ == "__main__": unittest.main()
