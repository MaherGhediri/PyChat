"""Generation module for answers with citations."""

from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, COMPARISON_PROMPT
from .generator import AnswerGenerator

__all__ = ["SYSTEM_PROMPT", "USER_PROMPT_TEMPLATE", "COMPARISON_PROMPT", "AnswerGenerator"]
