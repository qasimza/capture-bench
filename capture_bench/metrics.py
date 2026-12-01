"""Metrics from docs/evaluation_plan.md that can be computed from a run's logs."""

from typing import Any, Dict, List, Optional

from capture_bench.types import RunResult


def mean(values: List[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


def response_conciseness(messages: List[Dict[str, Any]]) -> Optional[float]:
    """Response Conciseness (RC): average words per agent message sent to the user.

    Messages that carry a tool call are not sent to the user, so they are not counted.
    Returns None if the agent never spoke to the user.
    """
    spoken = [
        m["content"]
        for m in messages
        if m.get("role") == "assistant" and not m.get("tool_calls") and isinstance(m.get("content"), str)
    ]
    if not spoken:
        return None
    return sum(len(text.split()) for text in spoken) / len(spoken)


def pass_hat_k(results: List[RunResult]) -> float:
    """Consistency Score (pass^k): percentage of tasks that succeeded in every trial."""
    passed_every_trial: Dict[int, bool] = {}
    for r in results:
        passed_every_trial[r.task_index] = passed_every_trial.get(r.task_index, True) and r.reward == 1
    return 100 * sum(passed_every_trial.values()) / len(passed_every_trial)


def summarize(results: List[RunResult]) -> Dict[str, Optional[float]]:
    """Aggregate each metric over all task attempts in a run."""
    # A rollout that raised an error has no cost or conciseness logged, so it is left out of those averages
    costed = [r for r in results if "agent_cost" in r.info]
    conciseness = [
        r.info["response_conciseness"] for r in results if r.info.get("response_conciseness") is not None
    ]
    return {
        "average_reward": mean([r.reward for r in results]),
        "average_element_score": mean([r.info.get("judge", {}).get("score", 0.0) for r in results]),
        "pass_hat_k": pass_hat_k(results),
        "response_conciseness": mean(conciseness),
        "cost_per_task": mean([r.info["agent_cost"] for r in costed]),
        "cost_per_successful_task": mean([r.info["agent_cost"] for r in costed if r.reward == 1]),
    }
