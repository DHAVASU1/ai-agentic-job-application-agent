from app.services.matching import score_resume_to_job

def test_matching_returns_score_and_keywords():
    result = score_resume_to_job("Python SQL Apache Spark", "Python SQL Spark AWS ETL")
    assert 0 <= result["score"] <= 100
    assert "python" in result["matched_keywords"]
    assert "aws" in result["missing_keywords"]

def test_empty_inputs_are_safe():
    result = score_resume_to_job("", "")
    assert result["score"] == 0
    assert result["total_keywords"] == 0
