"""Evaluate Admission Analysis model accuracy (SOP sentiment).

This project’s Admission Analysis pipeline uses a transformer sentiment classifier
inside `backend/admission_analysis/sop_analyzer.py`:
  model = "distilbert-base-uncased-finetuned-sst-2-english"

This script computes an accuracy score for that sentiment model.

- Preferred: SST-2 (GLUE) validation set via HuggingFace `datasets`.
- Fallback: a small built-in labeled sentence set (when `datasets` is unavailable).

No changes are made to the main application code.

Run:
  .venv\Scripts\python.exe evaluate_admission_analysis.py
  .venv\Scripts\python.exe evaluate_admission_analysis.py --max-samples 500
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class LabeledSentence:
    text: str
    label: int  # 1=positive, 0=negative


def _predict_labels_with_pipeline(pipeline, texts: List[str], batch_size: int = 32) -> List[int]:
    preds: List[int] = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        # transformers pipeline supports list input
        outputs = pipeline(batch)
        for out in outputs:
            preds.append(1 if out.get("label") == "POSITIVE" else 0)
    return preds


def _accuracy(y_true: List[int], y_pred: List[int]) -> float:
    if not y_true:
        return 0.0
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    return correct / len(y_true)


def _load_builtin_eval_set() -> List[LabeledSentence]:
    # Small, clearly-labeled set for fallback evaluation.
    # Keep sentences unambiguous to avoid disputable labels.
    data: List[LabeledSentence] = [
        LabeledSentence("I am extremely excited about this opportunity.", 1),
        LabeledSentence("This program perfectly matches my goals.", 1),
        LabeledSentence("I worked hard and achieved excellent results.", 1),
        LabeledSentence("I am confident I can contribute meaningfully.", 1),
        LabeledSentence("The experience was outstanding and very rewarding.", 1),
        LabeledSentence("I hate this and it was a terrible experience.", 0),
        LabeledSentence("This was disappointing and frustrating.", 0),
        LabeledSentence("I regret applying and feel unhappy about it.", 0),
        LabeledSentence("The outcome was bad and unacceptable.", 0),
        LabeledSentence("I am not satisfied; it went poorly.", 0),
        # Add more varied wording
        LabeledSentence("I am passionate about research and eager to learn.", 1),
        LabeledSentence("I feel motivated and determined to succeed.", 1),
        LabeledSentence("I am grateful for the support and mentorship.", 1),
        LabeledSentence("This is a great fit for my academic interests.", 1),
        LabeledSentence("I strongly believe I will excel in this program.", 1),
        LabeledSentence("I am worried because I performed badly.", 0),
        LabeledSentence("I struggled a lot and the results were poor.", 0),
        LabeledSentence("I feel uncertain and discouraged.", 0),
        LabeledSentence("The process was stressful and unpleasant.", 0),
        LabeledSentence("I am dissatisfied with what happened.", 0),
    ]
    return data


def _try_load_sst2(max_samples: int | None) -> Tuple[str, List[LabeledSentence]]:
    """Try to load SST-2 validation from HuggingFace datasets.

    Returns (source_name, labeled_sentences)
    Raises ImportError if datasets is not installed.
    """
    from datasets import load_dataset  # type: ignore

    ds = load_dataset("glue", "sst2", split="validation")
    if max_samples is not None:
        ds = ds.select(range(min(max_samples, len(ds))))

    labeled = [LabeledSentence(row["sentence"], int(row["label"])) for row in ds]
    return "SST-2 (GLUE) validation", labeled


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Admission Analysis sentiment model accuracy")
    parser.add_argument("--max-samples", type=int, default=500, help="Max samples for SST-2 eval (default: 500)")
    parser.add_argument(
        "--no-hf",
        action="store_true",
        help="Skip HuggingFace datasets and use the built-in labeled set only",
    )
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size for pipeline inference")
    args = parser.parse_args()

    # Import the project analyzer (this loads DistilBERT pipeline when available)
    from backend.admission_analysis.sop_analyzer import SOPAnalyzer

    analyzer = SOPAnalyzer(use_transformers=True)
    if not analyzer._sentiment_pipeline:
        raise RuntimeError(
            "Transformers sentiment pipeline did not load. "
            "Ensure transformers and the model are available, or run in fallback mode."
        )

    # Load evaluation dataset
    source = "Built-in labeled set"
    eval_set: List[LabeledSentence]
    if args.no_hf:
        eval_set = _load_builtin_eval_set()
    else:
        try:
            source, eval_set = _try_load_sst2(args.max_samples)
        except ImportError:
            eval_set = _load_builtin_eval_set()

    texts = [x.text for x in eval_set]
    y_true = [x.label for x in eval_set]

    y_pred = _predict_labels_with_pipeline(analyzer._sentiment_pipeline, texts, batch_size=args.batch_size)

    acc = _accuracy(y_true, y_pred)

    print("=" * 80)
    print("ADMISSION ANALYSIS MODEL EVALUATION")
    print("=" * 80)
    print("Model: distilbert-base-uncased-finetuned-sst-2-english")
    print(f"Dataset: {source}")
    print(f"Samples: {len(y_true)}")
    print(f"Accuracy: {acc:.4f} ({acc*100:.2f}%)")
    print("=" * 80)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
