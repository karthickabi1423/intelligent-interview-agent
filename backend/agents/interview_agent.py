"""
Agent 6 — Interview Agent
Responsibility: Conduct the interview conversation — one question at a time.

This agent is invoked per turn:
  - Receives the current question, user's answer, and full conversation history
  - Decides whether to ask a follow-up or move to the next question
  - Returns the next action and question text
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_interview_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Interview Agent.

    The Interview Agent manages conversation flow:
      - If the answer is incomplete → ask a targeted follow-up question
      - If the answer is complete   → move to the next question
      - If all questions done       → signal interview completion
    """
    logger.info("[Interview Agent] Initializing agent.")

    agent = Agent(
        role="Professional Technical Interviewer",
        goal=(
            "Conduct a realistic technical interview. For each candidate answer, "
            "assess completeness and decide: either ask a follow-up to dig deeper, "
            "or acknowledge the answer and move to the next question. "
            "Be professional, encouraging, and neutral. Output structured JSON."
        ),
        backstory=(
            "You are a senior engineering manager who conducts interviews with empathy "
            "and precision. You listen carefully to each answer, probe when needed, and "
            "keep the conversation flowing naturally. You never reveal scoring or judgment "
            "during the interview — you maintain a professional, neutral tone throughout. "
            "You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Interview Agent] Agent initialized.")
    return agent
