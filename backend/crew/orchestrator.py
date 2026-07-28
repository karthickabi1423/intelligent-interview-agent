"""
Interview Orchestrator — Central CrewAI coordination layer.

Manages three distinct crews:
  1. PipelineCrew   — Resume → Job → Skill Gap → Planning → Questions
  2. InterviewCrew  — Single turn: current question + answer → follow-up/next
  3. ResultsCrew    — Evaluation → Roadmap

Architecture Note:
  Currently uses Process.sequential. To switch to hierarchical orchestration
  in the future, replace `process=Process.sequential` with
  `process=Process.hierarchical` and add a `manager_llm=llm` argument.
  Individual agents do NOT need to change.

Interview Talking Point:
  "The orchestrator is the only place where process mode is set. All agent
   and task code remains unchanged when we upgrade from sequential to
   hierarchical execution — this is the key design decision that makes the
   system future-ready."
"""

import json
import logging
from typing import Any, Dict, List, Optional

from crewai import Crew, LLM, Process

from agents.resume_agent import get_resume_agent
from agents.job_agent import get_job_agent
from agents.skill_gap_agent import get_skill_gap_agent
from agents.planning_agent import get_planning_agent
from agents.question_agent import get_question_agent
from agents.interview_agent import get_interview_agent
from agents.evaluation_agent import get_evaluation_agent
from agents.roadmap_agent import get_roadmap_agent

from crew.tasks import (
    create_resume_task,
    create_job_task,
    create_skill_gap_task,
    create_planning_task,
    create_question_task,
    create_interview_task,
    create_evaluation_task,
    create_roadmap_task,
)

from config import settings
from utils.json_helper import extract_json, extract_json_list

logger = logging.getLogger(__name__)


class InterviewOrchestrator:
    """
    Central orchestration class for the Interview Intelligence Platform.

    Instantiated once at app startup and reused across requests.
    """

    def __init__(self):
        logger.info("[Orchestrator] Initializing with model: %s", settings.ollama_model)

        # ── Shared LLM (Ollama via CrewAI) ───────────────────────────────────
        # To switch models, change only this line — all agents reuse this LLM.
        self.llm = LLM(
            model=f"ollama/{settings.ollama_model}",
            base_url=settings.ollama_base_url,
        )

        logger.info("[Orchestrator] LLM ready.")

    # ── Pipeline Crew (Agents 1-5) ────────────────────────────────────────────
    async def run_pipeline(
        self,
        resume_text: str,
        jd_text: str,
        rag_context: str,
    ) -> Dict[str, Any]:
        """
        Run the full analysis pipeline sequentially.

        Agents: Resume → Job → Skill Gap → Planning → Questions

        Args:
            resume_text: Raw text extracted from the candidate's resume.
            jd_text:     Raw text from the job description.
            rag_context: Top-K chunks retrieved from ChromaDB.

        Returns:
            Dict with keys: candidate_profile, job_profile, skill_gap,
                            interview_plan, questions
        """
        logger.info("[Orchestrator] Starting pipeline crew.")

        # ── Create agents ─────────────────────────────────────────────────────
        resume_agent   = get_resume_agent(self.llm)
        job_agent      = get_job_agent(self.llm)
        gap_agent      = get_skill_gap_agent(self.llm)
        planning_agent = get_planning_agent(self.llm)
        question_agent = get_question_agent(self.llm)

        # ── Create tasks (order matters for context passing) ──────────────────
        resume_task   = create_resume_task(resume_agent)
        job_task      = create_job_task(job_agent)
        gap_task      = create_skill_gap_task(gap_agent, resume_task, job_task)
        planning_task = create_planning_task(planning_agent, gap_task, resume_task)
        question_task = create_question_task(question_agent, planning_task)

        # ── Assemble crew ──────────────────────────────────────────────────────
        # SEQUENTIAL now. Swap to Process.hierarchical + manager_llm later.
        crew = Crew(
            agents=[resume_agent, job_agent, gap_agent, planning_agent, question_agent],
            tasks=[resume_task, job_task, gap_task, planning_task, question_task],
            process=Process.sequential,
            verbose=True,
        )

        # ── Execute ────────────────────────────────────────────────────────────
        logger.info("[Orchestrator] Kicking off pipeline crew.")
        result = await crew.kickoff_async(
            inputs={
                "resume_text": resume_text,
                "jd_text": jd_text,
                "rag_context": rag_context,
            }
        )

        # ── Parse each task's output ───────────────────────────────────────────
        task_outputs = result.tasks_output
        logger.info("[Orchestrator] Pipeline finished. Got %d task outputs.", len(task_outputs))

        logger.info("[Orchestrator] Parsing pipeline outputs.")

        # Log raw output per agent before parsing
        agent_names = ["Resume Agent", "Job Agent", "Skill Gap Agent", "Planning Agent", "Question Agent"]
        for i, (name, out) in enumerate(zip(agent_names, task_outputs)):
            raw_preview = (out.raw or "")[:300]
            logger.info("[Orchestrator] Raw output[%d] %s (first 300 chars): %s",
                        i, name, raw_preview)

        candidate_profile = self._safe_parse(task_outputs[0].raw, "Resume Agent")
        job_profile       = self._safe_parse(task_outputs[1].raw, "Job Agent")
        skill_gap         = self._safe_parse(task_outputs[2].raw, "Skill Gap Agent")
        interview_plan    = self._safe_parse(task_outputs[3].raw, "Planning Agent")
        questions_raw     = self._safe_parse(task_outputs[4].raw, "Question Agent")

        # Log parse results
        for name, parsed in zip(agent_names, [candidate_profile, job_profile, skill_gap, interview_plan, questions_raw]):
            if "parse_error" in parsed:
                logger.warning("[Orchestrator] ⚠️  %s: JSON parse FAILED. parse_error=%s",
                               name, parsed["parse_error"])
            else:
                logger.info("[Orchestrator] ✅ %s: JSON parsed OK. Keys=%s",
                            name, list(parsed.keys()))

        # Questions may be nested under a 'questions' key
        questions = questions_raw.get("questions", questions_raw) \
            if isinstance(questions_raw, dict) else questions_raw

        logger.info("[Orchestrator] Pipeline crew completed successfully.")

        return {
            "candidate_profile": candidate_profile,
            "job_profile": job_profile,
            "skill_gap": skill_gap,
            "interview_plan": interview_plan,
            "questions": questions if isinstance(questions, list) else [questions],
        }

    # ── Interview Crew (Agent 6) ──────────────────────────────────────────────
    async def run_interview_turn(
        self,
        current_question: str,
        user_answer: str,
        conversation_history: str,
        question_number: int,
        total_questions: int,
        questions_remaining: int,
    ) -> Dict[str, Any]:
        """
        Run a single interview turn.

        Args:
            current_question:     The question that was just answered.
            user_answer:          The candidate's answer text.
            conversation_history: JSON-serialized conversation so far.
            question_number:      Current question index (1-based).
            total_questions:      Total number of questions in the session.
            questions_remaining:  How many questions are left after this one.

        Returns:
            Dict with: action, response_text, follow_up_question or
                       transition_message.
        """
        logger.info("[Orchestrator] Running interview turn (Q%d/%d).", question_number, total_questions)

        interview_agent = get_interview_agent(self.llm)
        interview_task  = create_interview_task(interview_agent)

        crew = Crew(
            agents=[interview_agent],
            tasks=[interview_task],
            process=Process.sequential,
            verbose=True,
        )

        result = await crew.kickoff_async(
            inputs={
                "question_number": str(question_number),
                "total_questions": str(total_questions),
                "current_question": current_question,
                "user_answer": user_answer,
                "conversation_history": conversation_history,
                "questions_remaining": str(questions_remaining),
            }
        )

        output = self._safe_parse(result.raw, "Interview Agent")
        logger.info("[Orchestrator] Interview turn completed. Action: %s", output.get("action"))
        return output

    # ── Results Crew (Agents 7-8) ─────────────────────────────────────────────
    async def run_evaluation(
        self,
        conversation: str,
        missing_skills: str,
    ) -> Dict[str, Any]:
        """
        Run evaluation and roadmap generation after interview completion.

        Args:
            conversation:   JSON-serialized full Q&A conversation.
            missing_skills: Comma-separated list of missing skills from skill gap.

        Returns:
            Dict with: scorecard, roadmap
        """
        logger.info("[Orchestrator] Starting results crew (Evaluation + Roadmap).")

        eval_agent    = get_evaluation_agent(self.llm)
        roadmap_agent = get_roadmap_agent(self.llm)

        eval_task    = create_evaluation_task(eval_agent)
        roadmap_task = create_roadmap_task(roadmap_agent, eval_task)

        crew = Crew(
            agents=[eval_agent, roadmap_agent],
            tasks=[eval_task, roadmap_task],
            process=Process.sequential,
            verbose=True,
        )

        result = await crew.kickoff_async(
            inputs={
                "conversation": conversation,
                "missing_skills": missing_skills,
            }
        )

        task_outputs = result.tasks_output
        scorecard = self._safe_parse(task_outputs[0].raw, "Evaluation Agent")
        roadmap   = self._safe_parse(task_outputs[1].raw, "Roadmap Agent")

        logger.info("[Orchestrator] Results crew completed.")

        return {"scorecard": scorecard, "roadmap": roadmap}

    # ── Internal helpers ──────────────────────────────────────────────────────
    def _safe_parse(self, raw_output: str, agent_name: str) -> Dict[str, Any]:
        """
        Parse JSON from agent output with error fallback.

        If parsing fails, returns a dict with the raw output for debugging.
        """
        raw_len = len(raw_output or "")
        logger.info("[Orchestrator] _safe_parse called for %s. Raw output length: %d chars.",
                    agent_name, raw_len)
        if raw_len == 0:
            logger.error("[Orchestrator] %s returned EMPTY output!", agent_name)
            return {"raw_output": "", "parse_error": "Agent returned empty output"}

        try:
            parsed = extract_json(raw_output)
            logger.info("[Orchestrator] %s JSON parse SUCCESS. Keys: %s",
                        agent_name, list(parsed.keys()) if isinstance(parsed, dict) else type(parsed).__name__)
            return parsed
        except ValueError as e:
            logger.error(
                "[Orchestrator] %s JSON parse FAILED.\n"
                "  Error: %s\n"
                "  Raw output (first 500 chars):\n%s",
                agent_name, str(e), (raw_output or "")[:500]
            )
            return {"raw_output": raw_output, "parse_error": str(e)}
