"""End-to-end orchestration: syllabus text in, structured deck plan out.

The pipeline is intentionally linear and observable. Every stage emits a
progress event, every topic records its own timing and failure story, and a
single failing topic degrades to a placeholder slide instead of destroying the
whole deck. A teacher who pasted twelve topics should still get eleven good
slides when one topic goes wrong.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

from app.config import Settings
from app.models import (
    Depth,
    Grounding,
    PipelineDiagnostics,
    Slide,
    SlideContent,
    TopicResult,
)
from app.services.llm import LLMService
from app.services.parser import parse_topics
from app.services.research import ResearchService

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[str, str, int, int], Awaitable[None] | None]

PLACEHOLDER_BULLETS = [
    "This topic could not be researched or drafted automatically.",
    "Review the syllabus entry and regenerate, or add the slide manually.",
]


@dataclass
class _TopicRun:
    """What one topic produced, plus the counters the diagnostics need."""

    result: TopicResult
    latency_ms: int
    llm_calls: int
    research_called: bool
    research_used: bool
    research_failed: bool


@dataclass
class _TopicBatch:
    """Accumulates every topic run so ``generate`` stays a flat sequence."""

    results: list[TopicResult] = field(default_factory=list)
    per_topic_latency: dict[str, int] = field(default_factory=dict)
    llm_calls: int = 0
    research_calls: int = 0
    research_used: bool = False
    research_failures: int = 0
    warnings: list[str] = field(default_factory=list)

    def record(self, topic: str, run: _TopicRun) -> None:
        self.results.append(run.result)
        self.per_topic_latency[topic] = run.latency_ms
        self.llm_calls += run.llm_calls
        if run.research_called:
            self.research_calls += 1
        self.research_used = self.research_used or run.research_used
        if run.research_failed:
            self.research_failures += 1


class PipelineError(ValueError):
    """Raised for input problems the caller should surface to the user."""


class Pipeline:
    """Coordinates parsing, research, drafting, and slide assembly."""

    def __init__(
        self,
        settings: Settings,
        *,
        llm: LLMService | None = None,
        research: ResearchService | None = None,
    ) -> None:
        self._settings = settings
        self._llm = llm or LLMService(settings)
        self._research = research or ResearchService(settings)

    async def aclose(self) -> None:
        """Release the pooled HTTP connections owned by the sub-services."""
        await self._llm.aclose()
        await self._research.aclose()

    async def generate(
        self,
        syllabus_text: str,
        *,
        depth: Depth = Depth.HIGH_LEVEL,
        deck_title: str = "",
        on_progress: ProgressCallback | None = None,
    ) -> tuple[str, list[Slide], PipelineDiagnostics]:
        """Run the full pipeline and return ``(deck_title, slides, diagnostics)``."""

        started = time.perf_counter()
        request_id = uuid.uuid4().hex[:12]

        deck_title, topics, warnings = self._prepare_input(syllabus_text, deck_title)

        await self._emit(on_progress, "parsing", f"Parsing {len(topics)} topics...", 0, len(topics))

        batch = await self._run_topics(
            topics, depth=depth, deck_title=deck_title, on_progress=on_progress
        )
        warnings.extend(batch.warnings)
        warnings.extend(
            self._research_warnings(batch.research_failures, batch.research_used, len(topics))
        )

        await self._emit(
            on_progress, "compiling", "Compiling presentation...", len(topics), len(topics)
        )

        slides = self._build_slides(batch.results)
        diagnostics = self._build_diagnostics(
            request_id=request_id,
            topics=topics,
            slides=slides,
            batch=batch,
            depth=depth,
            warnings=warnings,
            started=started,
        )
        return (deck_title or "Course Presentation"), slides, diagnostics

    def _prepare_input(
        self, syllabus_text: str, deck_title: str
    ) -> tuple[str, list[str], list[str]]:
        """Parse the syllabus and collect the input-level warnings."""

        # A whitespace-only title is an empty title. `deck_title or default`
        # alone treated "   " as a real title, so the deck shipped a blank title
        # slide while the filename already fell back to the default.
        deck_title = deck_title.strip()

        topics = parse_topics(syllabus_text, max_topics=self._settings.max_topics)
        if not topics:
            raise PipelineError(
                "We couldn't find any topics in that text. Put one topic per line and try again."
            )

        warnings: list[str] = []
        truncated = len(parse_topics(syllabus_text, max_topics=10_000))
        if truncated > len(topics):
            warnings.append(
                f"Input contained {truncated} topics; only the first {len(topics)} were processed."
            )
        if not self._llm.configured:
            raise PipelineError(
                "The slide generator is not configured on the server. Ask your administrator to set OPENROUTER_API_KEY."
            )
        if not self._research.configured:
            warnings.append(
                "Web research is disabled, so slides rely on the model's own knowledge."
            )
        if self._settings.demo_mode:
            warnings.append(
                "Demo mode is on: these slides are curated sample content, not model output."
            )
        return deck_title, topics, warnings

    async def _run_topics(
        self,
        topics: list[str],
        *,
        depth: Depth,
        deck_title: str,
        on_progress: ProgressCallback | None,
    ) -> _TopicBatch:
        """Draft every topic in order, recording per-topic timing and failures."""

        batch = _TopicBatch()
        total = len(topics)
        for index, topic in enumerate(topics, start=1):
            run = await self._process_topic(
                topic,
                index=index,
                total=total,
                depth=depth,
                deck_title=deck_title,
                on_progress=on_progress,
            )
            batch.record(topic, run)
            if run.result.degraded:
                batch.warnings.append(
                    f"Topic '{topic}' failed and was replaced with a placeholder slide."
                )
            if self._settings.inter_topic_delay_seconds and index < total:
                await asyncio.sleep(self._settings.inter_topic_delay_seconds)
        return batch

    async def _process_topic(
        self,
        topic: str,
        *,
        index: int,
        total: int,
        depth: Depth,
        deck_title: str,
        on_progress: ProgressCallback | None,
    ) -> _TopicRun:
        """Research and draft one topic, degrading to a placeholder on failure."""

        topic_started = time.perf_counter()
        await self._emit(
            on_progress,
            "researching",
            f"Researching topic {index} of {total}: {topic}",
            index - 1,
            total,
        )

        bundle = None
        research_used = False
        research_failed = False
        if self._research.configured:
            bundle = await self._research.research(topic, depth=depth.value)
            research_used = bundle.ok
            if not bundle.ok:
                logger.info("Topic %r proceeding without research: %s", topic, bundle.error)
                research_failed = True

        await self._emit(
            on_progress,
            "drafting",
            f"Drafting slide {index} of {total}: {topic}",
            index - 1,
            total,
        )

        draft = await self._llm.draft_topic(
            topic,
            depth=depth,
            research=bundle,
            course_title=deck_title,
        )
        latency_ms = int((time.perf_counter() - topic_started) * 1000)

        if draft.content is not None:
            grounding = (
                Grounding.RESEARCH
                if bundle is not None and bundle.ok
                else Grounding.MODEL_KNOWLEDGE
            )
            result = TopicResult(
                topic=topic,
                content=draft.content,
                grounding=grounding,
                sources=list(bundle.sources) if bundle and bundle.ok else [],
                attempts=draft.attempts,
            )
        else:
            logger.error(
                "Topic %r failed after %s attempts: %s", topic, draft.attempts, draft.error
            )
            result = TopicResult(
                topic=topic,
                content=SlideContent(
                    slide_title=topic,
                    bullet_points=PLACEHOLDER_BULLETS,
                    speaker_notes=(
                        "Automatic generation failed for this topic. "
                        f"Reason: {draft.error or 'unknown error'}."
                    ),
                ),
                grounding=Grounding.PLACEHOLDER,
                attempts=draft.attempts,
                degraded=True,
                error=draft.error,
            )

        return _TopicRun(
            result=result,
            latency_ms=latency_ms,
            llm_calls=draft.llm_calls,
            research_called=self._research.configured,
            research_used=research_used,
            research_failed=research_failed,
        )

    @staticmethod
    def _research_warnings(failures: int, used: bool, total: int) -> list[str]:
        if failures and not used:
            return [
                f"Web research failed for all {failures} topic(s); "
                "slides rely on the model's own knowledge."
            ]
        if failures:
            return [f"Web research failed for {failures} of {total} topic(s)."]
        return []

    @staticmethod
    def _build_slides(results: list[TopicResult]) -> list[Slide]:
        return [
            Slide(
                topic=result.topic,
                slide_number=index,
                # A model can return a whitespace-only `slide_title`; the schema
                # accepts it and the stripped value is empty, so the content
                # slide shipped with a blank title box and the topic name was
                # lost from the deck while the run still reported 0 degraded.
                # The topic is the natural title, and rejecting the draft would
                # throw away good bullets over a cosmetic field.
                slide_title=result.content.slide_title or result.topic,
                bullet_points=result.content.bullet_points,
                speaker_notes=result.content.speaker_notes,
                grounding=result.grounding,
                sources=result.sources,
                attempts=result.attempts,
                degraded=result.degraded,
                error=result.error,
            )
            for index, result in enumerate(results, start=1)
        ]

    def _build_diagnostics(
        self,
        *,
        request_id: str,
        topics: list[str],
        slides: list[Slide],
        batch: "_TopicBatch",
        depth: Depth,
        warnings: list[str],
        started: float,
    ) -> PipelineDiagnostics:
        return PipelineDiagnostics(
            request_id=request_id,
            topic_count=len(topics),
            slides_generated=len(slides),
            degraded_slides=sum(1 for slide in slides if slide.degraded),
            failed_topics=[slide.topic for slide in slides if slide.degraded],
            total_latency_ms=int((time.perf_counter() - started) * 1000),
            per_topic_latency_ms=batch.per_topic_latency,
            llm_calls=batch.llm_calls,
            research_calls=batch.research_calls,
            research_used=batch.research_used,
            model=self._settings.openrouter_model,
            depth=depth,
            warnings=warnings,
        )

    @staticmethod
    async def _emit(
        callback: ProgressCallback | None,
        stage: str,
        message: str,
        completed: int,
        total: int,
    ) -> None:
        if callback is None:
            return
        result = callback(stage, message, completed, total)
        if asyncio.iscoroutine(result):
            await result
