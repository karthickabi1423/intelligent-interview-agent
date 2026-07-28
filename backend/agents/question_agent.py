"""
Agent 5 — Question Agent
Responsibility: Generate 8 personalized interview questions using interview plan + RAG context.
"""

import logging

from crewai import Agent, LLM

logger = logging.getLogger(__name__)


def get_question_agent(llm: LLM) -> Agent:
    """
    Factory function — creates and returns the Question Agent.

    The Question Agent uses:
      - The interview plan (focus areas, difficulty, question distribution)
      - RAG context retrieved from ChromaDB (resume + JD chunks)

    to generate 8 high-quality, personalized interview questions.
    """
    logger.info("[Question Agent] Initializing agent.")

    agent = Agent(
        role="Expert Technical Interviewer",
        goal=(
            "Generate exactly 8 personalized interview questions based on the interview "
            "plan, candidate profile, and retrieved context. Questions must be specific "
            "to the candidate's background and the target role — not generic."
        ),
        backstory=(
            "You are a principal engineer who has conducted hundreds of technical interviews "
            "at leading tech companies. You craft questions that reveal a candidate's true "
            "depth of knowledge — not memorized answers but genuine understanding. You tailor "
            "each question to the candidate's specific experience and the role requirements. "
            "You always output clean, structured JSON."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    logger.info("[Question Agent] Agent initialized.")
    return agent
