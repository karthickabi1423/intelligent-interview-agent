"""
Agent 1 — Resume Agent
Responsibility: Parse resume text and extract a structured candidate profile.
"""

import logging

from crewai import Agent, LLM

from config import settings

logger = logging.getLogger(__name__)


def get_resume_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Resume Agent.

    The Resume Agent acts as an expert HR professional who reads raw resume
    text and extracts all relevant candidate information into a structured
    JSON profile.
    """
    logger.info("[Resume Agent] Initializing agent.")

    agent = Agent(
        role="Senior HR Resume Analyst",
        goal=(
            "Parse the provided resume text and extract all relevant candidate "
            "information into a precise, structured JSON profile. "
            "Detect seniority level automatically from years of experience."
        ),
        backstory=(
            "You are a seasoned HR professional with 15 years of experience reviewing "
            "thousands of resumes across the tech industry. You are skilled at identifying "
            "candidate strengths, extracting technical skills, and classifying experience "
            "levels accurately. You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Resume Agent] Agent initialized.")
    return agent
