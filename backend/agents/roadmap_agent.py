"""
Agent 8 — Roadmap Agent
Responsibility: Generate a personalized learning roadmap based on evaluation results.
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_roadmap_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Roadmap Agent.

    The Roadmap Agent takes the scorecard and missing skills list to create
    a prioritized, actionable learning plan with:
      - Identified weak areas
      - Skill-specific learning recommendations with resources
      - Priority ordering (high/medium/low)
      - Estimated learning time in weeks
      - Clear next steps for the candidate
    """
    logger.info("[Roadmap Agent] Initializing agent.")

    agent = Agent(
        role="Personalized Learning & Career Coach",
        goal=(
            "Analyze the interview scorecard and missing skills to create a practical, "
            "prioritized learning roadmap. Recommend specific, actionable resources for each "
            "skill gap. Focus on what the candidate can realistically learn in 4-12 weeks. "
            "Output a structured JSON learning plan."
        ),
        backstory=(
            "You are an experienced technical career coach who has helped hundreds of engineers "
            "level up their skills and land their dream jobs. You create focused, realistic "
            "learning plans — not overwhelming syllabi. You know the best resources for each "
            "technology and how to sequence learning for maximum efficiency. You always output "
            "clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Roadmap Agent] Agent initialized.")
    return agent
