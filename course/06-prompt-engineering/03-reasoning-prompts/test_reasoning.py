from reasoning import cot_prompt, extract_answer, self_consistency

SAMPLES = [
    "There are 3 laptops per desk and 4 desks, so 12 laptops. Answer: 12",
    "4 desks times 3 is 12.\nAnswer: 12.",
    "3 + 4 = 7. Answer: 7",
    "Each desk has 3. Four desks: 12 in total.\nanswer: 12",
    "I am not sure.",
]


def test_prompt_requires_answer_line():
    prompt = cot_prompt("How many laptops?")
    assert "Answer: <answer>" in prompt and prompt.endswith("Problem: How many laptops?\n")


def test_extract_answer_uses_last_answer_line():
    assert extract_answer("Answer: 5\nWait, recount.\nAnswer: 6") == "6"
    assert extract_answer("no final line") is None
    assert extract_answer("Answer: Paris.") == "paris"


def test_majority_vote_with_agreement():
    vote = self_consistency(SAMPLES)
    assert vote.answer == "12"
    assert vote.valid_samples == 4
    assert vote.agreement == 0.75


def test_tie_breaks_by_first_appearance_and_empty_case():
    assert self_consistency(["Answer: a", "Answer: b"]).answer == "a"
    assert self_consistency(["nothing"]).answer is None
