"""Forward-chaining inference engine.

One cycle: match every unfired rule against working memory, select the most
specific rule that holds, execute it. When no rule holds, acquire the single
missing fact that brings a rule closest to firing -- which is why the system
only ever asks relevant questions.
"""

import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "rules.yaml"
GOAL = "diagnostic"


@dataclass(frozen=True)
class Rule:
    id: str
    premises: dict
    conclusions: dict
    because: str


@dataclass
class Step:
    """One firing, kept for the explanation."""
    rule: Rule
    matched: dict


@dataclass
class Stats:
    cycles: int = 0
    matches: int = 0
    fired: int = 0
    questions: int = 0
    inferred: int = 0
    seconds: float = 0.0


class KnowledgeBase:
    def __init__(self, questions, diagnostics, rules):
        self.questions = questions
        self.diagnostics = diagnostics
        self.rules = rules

    @classmethod
    def load(cls, path=DEFAULT_PATH):
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        rules = [Rule(r["id"], r["if"], r["then"], r["because"]) for r in data["rules"]]
        return cls(data["questions"], data["diagnostics"], rules)

    def label(self, diagnostic):
        return self.diagnostics.get(diagnostic, {}).get("label", diagnostic)

    def action(self, diagnostic):
        return self.diagnostics.get(diagnostic, {}).get("action", "")


class Engine:
    def __init__(self, knowledge, source):
        self.knowledge = knowledge
        self.source = source
        self.facts = {}
        self.history = []
        self.asked = []
        self.fired = set()
        self.stats = Stats()

    def run(self):
        """Chain until a diagnosis is reached or nothing else can be deduced."""
        start = time.perf_counter()
        while GOAL not in self.facts:
            self.stats.cycles += 1
            rule = self._select()
            if rule is not None:
                self._execute(rule)
            elif not self._acquire():
                break
        self.stats.seconds = time.perf_counter() - start
        return self.facts.get(GOAL)

    def _select(self):
        """The most specific rule whose premises all hold."""
        ready = []
        for rule in self._unfired():
            self.stats.matches += 1
            if self._holds(rule):
                ready.append(rule)
        return max(ready, key=lambda rule: len(rule.premises), default=None)

    def _holds(self, rule):
        return all(self.facts.get(name) == value for name, value in rule.premises.items())

    def _acquire(self):
        """Ask for the fact that leaves the fewest premises unknown."""
        candidates = []
        for rule in self._unfired():
            if not self._compatible(rule):
                continue
            missing = [name for name in rule.premises if name not in self.facts]
            askable = [name for name in missing if name in self.knowledge.questions]
            if askable:
                candidates.append((len(missing), askable[0]))

        if not candidates:
            return False

        _, name = min(candidates, key=lambda candidate: candidate[0])
        self.facts[name] = self.source.value_of(name, self.knowledge.questions[name])
        self.stats.questions += 1
        self.asked.append(name)
        return True

    def _compatible(self, rule):
        """No known fact contradicts the rule yet."""
        return all(self.facts[name] == value
                   for name, value in rule.premises.items() if name in self.facts)

    def _execute(self, rule):
        self.history.append(Step(rule, {name: self.facts[name] for name in rule.premises}))
        self.fired.add(rule.id)
        self.stats.fired += 1
        for name, value in rule.conclusions.items():
            self.facts[name] = value
            self.stats.inferred += 1

    def _unfired(self):
        return [rule for rule in self.knowledge.rules if rule.id not in self.fired]
