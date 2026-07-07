import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from evaluate_trajectories import score_trajectory


def test_successful_trajectory_scores_higher_than_failed():
    weights = {
        "trajectory_success": 0.45,
        "trajectory_efficiency": 0.25,
        "trajectory_recovery": 0.15,
        "trajectory_final_answer": 0.15,
    }
    good = {"steps": [{}, {}], "success": True, "max_steps": 4, "final_answer": "选择该回答，因为它覆盖关键概念。"}
    bad = {"steps": [{}], "success": False, "max_steps": 4, "final_answer": "还可以"}
    assert score_trajectory(good, weights)["trajectory_score"] > score_trajectory(bad, weights)["trajectory_score"]
