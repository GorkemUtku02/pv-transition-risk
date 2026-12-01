"""Decision 20 (docs/kararlar.md): learning-rate sensitivity of the eight standalone deep models on DKASC, read on the
validation split only. New files only; the training loop, the models and the runner are unchanged.

A run of decision 20 is the main DKASC run of the same model and seed (scripts/train_models.py,
results/deep/dkasc/<model>/seed<k>/, learning rate pvtr.deep.train.TrainConfig.lr = 1e-3) with one change: the
learning rate, one of LRS. Same windows (main protocol), same training loop, batch size, weight decay, gradient
clipping, maximum epochs, patience and early stopping on the validation split. Folders:
results/deep/dkasc-lr3e-4/<model>/seed<k>/ and results/deep/dkasc-lr3e-3/<model>/seed<k>/.

Every run writes test forecasts without labels, as every run does (pvtr/deep/runner.py). Decision 20 never scores
them: scripts/score_lr_check.py reads val_predictions.npz only, and no model in the paper is replaced by a run of
another learning rate."""
from .experts import all_models

SOURCE = "dkasc"
PLAN = "lrcheck"  # the plan name of the Kaggle session (scripts/kaggle_lr_session.py)
LRS = {"lr3e-4": 3e-4, "lr3e-3": 3e-3}  # folder tag -> learning rate, half a decade either side of 1e-3
REFERENCE_LR = 1e-3  # pvtr.deep.train.TrainConfig.lr, the learning rate of every other run (checked in the tests)
SEEDS = (0, 1, 2)


def models() -> tuple:
    """The eight standalone deep models (the three experts and the five references), in pvtr.deep.experts order."""
    return tuple(all_models())


def dataset_name(tag: str) -> str:
    if tag not in LRS:
        raise ValueError(f"unknown learning-rate tag {tag!r}; known: {sorted(LRS)}")
    return f"{SOURCE}-{tag}"


def planned_runs(seeds=SEEDS) -> list:
    """Run folders of decision 20, relative to results/deep."""
    return [f"{dataset_name(t)}/{m}/seed{k}" for t in LRS for m in models() for k in seeds]
