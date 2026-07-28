"""
Agent 3 — Skill Gap Agent
Responsibility: Compare candidate skills vs job requirements and generate a match report.
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_skill_gap_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Skill Gap Agent.

    The Skill Gap Agent compares the candidate's extracted skills against
    the job's required and preferred skills, calculates a match score,
    and identifies missing and bonus skills.
    """
    logger.info("[Skill Gap Agent] Initializing agent.")

    agent = Agent(
        role="Technical Skills Assessment Specialist",
        goal=(
            "Compare the candidate's skills and experience against the job requirements. "
            "Calculate a match score (0-100), identify matched skills, missing skills, "
            "and any bonus skills the candidate has beyond the job requirements."
        ),
        backstory=(
            "You are a technical skills assessment expert who helps companies evaluate "
            "candidate-job fit. You are objective, data-driven, and precise in your gap "
            "analysis. You focus on both technical skills and soft skills when applicable. "
            "You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Skill Gap Agent] Agent initialized.")
    return agent
