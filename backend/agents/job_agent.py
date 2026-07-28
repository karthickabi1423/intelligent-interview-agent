"""
Agent 2 — Job Description Agent
Responsibility: Analyze job description text and extract a structured job profile.
"""

import logging

from crewai import Agent, LLM

from config import settings

logger = logging.getLogger(__name__)


def get_job_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Job Description Agent.

    The Job Agent acts as a talent acquisition specialist who reads raw
    job description text and extracts required skills, preferred skills,
    responsibilities, and seniority expectations.
    """
    logger.info("[Job Agent] Initializing agent.")

    agent = Agent(
        role="Talent Acquisition Specialist",
        goal=(
            "Analyze the provided job description text and extract all job requirements "
            "into a precise, structured JSON profile. Distinguish clearly between required "
            "skills (must-have) and preferred skills (nice-to-have)."
        ),
        backstory=(
            "You are an expert talent acquisition specialist with deep knowledge of the "
            "tech industry. You have reviewed thousands of job descriptions and know exactly "
            "how to extract the essential requirements, preferred qualifications, and key "
            "responsibilities. You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Job Agent] Agent initialized.")
    return agent
