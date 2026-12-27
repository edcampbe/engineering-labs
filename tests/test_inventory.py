import unittest
from itertools import permutations

import pandas as pd

from src.inventory import deliver, generate, select_latest


class InventoryTests(unittest.TestCase):
    def test_replay(self):
        events = pd.DataFrame({"asset": [1]*4, "revision": [41,43,43,42],
                               "arrival": [1,2,3,4], "retired": [False,True,True,False]})
        for order in permutations(range(4)):
            replay = events.iloc[list(order)]
            self.assertTrue(select_latest(replay, "revision").loc[1, "retired"])
            self.assertFalse(select_latest(replay, "arrival").loc[1, "retired"])

    def test_equal_times(self):
        events = pd.DataFrame({"asset": [2,2,2], "revision": [2,3,1],
                               "arrival": [4,5,5], "observed": [3,3,3]})
        self.assertEqual(select_latest(events, "observed").loc[2, "revision"], 1)

    def test_retry_identity(self):
        a = deliver(generate(100))
        pd.testing.assert_frame_equal(a, deliver(generate(100)))
        self.assertEqual(len(a), 1100)
        self.assertEqual(len(a.drop(columns="arrival").drop_duplicates()), 1000)

    def test_clock_reset(self):
        events = deliver(generate(100), 0, 0, True)
        self.assertEqual((select_latest(events, "observed").revision == 9).sum(), 5)
        self.assertTrue((select_latest(events, "revision").revision == 10).all())
