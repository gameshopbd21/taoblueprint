import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mechanism import (
    AlphaPool,
    Miner,
    consensus_scores,
    distribute_emissions,
    health_flags,
    normalize_weights,
    run_demo,
    score_miner,
)

W = {"quality": 45, "grounding": 25, "latency": 15, "uptime": 10, "cost": 5}


class TestMechanism(unittest.TestCase):
    def test_weights_normalize(self):
        self.assertAlmostEqual(sum(normalize_weights(W).values()), 1.0)
        self.assertAlmostEqual(sum(normalize_weights({}).values()), 1.0)

    def test_grounding_beats_copycat(self):
        honest = Miner("Honest", 0.92, 0.88, 0.70, 0.97, 0.55)
        copycat = Miner("CopyCat", 0.92, 0.18, 0.70, 0.90, 0.66)
        self.assertGreater(score_miner(honest, W), score_miner(copycat, W))

    def test_lazy_miner_scores_low(self):
        lazy = Miner("Lazy", 0.28, 0.15, 0.95, 0.80, 0.98)
        good = Miner("Good", 0.85, 0.80, 0.70, 0.95, 0.55)
        self.assertLess(score_miner(lazy, W), score_miner(good, W))

    def test_outlier_validator_is_clipped(self):
        miners = [Miner("A", 0.8, 0.8, 0.8, 0.8, 0.8),
                  Miner("B", 0.5, 0.5, 0.5, 0.5, 0.5)]
        honest_views = [[0.8, 0.5]] * 6
        rogue_views = honest_views + [[0.1, 1.0]]  # rogue boosts B, tanks A
        scores = consensus_scores(miners, W, rogue_views)
        self.assertGreater(scores[0], scores[1])

    def test_emission_split(self):
        miners = [Miner("A", 1, 1, 1, 1, 1), Miner("B", 0, 0, 0, 0, 0)]
        split = distribute_emissions(miners, [1.0, 0.0], 100.0)
        self.assertAlmostEqual(split["miners"], 41.0)
        self.assertAlmostEqual(split["validators"], 41.0)
        self.assertAlmostEqual(split["owner"], 18.0)
        self.assertAlmostEqual(miners[0].earned, 41.0)
        self.assertAlmostEqual(miners[1].earned, 0.0)

    def test_alpha_pool_price_rises_with_stake(self):
        pool = AlphaPool()
        start = pool.price
        received = pool.stake(100.0)
        self.assertGreater(pool.price, start)
        self.assertGreater(received, 0)

    def test_health_flags(self):
        bad = {"quality": 10, "grounding": 2, "latency": 40, "uptime": 8, "cost": 40}
        flags = health_flags(bad, top_share=0.5)
        self.assertTrue(any("LOW_GROUNDING" in f for f in flags))
        self.assertTrue(any("CONCENTRATION" in f for f in flags))

    def test_demo_runs_and_honest_miner_wins(self):
        result = run_demo()
        self.assertEqual(result["leaderboard"][0]["miner"], "NovaMiner")
        names = [row["miner"] for row in result["leaderboard"]]
        self.assertLess(names.index("NovaMiner"), names.index("CopyCat"))
        self.assertGreater(result["alpha_price_end"], result["alpha_price_start"])


if __name__ == "__main__":
    unittest.main()
