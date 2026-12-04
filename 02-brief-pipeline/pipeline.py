"""Multi-agent pipeline: record -> research -> analysis -> synthesis -> HTML brief (to print as PDF).

Agents are plain functions, so a real LLM client can replace the stubs. Features shown:
- budget guard (stop before the quota is exhausted), human review status,
- restart from any stage ("regenerate"), cap of facts per category.
"""
import html, json
from dataclasses import dataclass, field

STAGES = ["research", "analysis", "synthesis"]
MAX_FACTS_PER_CATEGORY = 3


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Budget:
    limit: float
    spent: float = 0.0
    stop_ratio: float = 0.9

    def charge(self, cost: float):
        if self.spent + cost > self.limit * self.stop_ratio:
            raise BudgetExceeded(f"stopped at {self.spent:.2f}/{self.limit:.2f}")
        self.spent += cost


@dataclass
class Job:
    record: dict
    state: dict = field(default_factory=dict)
    status: str = "pending"          # pending -> to_review -> blocked
    done: list = field(default_factory=list)


def research(job, llm):
    job.state["facts"] = llm(f"facts about {job.record['company']}")


def analysis(job, llm):
    by_cat = {}
    for cat, fact in job.state["facts"]:
        by_cat.setdefault(cat, [])
        if len(by_cat[cat]) < MAX_FACTS_PER_CATEGORY:       # keeps the document short
            by_cat[cat].append(fact)
    job.state["analysis"] = by_cat


def synthesis(job, llm):
    job.state["summary"] = llm("summary") + f" ({sum(map(len, job.state['analysis'].values()))} facts)"


FUNCS = {"research": research, "analysis": analysis, "synthesis": synthesis}
COST = {"research": 0.10, "analysis": 0.02, "synthesis": 0.05}


def run(job: Job, llm, budget: Budget, start: str = "research") -> Job:
    for stage in STAGES[STAGES.index(start):]:
        try:
            budget.charge(COST[stage])
        except BudgetExceeded as e:
            job.status = "blocked"; job.state["reason"] = str(e)
            return job
        FUNCS[stage](job, llm)
        job.done.append(stage)
    job.status = "to_review"                                  # a human validates before sending
    return job


def render(job: Job) -> str:
    rows = "".join(f"<h3>{html.escape(c)}</h3><ul>" + "".join(f"<li>{html.escape(f)}</li>" for f in fs) + "</ul>"
                   for c, fs in job.state["analysis"].items())
    return (f"<h1>Brief: {html.escape(job.record['company'])}</h1><p>{html.escape(job.state['summary'])}</p>"
            f"{rows}<p><em>Status: {job.status}</em></p>")


def fake_llm(prompt: str):
    if prompt.startswith("facts"):
        return [("Economy", f"fact {i}") for i in range(5)] + [("Technology", "uses cloud")]
    return "Synthetic summary"


if __name__ == "__main__":
    job = run(Job({"company": "Example Corp"}), fake_llm, Budget(limit=1.0))
    print(render(job)); print(json.dumps({"status": job.status, "done": job.done}))
