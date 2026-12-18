"""Small supervised local text classifier. Training phrases are synthetic and contain no portal data."""
import math
import re
from collections import Counter
from functools import lru_cache

import numpy as np

EXAMPLES = {
    "attendance": [
        "my attendance", "what is my attendance percentage", "show attendance over the last days",
        "how many classes have i attended", "show my absences", "when was i absent",
        "how often was i present", "classes attended", "how many lectures have i missed",
        "attendance summary", "how is our class attendance", "show attendance report for the class",
        "who has the lowest attendance", "attendance this month", "absent days", "attendance history",
    ],
    "target": [
        "how many classes can i miss", "how many classes can i skip", "can i take leave",
        "how many classes should i attend", "classes needed to reach percent attendance",
        "how many more lectures to get to percent", "can i bunk a class", "attendance shortage",
        "how to improve my attendance", "how do i reach attendance target", "attendance needed",
        "what if i miss the next classes", "what if i attend the next classes", "can i miss classes",
        "below percent attendance", "who is below the target", "students below attendance requirement",
        "which subjects are below target", "who is at risk", "how many lectures can i bunk",
    ],
    "marks": [
        "my marks", "how did i score", "show my exam results", "what are my grades",
        "what is my internal score", "external marks", "average marks", "highest and lowest scores",
        "class marks summary", "which subjects are weak", "compare my subjects", "pending scores",
        "who has missing marks", "what subjects should i focus on", "how am i doing academically",
        "exam performance", "strongest subject", "class average", "show my scores",
    ],
    "grade_goal": [
        "what do i need on the final to get percent", "how much should i score for percent",
        "what marks do i need to score percent", "how many marks needed to get percent",
        "marks required to get percent", "external marks needed for percent", "grade target percent",
        "can i get percent in the exam", "score needed for percent", "how to reach percent marks",
        "what score do i need on the external exam", "what do i need for percent in finals",
    ],
    "plan": [
        "make a study plan", "study schedule for days", "help me revise", "prepare for exams",
        "create a revision timetable", "plan my week", "give me a day study plan",
        "how should i study", "suggest a revision plan", "how to prepare for my exam",
        "generate a study routine", "plan revision sessions for my class",
    ],
    "profile": [
        "my cgpa", "what is my grade point average", "gpa", "fee balance",
        "how much do i owe", "unpaid fees", "how much fees are pending", "tuition due",
        "which branch am i in", "show profile", "my roll number", "what year am i in",
        "class size", "how many students in my section", "how many students are enrolled",
    ],
}


def features(message):
    message = re.sub(r"\d+(?:\.\d+)?\s*%", " percent ", message.lower())
    words = re.findall(r"[a-z]+", message)
    ignore = set("a an the my our your i me is are was on of how what which do to in for with can show give please tell about it and at ml cd fca cn".split())
    terms = [w for w in words if w not in ignore]
    counts = Counter(terms)
    for term in terms:
        token = "^" + term + "$"
        for j in range(len(token)-2):
            counts["#"+token[j:j+3]] += .25
    for a, b in zip(terms, terms[1:]):
        counts[a+" "+b] += .8
    return counts


class IntentModel:
    """Ridge regression on normalised word, bigram and character TF-IDF features."""
    def __init__(self):
        self.labels = list(EXAMPLES)
        samples = [(k, features(s)) for k in self.labels for s in EXAMPLES[k]]
        df = Counter(t for _, terms in samples for t in terms)
        self.vocab = {t:(i, 1+math.log((len(samples)+1)/(n+1))) for i,(t,n) in enumerate(df.items())}
        x = np.stack([self.vector(terms) for _,terms in samples])
        y = np.eye(len(self.labels))[[self.labels.index(label) for label,_ in samples]]
        self.weights = x.T @ np.linalg.solve(x @ x.T + .45*np.eye(len(samples)), y)

    def vector(self, terms):
        v = np.zeros(len(self.vocab))
        for term,count in terms.items():
            if term in self.vocab:
                index,idf = self.vocab[term]
                v[index] = idf * count
        return v / max(np.linalg.norm(v), 1e-9)

    def predict(self, text):
        terms = features(text)
        scores = self.vector(terms) @ self.weights
        best = int(scores.argmax())
        if scores[best] < .23 or not any(t in self.vocab and not t.startswith("#") for t in terms):
            return "help"
        return self.labels[best]


@lru_cache(maxsize=1)
def model():
    return IntentModel()
