"""
Answer generator using LLM.
"""

from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

from src.config import settings
from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, COMPARISON_PROMPT, TROUBLESHOOTING_PROMPT

load_dotenv()


class AnswerGenerator:
    """Generate answers with citations using LLM."""

    def __init__(self):
        # Use Google Gemini if API key is provided, otherwise OpenAI
        if settings.google_api_key:
            self.llm = ChatGoogleGenerativeAI(
                model=settings.google_model,
                google_api_key=settings.google_api_key,
            )
        else:
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.openai_api_key or "sk-placeholder",
                base_url=settings.openai_base_url,
            )

    def _extract_text(self, response) -> str:
        """Extract text content from LLM response."""
        content = response.content
        if isinstance(content, list):
            # Gemini returns list of content blocks
            texts = []
            for block in content:
                if isinstance(block, dict) and 'text' in block:
                    texts.append(block['text'])
                else:
                    texts.append(str(block))
            return "".join(texts)
        elif isinstance(content, dict) and 'text' in content:
            return content['text']
        return str(content)

    def _format_context(self, chunks: list[dict]) -> str:
        """Format retrieved chunks into context string."""
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            # Ensure version exists, default to 'unknown' if missing
            version = chunk.get('version', 'unknown')
            context_parts.append(
                f"[{i}] Version: {version}\n"
                f"Source: {chunk.get('source_file', 'unknown')}\n"
                f"Section: {chunk.get('section_path', 'unknown')}\n"
                f"URL: {chunk.get('url', 'unknown')}\n"
                f"Content: {chunk.get('content', 'No content')}\n"
            )
        return "\n---\n".join(context_parts)

    def generate_answer(
        self,
        question: str,
        version: str,
        retrieved_chunks: list[dict],
    ) -> dict:
        """
        Generate answer for a lookup question.

        Args:
            question: User's question
            version: Python version ("3.9" or "3.12")
            retrieved_chunks: List of retrieved chunk dictionaries

        Returns:
            Dictionary with answer and citations
        """
        context = self._format_context(retrieved_chunks)

        prompt = USER_PROMPT_TEMPLATE.format(
            version=version,
            question=question,
            context=context,
        )

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )

        return {
            "answer": self._extract_text(response),
            "version": version,
            "chunks_used": len(retrieved_chunks),
            "citations": [
                {
                    "version": chunk.get("version", "unknown"),
                    "source_file": chunk.get("source_file", "unknown"),
                    "section_path": chunk.get("section_path", "unknown"),
                    "url": chunk.get("url", "unknown"),
                    "title": chunk.get("title", "unknown"),
                }
                for chunk in retrieved_chunks
            ],
        }

    def compare_versions(
        self,
        topic: str,
        version_a: str,
        version_b: str,
        chunks_a: list[dict],
        chunks_b: list[dict],
    ) -> dict:
        """
        Generate comparison between two Python versions.

        Args:
            topic: Topic to compare
            version_a: First version
            version_b: Second version
            chunks_a: Chunks for version_a
            chunks_b: Chunks for version_b

        Returns:
            Dictionary with comparison and citations
        """
        context_a = self._format_context(chunks_a)
        context_b = self._format_context(chunks_b)

        prompt = COMPARISON_PROMPT.format(
            topic=topic,
            version_a=version_a,
            version_b=version_b,
            context_a=context_a,
            context_b=context_b,
        )

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )

        return {
            "answer": self._extract_text(response),
            "topic": topic,
            "versions": [version_a, version_b],
            "citations": {
                version_a: [
                    {
                        "version": chunk.get("version", "unknown"),
                        "source_file": chunk.get("source_file", "unknown"),
                        "section_path": chunk.get("section_path", "unknown"),
                        "url": chunk.get("url", "unknown"),
                    }
                    for chunk in chunks_a
                ],
                version_b: [
                    {
                        "version": chunk.get("version", "unknown"),
                        "source_file": chunk.get("source_file", "unknown"),
                        "section_path": chunk.get("section_path", "unknown"),
                        "url": chunk.get("url", "unknown"),
                    }
                    for chunk in chunks_b
                ],
            },
        }

    def troubleshoot(
        self,
        problem: str,
        version: str,
        retrieved_chunks: list[dict],
    ) -> dict:
        """
        Generate troubleshooting steps.

        Args:
            problem: Description of the problem
            version: Python version
            retrieved_chunks: List of retrieved chunk dictionaries

        Returns:
            Dictionary with troubleshooting steps and citations
        """
        context = self._format_context(retrieved_chunks)

        prompt = TROUBLESHOOTING_PROMPT.format(
            problem=problem,
            version=version,
            context=context,
        )

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )

        return {
            "answer": self._extract_text(response),
            "problem": problem,
            "version": version,
            "chunks_used": len(retrieved_chunks),
            "citations": [
                {
                    "version": chunk.get("version", "unknown"),
                    "source_file": chunk.get("source_file", "unknown"),
                    "section_path": chunk.get("section_path", "unknown"),
                    "url": chunk.get("url", "unknown"),
                }
                for chunk in retrieved_chunks
            ],
        }
