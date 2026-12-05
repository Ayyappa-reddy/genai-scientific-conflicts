import json
import os
import re
import time
from pathlib import Path
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

MODEL_ID = "gemini-3.8-flash"

ConflictCategory = Literal[
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
]


class ConflictResult(BaseModel):
    conflicting_claim: str = Field(
        description="A concise statement of the primary conflicting claim between Paper A and Paper B."
    )
    conflict_type: ConflictCategory = Field(
        description="The single best-fitting conflict category."
    )
    explanation: str = Field(
        description="Strictly 2 to 4 sentences explaining what each paper claims and why the conflict occurs."
    )


def prompt_strategy_1(paper_a_title: str, paper_a_text: str, paper_b_title: str, paper_b_text: str) -> str:
    return f"""Compare Paper A and Paper B below and identify the main scientific conflict between them.
Choose conflict_type strictly from:
- contradictory_results
- methodological_disagreement
- replication_failure
- definition_scope_mismatch
- effect_size_disagreement
- outdated_information

Write an explanation of strictly 2 to 4 sentences.

Paper A ({paper_a_title}):
{paper_a_text}

Paper B ({paper_b_title}):
{paper_b_text}
"""


def prompt_strategy_2(paper_a_title: str, paper_a_text: str, paper_b_title: str, paper_b_text: str) -> str:
    return f"""Audit Paper A and Paper B for scientific conflicts using this structured comparison:
1. Check each paper's task scope, dataset/label structure, and experimental setup.
2. Identify each paper's core finding or claim.
3. Decide whether the disagreement is a direct clash on the same task/setup (contradictory_results), an evaluation/setup dispute (methodological_disagreement), a failure to reproduce (replication_failure), a difference in task definition or scope (definition_scope_mismatch), a difference in effect magnitude (effect_size_disagreement), or superseded claims (outdated_information).

Output JSON with conflicting_claim, conflict_type, and an explanation of strictly 2 to 4 sentences.

Paper A ({paper_a_title}):
{paper_a_text}

Paper B ({paper_b_title}):
{paper_b_text}
"""


def count_sentences(text: str) -> int:
    sentences = [s.strip() for s in re.split(r"[.!?]+(?:\s+|$)", text.strip()) if s.strip()]
    return len(sentences)


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is not set in your environment.")

    client = genai.Client()
    inputs = json.loads(Path("data/paper_inputs.json").read_text(encoding="utf-8"))
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    strategies = {
        "strategy1_zeroshot": prompt_strategy_1,
        "strategy2_contrastive": prompt_strategy_2,
    }

    for item in inputs:
        pair_id = item["pair_id"]
        for strat_name, make_prompt in strategies.items():
            prompt = make_prompt(
                item["paper_a_title"],
                item["paper_a_text"],
                item["paper_b_title"],
                item["paper_b_text"],
            )

            response = client.models.generate_content(
                model=MODEL_ID,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    response_mime_type="application/json",
                    response_schema=ConflictResult,
                ),
            )

            parsed = json.loads(response.text)
            parsed["pair_id"] = pair_id
            parsed["strategy"] = strat_name
            parsed["model"] = MODEL_ID
            parsed["sentence_count"] = count_sentences(parsed["explanation"])

            output_path = out_dir / f"{pair_id}_{strat_name}.json"
            output_path.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
            print(f"Wrote {output_path} | type={parsed['conflict_type']} | sentences={parsed['sentence_count']}")
            time.sleep(5)


if __name__ == "__main__":
    main()