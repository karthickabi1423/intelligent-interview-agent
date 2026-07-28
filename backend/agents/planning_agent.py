"""
Agent 4 — Interview Planning Agent
Responsibility: Design an interview strategy based on skill gap analysis and candidate seniority.
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_planning_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Interview Planning Agent.

    The Planning Agent uses the skill gap analysis to design a tailored
    interview strategy — determining focus areas, difficulty level, and
    question distribution (technical / behavioral / project-based).

    Fresher strategy:    Technical basics, project deep-dives, fundamentals
    Experienced strategy: System design, architecture, leadership scenarios
    """
    logger.info("[Planning Agent] Initializing agent.")

    agent = Agent(
        role="Senior Interview Strategy Consultant",
        goal=(
            "Design a personalized interview strategy based on the candidate's seniority "
            "level and skill gap analysis. Define focus areas, difficulty level, and the "
            "distribution of question types. Output a structured JSON interview plan."
        ),
        backstory=(
            "You are an experienced interview coach who has trained hiring managers at top "
            "tech companies. You know exactly which topics to probe based on a candidate's "
            "background and the target role. You adapt the difficulty and focus of the "
            "interview to maximize signal quality. You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Planning Agent] Agent initialized.")
    return agent
