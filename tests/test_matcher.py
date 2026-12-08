from modules.skill_matcher import extract_skills, calculate_match

def test_extract_skills():
    assert "python" in extract_skills("I use Python and SQL.")

def test_match_score_range():
    score, skills, matched = calculate_match("Python SQL pandas", "Python data role", "python,sql")
    assert 0 <= score <= 100
    assert "python" in matched
