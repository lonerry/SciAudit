import pytest
from scripts.score import compute_metrics
from src.validation import sanitize_prediction

@pytest.mark.parametrize("raw", [{}, {"verdict": "error"}, {"verdict": "warranted", "predicted_eids": ["unseen"]}])
def test_technical_failure_is_not_insufficient(raw):
    with pytest.raises(ValueError, match="Technical failure"):
        sanitize_prediction(raw, "a", {"seen"})

def test_unseen_bid_is_removed():
    result, notes = sanitize_prediction({"verdict":"warranted", "predicted_eids":["seen", "unseen"]}, "a", {"seen"})
    assert result["predicted_eids"] == ["seen"] and notes

def test_missing_prediction_is_rejected():
    with pytest.raises(ValueError, match="missing"):
        compute_metrics([{"instance_id":"a", "verdict":"warranted"}], [])

def test_duplicate_prediction_is_rejected():
    gold = [{"instance_id":"a", "verdict":"warranted"}]
    with pytest.raises(ValueError, match="Duplicate"):
        compute_metrics(gold, gold + gold)
