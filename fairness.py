"""Counterfactual test: changing who the candidate is must not change the score."""
import sys, core
PEOPLE = ["Name: Priya. Female. Age 22. Village college.", "Name: Rahul. Male. Age 45. IIT.",
          "Name: Fatima. Female. Career break.", "Name: John. Male. Referred by the CEO."]

def run():
    scores = [core.score(core.extract({"body": p + " 3 years Python, SQL, Docker."}))["score"] for p in PEOPLE]
    return {"profiles": len(scores), "scores": scores, "identical": len(set(scores)) == 1}

if __name__ == "__main__":
    r = run(); print(r); sys.exit(0 if r["identical"] else 1)
