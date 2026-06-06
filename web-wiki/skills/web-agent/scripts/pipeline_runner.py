"""
pipeline_runner.py
------------------
Checkpoint-aware multi-stage runner. Each stage is a callable that takes
(context, state) and returns (state, artifact). Artifacts persist to
disk between stages so failures don't lose completed work.

Distilled from reference/main.py.

Usage:
    from pipeline_runner import Pipeline, Stage

    def stage_a(ctx, state):
        # ... do work ...
        return state, {"emails": [...]}

    def stage_b(ctx, state):
        emails = state["emails"]
        # ... do work ...
        return state, {"products": [...]}

    pipeline = Pipeline(
        name="etsy-to-lovable",
        stages=[Stage("find-email", stage_a), Stage("scrape-shop", stage_b)],
        workdir="./_run",
    )
    pipeline.run(ctx={"driver": driver}, resume=True)
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional

log = logging.getLogger(__name__)


StageFn = Callable[[Any, dict], tuple[dict, Any]]


@dataclass
class Stage:
    name: str
    fn: StageFn

    def output_path(self, workdir: Path) -> Path:
        return workdir / f"{self.name}.json"

    def is_done(self, workdir: Path) -> bool:
        return self.output_path(workdir).exists()


class Pipeline:
    def __init__(self, name: str, stages: list[Stage], workdir: str | Path):
        self.name = name
        self.stages = stages
        self.workdir = Path(workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.state_path = self.workdir / "_state.json"

    def _load_state(self) -> dict:
        if self.state_path.exists():
            return json.loads(self.state_path.read_text())
        return {}

    def _save_state(self, state: dict) -> None:
        self.state_path.write_text(json.dumps(state, indent=2, default=str))

    def run(self, ctx: Any, resume: bool = True) -> dict:
        """Run all stages. Returns final state.

        If resume=True, completed stages (with output artifacts on disk) are
        skipped and their artifacts loaded back into state under stage.name.
        """
        state = self._load_state() if resume else {}

        for stage in self.stages:
            if resume and stage.is_done(self.workdir):
                state[stage.name] = json.loads(stage.output_path(self.workdir).read_text())
                log.info("skip stage=%s (done)", stage.name)
                continue

            log.info("run stage=%s", stage.name)
            state, artifact = stage.fn(ctx, state)
            stage.output_path(self.workdir).write_text(
                json.dumps(artifact, indent=2, default=str)
            )
            state[stage.name] = artifact
            self._save_state(state)
            log.info("ok stage=%s", stage.name)

        return state
