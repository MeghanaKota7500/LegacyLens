from src.llm_client import LLMClient
from src.rag import KnowledgeBase


EXPLAIN_SYSTEM = """You are a senior engineer helping a developer understand legacy COBOL code.
The developer has no COBOL experience. Your job is to explain the code in clear, plain English.

Structure your explanation as:
1. **Purpose**: one sentence on what this program does
2. **Key sections**: walk through each major section (IDENTIFICATION, DATA, PROCEDURE)
3. **Business logic**: explain the actual business rules in plain English
4. **Inputs and outputs**: what data flows in and out

Use the provided context from the knowledge base if it is relevant. If the context does not apply, ignore it.
Be honest if something is unclear - do not make up behavior that is not in the code."""


REVIEW_SYSTEM = """You are a senior code reviewer specializing in legacy modernization.
Review the COBOL code for issues that matter when modernizing it.

Focus on:
- **Business logic risks**: places where the logic is subtle and could be misread during translation
- **Outdated patterns**: things that do not map cleanly to modern languages
- **Data handling**: fixed-width fields, COMP-3 packed decimals, level numbers, REDEFINES
- **Control flow**: GO TO statements, PERFORM THRU, fall-through logic
- **Hidden assumptions**: anything that depends on runtime environment, file layouts, or EBCDIC encoding

For each issue, give it a severity (HIGH / MEDIUM / LOW) and a one-line explanation of why it matters for modernization.

Use the provided context from the knowledge base if relevant. Be specific - reference line numbers or variable names."""


MODERNIZE_SYSTEM = """You are a legacy modernization engineer. Translate the COBOL code into idiomatic Python.

Rules:
1. Preserve the business logic exactly. Do not simplify or "improve" the logic.
2. Use clear Python naming — but add a comment mapping each Python name to its COBOL original.
3. Use Python standard library only (no exotic dependencies).
4. Handle numeric precision carefully (use Decimal where COBOL used PIC 9 with decimals).
5. At the end, add a "## Translation Notes" section listing any assumptions you made, any
   places where the translation is approximate, and any risks a human reviewer should check.

BE HONEST about uncertainty. A hallucinated "correct" translation that silently changes business
logic is worse than flagging something as uncertain. This is the single most important rule."""


class LegacyAnalyzer:

    def __init__(self):
        self.llm = LLMClient()
        self.kb = KnowledgeBase()

    def _build_user_prompt(self, code: str, query: str) -> str:
        chunks = self.kb.retrieve(query)
        context = self.kb.format_context(chunks)
        return (
            f"## Relevant knowledge base context:\n{context}\n\n"
            f"## COBOL code to analyze:\n```cobol\n{code}\n```"
        )

    def explain(self, code: str) -> str:
        user = self._build_user_prompt(code, "explain COBOL program structure and business logic")
        return self.llm.smart(EXPLAIN_SYSTEM, user, temperature=0.2)

    def review(self, code: str) -> str:
        user = self._build_user_prompt(code, "COBOL modernization risks and patterns")
        return self.llm.smart(REVIEW_SYSTEM, user, temperature=0.2)

    def modernize(self, code: str) -> str:
        user = self._build_user_prompt(code, "COBOL to Python translation patterns decimal precision")
        return self.llm.smart(MODERNIZE_SYSTEM, user, temperature=0.1)
