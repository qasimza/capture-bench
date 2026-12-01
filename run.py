import argparse
import json
import os
import random
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List, Optional

from dotenv import load_dotenv

load_dotenv()

from capture_bench.metrics import summarize
from capture_bench.rollout import run_rollout
from capture_bench.tasks import TASKS
from capture_bench.types import RunResult


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the photography benchmark")
    parser.add_argument("--model", default="claude-opus-5-5", help="The agent model")
    parser.add_argument("--model-provider", default="anthropic")
    parser.add_argument("--user-model", default="claude-sonnet-5-5", help="The user simulator model")
    parser.add_argument("--user-model-provider", default="anthropic")
    parser.add_argument("--judge-model", default="claude-opus-5-5", help="The model that grades plans")
    parser.add_argument("--judge-model-provider", default="anthropic")
    parser.add_argument("--task-ids", type=int, nargs="+", help="Indexes into TASKS to run (default: all)")
    parser.add_argument("--num-trials", type=int, default=5, help="Runs per task")
    parser.add_argument("--seed", type=int, default=0, help="Seed for the task order within each trial")
    parser.add_argument("--max-concurrency", type=int, default=1, help="Number of tasks to run in parallel")
    parser.add_argument("--log-dir", default="results")
    return parser.parse_args()


def build_jobs(idxs: List[int], num_trials: int, seed: int) -> List[tuple[int, int]]:
    """(trial, task index) pairs. The task order is shuffled within each trial, the same way for a given seed."""
    rng = random.Random(seed)
    jobs: List[tuple[int, int]] = []
    for trial in range(num_trials):
        order = list(idxs)
        rng.shuffle(order)
        jobs += [(trial, idx) for idx in order]
    return jobs


def fmt(value: Optional[float], template: str) -> str:
    return "n/a" if value is None else template.format(value)


def display_metrics(results: List[RunResult]) -> None:
    num_trials = len({r.trial for r in results})
    summary = summarize(results)
    print(f"\n🏆 Average reward: {summary['average_reward']}")
    print(f"📊 Average element score: {summary['average_element_score']:.2f}")
    print(f"📈 Pass^k (k={num_trials}): {summary['pass_hat_k']:.1f}% of tasks passed in every trial")
    conciseness = fmt(summary["response_conciseness"], "{:.1f}")
    cost = fmt(summary["cost_per_task"], "${:.4f}")
    successful_cost = fmt(summary["cost_per_successful_task"], "${:.4f}")
    print(f"💬 Response conciseness: {conciseness} words per agent message (10-20 is ideal)")
    print(f"💰 Agent cost per task: {cost} (all attempts), {successful_cost} (successful only)")


def main() -> None:
    args = parse_args()
    idxs = args.task_ids or list(range(len(TASKS)))
    os.makedirs(args.log_dir, exist_ok=True)
    time_str = datetime.now().strftime("%m%d%H%M%S")
    out_path = f"{args.log_dir}/{args.model.split('/')[-1]}_user-{args.user_model}_{time_str}.json"
    print(f"Running tasks {idxs} x {args.num_trials} trial(s), seed {args.seed}")

    def _run(job: tuple[int, int]) -> RunResult:
        trial, idx = job
        print(f"Running task {idx} ({TASKS[idx].name}), trial {trial}")
        try:
            res = run_rollout(
                task=TASKS[idx],
                model=args.model,
                provider=args.model_provider,
                user_model=args.user_model,
                user_provider=args.user_model_provider,
                judge_model=args.judge_model,
                judge_provider=args.judge_model_provider,
            )
            result = RunResult(task_index=idx, trial=trial, **res)
        except Exception as e:
            result = RunResult(
                task_index=idx,
                trial=trial,
                reward=0.0,
                info={"error": str(e), "traceback": traceback.format_exc()},
                traj=[],
            )
        status = "✅" if result.reward == 1 else "❌"
        score = result.info.get("judge", {}).get("score", 0.0)
        print(status, f"task {idx} ({TASKS[idx].name}) score {score:.2f}", result.info.get("error", ""))
        for verdict in result.info.get("judge", {}).get("elements", []):
            print("   ", "✔" if verdict["passed"] else "✘", verdict["element"], "—", verdict["reason"])
        return result

    jobs = build_jobs(idxs, args.num_trials, args.seed)
    with ThreadPoolExecutor(max_workers=args.max_concurrency) as executor:
        results = list(executor.map(_run, jobs))

    display_metrics(results)
    with open(out_path, "w") as f:
        json.dump([r.model_dump() for r in results], f, indent=2)
    print(f"\n📄 Results saved to {out_path}")


if __name__ == "__main__":
    main()
