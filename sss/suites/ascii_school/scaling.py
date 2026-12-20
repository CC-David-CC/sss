"""Planning bounds for larger SSS studies. No fitted learning curve."""

import argparse
import json
from math import ceil, log


def plan(skills, examples=2048, steps=10, confidence=0.95, target=0.99):
    if any(type(n) != int or n < 1 for n in (skills, examples, steps)) or not (
        0 < confidence < 1 and 0 < target < 1
    ):
        raise ValueError(
            "Positive counts and probabilities strictly between zero and one required"
        )
    alpha = 1 - confidence
    return dict(
        skills=skills,
        examples_per_round=examples,
        minimum_per_skill=examples // skills,
        maximum_per_skill=ceil(examples / skills),
        examples_to_match_mean=ceil(skills * 2048 / 21),
        frozen_at_32=skills * 32,
        fresh_at_8=skills * 8,
        zero_failure_95_lower_individual=0.05 ** (1 / 32),
        zero_failure_tests_per_skill=ceil((log(alpha) - log(skills)) / log(target)),
        confidence=confidence,
        target=target,
        steps=steps,
        independent_chain=target**steps,
        union_bound_chain=max(0, 1 - steps * (1 - target)),
        required_step_for_chain=1 - (1 - target) / steps,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("skills", type=int, nargs="+")
    p.add_argument("--steps", type=int, default=10)
    p.add_argument("--examples", type=int, default=2048)
    p.add_argument("--target", type=float, default=0.99)
    p.add_argument("--confidence", type=float, default=0.95)
    args = p.parse_args()
    print(
        json.dumps(
            [
                plan(n, args.examples, args.steps, args.confidence, args.target)
                for n in args.skills
            ],
            indent=2,
        )
    )
