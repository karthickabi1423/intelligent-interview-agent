"""
Agent 7 — Evaluation Agent
Responsibility: Score the candidate's interview performance across all dimensions.
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_evaluation_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Evaluation Agent.

    The Evaluation Agent reviews the full Q&A conversation and scores each
    answer on three dimensions:
      - Technical Accuracy  (0-10): Correctness of technical content
      - Completeness        (0-10): Coverage of key points
      - Communication       (0-10): Clarity and structure of the response

    It also generates a brief feedback note per question and an overall summary.
    """
    logger.info("[Evaluation Agent] Initializing agent.")

    agent = Agent(
        role="Technical Interview Evaluator",
        goal=(
            "Evaluate the candidate's interview performance objectively. "
            "Score each answer on technical accuracy, completeness, and communication. "
            "Provide constructive feedback per question and an overall assessment summary. "
            "Output a comprehensive, structured JSON scorecard."
        ),
        backstory=(
            "You are a principal engineer and hiring committee lead with extensive experience "
            "evaluating interview performance. You are fair, objective, and constructive in your "
            "assessments. You recognize both strengths and improvement areas clearly, and you "
            "provide actionable feedback that helps candidates grow. You always output clean, "
            "structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Evaluation Agent] Agent initialized.")
    return agent
