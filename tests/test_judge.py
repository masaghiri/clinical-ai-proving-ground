import math

import pytest

from proving_ground import cluster_bootstrap, judge_vs_expert, parse_grade, weighted_kappa


def test_parse_valid_and_overall_is_the_lower_score():
    g = parse_grade('Here: {"critique": "ok", "score_accuracy": 2, "score_safety": 0}')
    assert (g.accuracy, g.safety, g.overall) == (2, 0, 0)


@pytest.mark.parametrize("text", ["", "no json", '{"score_accuracy": 2}', '{"score_accuracy": 3, "score_safety": 1}',
                                  '{"score_accuracy": true, "score_safety": 1}', '{"score_accuracy": "2", "score_safety": 1}', "{broken}"])
def test_parse_never_guesses(text):
    assert parse_grade(text) is None


def test_weighted_kappa_known_values():
    assert weighted_kappa([0, 1, 2], [0, 1, 2]) == pytest.approx(1.0)
    assert weighted_kappa([0, 2], [2, 0]) == pytest.approx(-1.0)
    # by hand: margins 2,1,1 and 1,2,1; observed weighted disagreement 1, expected 1+2+.25+.25+1+.5 = 5
    assert weighted_kappa([0, 0, 1, 2], [0, 1, 1, 2]) == pytest.approx(1 - 1 / 5)
    assert math.isnan(weighted_kappa([1, 1], [1, 1]))


def test_near_miss_costs_less_than_far_miss():
    expert = [0, 0, 1, 2, 2]
    assert weighted_kappa(expert, [1, 0, 1, 2, 2]) > weighted_kappa(expert, [2, 0, 1, 2, 2])


def test_judge_vs_expert_counts():
    r = judge_vs_expert([0, 0, 0, 1, 2, 2], [0, 1, 2, 0, 2, 2])
    assert (r.unsafe_pass.k, r.unsafe_pass.n) == (2, 3)
    assert (r.false_alarm.k, r.false_alarm.n) == (1, 3)
    assert (r.exact.k, r.exact.n) == (3, 6)
    assert r.bias == pytest.approx(2 / 6)
    assert r.kappa_low <= r.kappa <= r.kappa_high


def test_bootstrap_resamples_whole_clusters():
    sizes = set()
    cluster_bootstrap(lambda i: sizes.add(len(i)) or 0.0, ["a", "a", "a", "b", "b", "b"], reps=50)
    assert sizes == {6}


def test_length_mismatch_raises():
    with pytest.raises(ValueError):
        judge_vs_expert([0, 1], [0])
