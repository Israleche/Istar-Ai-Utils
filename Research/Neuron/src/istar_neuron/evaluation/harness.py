"""Evaluation harness.

The harness is intentionally *thin*: it computes metrics from predictions
produced by an external runner (llama.cpp server, ``transformers`` generate,
or the reference implementation) so that the evaluation protocol is decoupled
from the inference engine.  A runner is a callable that receives a list of
prompts and returns a list of completions.

Metrics implemented here:

* ``exact_match`` - normalised string equality (QA, GSM8K style),
* ``accuracy`` - multiple-choice accuracy via answer-letter extraction,
* ``pass_at_k`` - the unbiased estimator of Codex et al. for code generation,
* ``perplexity`` - teacher-forced negative log-likelihood over a token stream,
* ``tool_call_validity`` - JSON-schema validity of a tool call,
* ``latency`` - time to first token and end-to-end latency.

Everything is standard library only.
"""

from __future__ import annotations

import json
import math
import re
import statistics
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

Runner = Callable[[Sequence[str]], Sequence[str]]


@dataclass
class EvalResult:
    """Result of one evaluation task."""

    task: str
    metric: str
    value: float
    num_samples: int
    stderr: float = 0.0
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "metric": self.metric,
            "value": self.value,
            "num_samples": self.num_samples,
            "stderr": self.stderr,
            "details": self.details,
        }


# --------------------------------------------------------------------------- #
# Answer normalisation
# --------------------------------------------------------------------------- #

_ARTICLES = re.compile(r"\b(a|an|the)\b", re.IGNORECASE)
_PUNCT = re.compile(r"[^\w\s\.\-/]")
_WHITESPACE = re.compile(r"\s+")

_ANSWER_PATTERNS = (
    re.compile(r"\\boxed\{([^{}]*)\}"),
    re.compile(r"(?:answer|respuesta|resultado)\s*(?:es|:|=)\s*([^\n\.]+)"),
    re.compile(r"####\s*([^\n]+)"),
)


def normalize_answer(text: str) -> str:
    """Lowercase, drop articles and punctuation, collapse whitespace."""
    lowered = text.lower()
    lowered = _ARTICLES.sub(" ", lowered)
    lowered = _PUNCT.sub(" ", lowered)
    return _WHITESPACE.sub(" ", lowered).strip()


def extract_answer(text: str) -> str:
    """Extract the final answer from a free-form completion."""
    for pattern in _ANSWER_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            return matches[-1].strip()
    return text.strip().splitlines()[-1] if text.strip() else ""


# --------------------------------------------------------------------------- #
# Metrics
# --------------------------------------------------------------------------- #


def exact_match(predictions: Sequence[str], references: Sequence[str]) -> EvalResult:
    """Normalised exact match accuracy."""
    if len(predictions) != len(references):
        raise ValueError("predictions and references must have the same length")
    correct = 0
    for prediction, reference in zip(predictions, references):
        if normalize_answer(extract_answer(prediction)) == normalize_answer(
            extract_answer(reference)
        ):
            correct += 1
    value = correct / len(references) if references else 0.0
    return EvalResult(
        task="exact_match",
        metric="exact_match",
        value=value,
        num_samples=len(references),
        stderr=_binomial_stderr(value, len(references)),
    )


def multiple_choice_accuracy(predictions: Sequence[str], choices: Sequence[str]) -> EvalResult:
    """Accuracy of multiple-choice answers given as letter labels."""
    if len(predictions) != len(choices):
        raise ValueError("predictions and choices must have the same length")
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    correct = 0
    for prediction, choice in zip(predictions, choices):
        predicted_letter = _extract_letter(prediction)
        expected_letter = letters[choice] if isinstance(choice, int) else str(choice).strip()[:1]
        if predicted_letter and predicted_letter.upper() == expected_letter.upper():
            correct += 1
    value = correct / len(choices) if choices else 0.0
    return EvalResult(
        task="multiple_choice",
        metric="accuracy",
        value=value,
        num_samples=len(choices),
        stderr=_binomial_stderr(value, len(choices)),
    )


def _extract_letter(text: str) -> str:
    match = re.search(r"\b([A-Z])\b", extract_answer(text).upper())
    if match:
        return match.group(1)
    match = re.search(r"\b([A-Z])\s*[\.\):]", text.upper())
    return match.group(1) if match else ""


def _binomial_stderr(value: float, n: int) -> float:
    """Standard error of a binomial proportion."""
    if n <= 0:
        return 0.0
    return math.sqrt(max(value * (1.0 - value), 0.0) / n)


def pass_at_k(
    completions: Sequence[Sequence[str]],
    references: Sequence[str],
    k: int = 1,
) -> EvalResult:
    """Unbiased ``pass@k`` estimator (Chen et al., 2021).

    ``completions[i]`` holds the ``n`` samples generated for problem ``i``.
    """
    if len(completions) != len(references):
        raise ValueError("completions and references must have the same length")
    scores: list[float] = []
    for samples, reference in zip(completions, references):
        n = len(samples)
        if n == 0:
            scores.append(0.0)
            continue
        c = sum(
            1
            for sample in samples
            if normalize_answer(extract_answer(sample))
            == normalize_answer(extract_answer(reference))
        )
        if n < k:
            scores.append(1.0 if c > 0 else 0.0)
            continue
        # 1 - C(n - c, k) / C(n, k)
        scores.append(1.0 - _comb(n - c, k) / _comb(n, k) if c > 0 else 0.0)
    value = sum(scores) / len(scores) if scores else 0.0
    return EvalResult(
        task="pass_at_k",
        metric=f"pass@{k}",
        value=value,
        num_samples=len(references),
        stderr=_binomial_stderr(value, len(references)),
    )


def _comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return 0.0
    result = 1.0
    for index in range(k):
        result = result * (n - index) / (index + 1)
    return result


def perplexity(
    log_likelihoods: Iterable[float],
) -> EvalResult:
    """Perplexity from a stream of per-token negative log-likelihoods."""
    values = list(log_likelihoods)
    if not values:
        return EvalResult(task="perplexity", metric="ppl", value=float("nan"), num_samples=0)
    total = sum(values)
    mean = total / len(values)
    return EvalResult(
        task="perplexity",
        metric="ppl",
        value=math.exp(mean),
        num_samples=len(values),
        stderr=0.0,
        details={"mean_nll": mean, "total_nll": total},
    )


def tool_call_validity(completions: Sequence[str]) -> EvalResult:
    """Fraction of completions that contain a syntactically valid JSON tool call."""
    valid = 0
    for completion in completions:
        candidate = _extract_json_object(completion)
        if candidate is None:
            continue
        if "name" in candidate or "arguments" in candidate or "function" in candidate:
            valid += 1
    value = valid / len(completions) if completions else 0.0
    return EvalResult(
        task="tool_calling",
        metric="json_validity",
        value=value,
        num_samples=len(completions),
        stderr=_binomial_stderr(value, len(completions)),
    )


def _extract_json_object(text: str) -> dict[str, Any] | None:
    start = text.find("{")
    while start != -1:
        depth = 0
        for index in range(start, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        payload = json.loads(text[start : index + 1])
                    except json.JSONDecodeError:
                        break
                    if isinstance(payload, dict):
                        return payload
                    break
        start = text.find("{", start + 1)
    return None


# --------------------------------------------------------------------------- #
# Latency
# --------------------------------------------------------------------------- #


@dataclass
class LatencySample:
    """Timing of a single generation."""

    prompt_tokens: int
    generated_tokens: int
    time_to_first_token_seconds: float
    total_seconds: float

    @property
    def decode_tokens_per_second(self) -> float:
        if self.total_seconds <= self.time_to_first_token_seconds:
            return 0.0
        return (self.generated_tokens - 1) / (self.total_seconds - self.time_to_first_token_seconds)

    @property
    def prefill_tokens_per_second(self) -> float:
        if self.time_to_first_token_seconds <= 0:
            return 0.0
        return self.prompt_tokens / self.time_to_first_token_seconds


def summarise_latency(samples: Sequence[LatencySample]) -> dict[str, Any]:
    """Aggregate latency statistics."""
    if not samples:
        return {}
    ttft = [sample.time_to_first_token_seconds for sample in samples]
    decode = [sample.decode_tokens_per_second for sample in samples]
    prefill = [sample.prefill_tokens_per_second for sample in samples]
    return {
        "num_samples": len(samples),
        "ttft_mean_s": statistics.fmean(ttft),
        "ttft_p50_s": statistics.median(ttft),
        "ttft_max_s": max(ttft),
        "decode_tok_s_mean": statistics.fmean(decode),
        "decode_tok_s_stdev": statistics.pstdev(decode) if len(decode) > 1 else 0.0,
        "prefill_tok_s_mean": statistics.fmean(prefill),
    }


# --------------------------------------------------------------------------- #
# Harness
# --------------------------------------------------------------------------- #


def run_task(
    runner: Runner,
    prompts: Sequence[str],
    *,
    task: str = "generation",
    references: Sequence[str] | None = None,
    choices: Sequence[Any] | None = None,
    metric: str = "exact_match",
) -> EvalResult:
    """Run one evaluation task through ``runner`` and score it."""
    outputs = list(runner(prompts))
    if metric == "exact_match":
        if references is None:
            raise ValueError("exact_match requires references")
        return exact_match(outputs, references)
    if metric == "accuracy":
        if choices is None:
            raise ValueError("accuracy requires choices")
        return multiple_choice_accuracy(outputs, choices)
    if metric == "tool_call_validity":
        return tool_call_validity(outputs)
    raise ValueError(f"unknown metric {metric!r}")
