"""
CrewAI Task Definitions — one function per agent task.

Each function returns a crewai.Task object. Tasks reference agent objects
passed in as arguments so the factory functions remain independent.

Interview Talking Point:
  "Tasks define what each agent must do (description + expected output).
   Agents provide the intelligence to execute those tasks. This separation
   of concerns makes the system modular and easy to extend."
"""

from crewai import Agent, Task


# ── Task 1: Resume Parsing ─────────────────────────────────────────────────────
def create_resume_task(agent: Agent) -> Task:
    return Task(
        description=(
            "You will be given the raw text extracted from a candidate's resume.\n\n"
            "Resume Text:\n"
            "```\n{resume_text}\n```\n\n"
            "Extract all relevant information and return ONLY a valid JSON object "
            "with this exact structure:\n"
            "{\n"
            '  "name": "full name",\n'
            '  "email": "email address or null",\n'
            '  "phone": "phone number or null",\n'
            '  "skills": ["skill1", "skill2", ...],\n'
            '  "projects": [\n'
            '    {"name": "...", "description": "...", "technologies": ["..."]}\n'
            "  ],\n"
            '  "experience": [\n'
            '    {"company": "...", "role": "...", "duration": "...", "responsibilities": ["..."]}\n'
            "  ],\n"
            '  "certifications": ["cert1", ...],\n'
            '  "education": [{"degree": "...", "institution": "...", "year": "..."}],\n'
            '  "years_of_experience": 0,\n'
            '  "seniority_level": "fresher|junior|mid|senior"\n'
            "}\n\n"
            "Seniority rules: 0 years = fresher, 1-2 years = junior, "
            "3-5 years = mid, 6+ years = senior.\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object containing: name, email, phone, skills list, "
            "projects list, experience list, certifications list, education list, "
            "years_of_experience integer, seniority_level string."
        ),
        agent=agent,
    )


# ── Task 2: Job Description Analysis ─────────────────────────────────────────
def create_job_task(agent: Agent) -> Task:
    return Task(
        description=(
            "You will be given the raw text of a job description.\n\n"
            "Job Description Text:\n"
            "```\n{jd_text}\n```\n\n"
            "Extract all relevant information and return ONLY a valid JSON object "
            "with this exact structure:\n"
            "{\n"
            '  "role": "job title",\n'
            '  "company": "company name or null",\n'
            '  "required_skills": ["skill1", "skill2", ...],\n'
            '  "preferred_skills": ["skill1", "skill2", ...],\n'
            '  "responsibilities": ["responsibility1", ...],\n'
            '  "qualifications": ["qualification1", ...],\n'
            '  "experience_required": "e.g. 3-5 years",\n'
            '  "seniority_level": "fresher|junior|mid|senior"\n'
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object containing: role, company, required_skills list, "
            "preferred_skills list, responsibilities list, qualifications list, "
            "experience_required string, seniority_level string."
        ),
        agent=agent,
    )


# ── Task 3: Skill Gap Analysis ────────────────────────────────────────────────
def create_skill_gap_task(agent: Agent, resume_task: Task, job_task: Task) -> Task:
    return Task(
        description=(
            "You have access to the candidate profile (from the Resume Agent) "
            "and the job profile (from the Job Agent).\n\n"
            "Using both outputs, perform a detailed skill gap analysis:\n"
            "1. Compare candidate skills against required and preferred job skills\n"
            "2. Calculate match score as a percentage (0-100)\n"
            "3. List matched skills (candidate has them)\n"
            "4. List missing skills (job requires them but candidate lacks them)\n"
            "5. List bonus skills (candidate has them but job doesn't require them)\n\n"
            "Return ONLY a valid JSON object with this structure:\n"
            "{\n"
            '  "match_score": 75,\n'
            '  "matched_skills": ["Python", "FastAPI", ...],\n'
            '  "missing_skills": ["Kubernetes", "Ollama", ...],\n'
            '  "bonus_skills": ["React", ...],\n'
            '  "summary": "Brief 2-sentence analysis summary"\n'
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object containing: match_score integer, matched_skills list, "
            "missing_skills list, bonus_skills list, summary string."
        ),
        agent=agent,
        context=[resume_task, job_task],
    )


# ── Task 4: Interview Planning ────────────────────────────────────────────────
def create_planning_task(agent: Agent, skill_gap_task: Task, resume_task: Task) -> Task:
    return Task(
        description=(
            "You have access to the skill gap analysis and candidate profile.\n\n"
            "Design a personalized interview strategy based on:\n"
            "- Candidate seniority level (from resume)\n"
            "- Missing skills (from skill gap analysis)\n"
            "- Match score (from skill gap analysis)\n\n"
            "Strategy guidelines:\n"
            "- Fresher/Junior: Focus on technical basics, project walkthroughs, fundamentals\n"
            "- Mid-level: Focus on practical application, problem-solving, system design basics\n"
            "- Senior: Focus on architecture decisions, system design, leadership scenarios\n\n"
            "Return ONLY a valid JSON object with this structure:\n"
            "{\n"
            '  "strategy": "fresher|experienced",\n'
            '  "seniority_level": "fresher|junior|mid|senior",\n'
            '  "focus_areas": ["Python fundamentals", "FastAPI", ...],\n'
            '  "difficulty_level": "easy|medium|hard",\n'
            '  "question_distribution": {\n'
            '    "technical": 60,\n'
            '    "behavioral": 20,\n'
            '    "project_based": 20\n'
            "  },\n"
            '  "total_questions": 8,\n'
            '  "interview_rationale": "Brief explanation of strategy choice"\n'
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object containing: strategy, seniority_level, focus_areas list, "
            "difficulty_level, question_distribution dict, total_questions integer, "
            "interview_rationale string."
        ),
        agent=agent,
        context=[skill_gap_task, resume_task],
    )


# ── Task 5: Question Generation ────────────────────────────────────────────────
def create_question_task(agent: Agent, planning_task: Task) -> Task:
    return Task(
        description=(
            "You have access to the interview plan (from the Planning Agent).\n\n"
            "Additional Context from Resume and Job Description (RAG Retrieved):\n"
            "```\n{rag_context}\n```\n\n"
            "Generate exactly 8 personalized interview questions based on:\n"
            "- The interview plan's focus areas and difficulty level\n"
            "- The candidate's specific projects and experience (from RAG context)\n"
            "- The job's required skills\n"
            "- The question distribution (technical/behavioral/project-based)\n\n"
            "Each question must reference specific details from the candidate's "
            "background — avoid generic questions like 'What is Python?'\n\n"
            "Return ONLY a valid JSON object with this structure:\n"
            "{\n"
            '  "questions": [\n'
            "    {\n"
            '      "id": 1,\n'
            '      "category": "technical|behavioral|project_based",\n'
            '      "topic": "specific topic name",\n'
            '      "question": "the full question text",\n'
            '      "expected_keywords": ["keyword1", "keyword2", ...],\n'
            '      "difficulty": "easy|medium|hard"\n'
            "    }\n"
            "  ]\n"
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object with a 'questions' array of exactly 8 question objects, "
            "each with id, category, topic, question, expected_keywords, difficulty."
        ),
        agent=agent,
        context=[planning_task],
    )


# ── Task 6: Interview Turn ────────────────────────────────────────────────────
def create_interview_task(agent: Agent) -> Task:
    return Task(
        description=(
            "You are conducting a technical interview. Here is the current state:\n\n"
            "Current Question (Q{question_number}/{total_questions}):\n"
            "{current_question}\n\n"
            "Candidate's Answer:\n"
            "{user_answer}\n\n"
            "Conversation History:\n"
            "{conversation_history}\n\n"
            "Remaining Questions Count: {questions_remaining}\n\n"
            "Your task:\n"
            "1. Assess whether the answer adequately covers the key points\n"
            "2. If the answer is incomplete or vague → generate ONE targeted follow-up question\n"
            "3. If the answer is sufficient → acknowledge and signal to move to next question\n"
            "4. If this was the last question AND answer is complete → signal interview complete\n\n"
            "Rules:\n"
            "- Maximum 1 follow-up per question (don't loop endlessly)\n"
            "- If there was already a follow-up for this question, move to next\n"
            "- Keep your tone professional and encouraging\n"
            "- Never reveal scoring during the interview\n\n"
            "Return ONLY a valid JSON object:\n"
            "{\n"
            '  "action": "follow_up|next_question|complete",\n'
            '  "response_text": "Professional acknowledgment of their answer (1-2 sentences)",\n'
            '  "follow_up_question": "Follow-up question text (only if action=follow_up, else null)",\n'
            '  "transition_message": "Transition to next topic (only if action=next_question, else null)"\n'
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object with action (follow_up|next_question|complete), "
            "response_text, and either follow_up_question or transition_message."
        ),
        agent=agent,
    )


# ── Task 7: Evaluation ────────────────────────────────────────────────────────
def create_evaluation_task(agent: Agent) -> Task:
    return Task(
        description=(
            "You are evaluating a completed technical interview.\n\n"
            "Full Interview Conversation:\n"
            "{conversation}\n\n"
            "Score each answer on three dimensions (0-10 each):\n"
            "- Technical Accuracy: Correctness of technical content\n"
            "- Completeness: Coverage of key concepts\n"
            "- Communication: Clarity, structure, and articulation\n\n"
            "Also provide:\n"
            "- Brief feedback per question (1-2 sentences)\n"
            "- Overall summary assessment\n"
            "- Aggregate scores (average of all per-question scores)\n\n"
            "Return ONLY a valid JSON object with this structure:\n"
            "{\n"
            '  "overall_score": 75,\n'
            '  "technical_score": 72,\n'
            '  "completeness_score": 78,\n'
            '  "communication_score": 80,\n'
            '  "summary": "Overall assessment in 3-4 sentences",\n'
            '  "per_question": [\n'
            "    {\n"
            '      "question_number": 1,\n'
            '      "question": "question text",\n'
            '      "answer_summary": "brief summary of candidate answer",\n'
            '      "technical_score": 8,\n'
            '      "completeness_score": 7,\n'
            '      "communication_score": 9,\n'
            '      "feedback": "Constructive feedback in 1-2 sentences"\n'
            "    }\n"
            "  ]\n"
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object with overall_score, technical_score, completeness_score, "
            "communication_score, summary, and per_question array."
        ),
        agent=agent,
    )


# ── Task 8: Roadmap Generation ────────────────────────────────────────────────
def create_roadmap_task(agent: Agent, evaluation_task: Task) -> Task:
    return Task(
        description=(
            "You have access to the interview evaluation scorecard.\n\n"
            "Missing Skills (from skill gap analysis):\n"
            "{missing_skills}\n\n"
            "Based on the scorecard and missing skills, create a personalized "
            "learning roadmap. Focus on:\n"
            "1. Skills with low scores in the interview (weak areas)\n"
            "2. Missing required skills from the job description\n"
            "3. Practical, realistic learning timeline (4-12 weeks)\n\n"
            "Return ONLY a valid JSON object with this structure:\n"
            "{\n"
            '  "weak_areas": ["area1", "area2", ...],\n'
            '  "learning_plan": [\n'
            "    {\n"
            '      "skill": "skill name",\n'
            '      "priority": "high|medium|low",\n'
            '      "reason": "Why this skill matters for the role",\n'
            '      "resources": [\n'
            '        {"type": "course|book|documentation|practice", "title": "...", "url_or_description": "..."}\n'
            "      ],\n"
            '      "estimated_weeks": 2\n'
            "    }\n"
            "  ],\n"
            '  "next_steps": [\n'
            '    "Immediate action item 1",\n'
            '    "Immediate action item 2",\n'
            '    "Immediate action item 3"\n'
            "  ]\n"
            "}\n\n"
            "Return ONLY the JSON object. No explanation or extra text."
        ),
        expected_output=(
            "A valid JSON object with weak_areas list, learning_plan array "
            "(each with skill, priority, reason, resources, estimated_weeks), "
            "and next_steps list."
        ),
        agent=agent,
        context=[evaluation_task],
    )
