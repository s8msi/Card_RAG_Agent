import json
from agent import run_agent

with open("eval_questions.json", "r", encoding = "utf-8") as f:
    EVAL_SET = json.load(f)

def run_evaluation():
    passed = 0
    for item in EVAL_SET:
        question = item["question"]
        expected_keywords = item["expected_keywords"]
        answer, _ = run_agent(question, previous_interaction_id = None, verbose = False)
        answer_lower = answer.lower()
        matched = [kw for kw in expected_keywords if kw.lower() in answer_lower]
        is_pass = len(matched) == len(expected_keywords)
        print(f"{'PASS' if is_pass else 'FAIL'}: {question}")
        if is_pass:
            passed += 1
    print(f"\nScore: {passed}/{len(EVAL_SET)}")

if __name__ == "__main__":
    run_evaluation()