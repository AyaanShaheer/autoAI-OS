import json
import structlog
from typing import Optional

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from .schemas import ArchitectureOutput, ArchitectRequest
from .prompts import ARCHITECT_SYSTEM_PROMPT, ARCHITECT_USER_PROMPT

logger = structlog.get_logger()


class ArchitectAgent:
    def __init__(self, settings):
        self.settings = settings
        self._primary_llm = self._build_primary()
        self._fallback_llm = self._build_fallback()

    def _build_primary(self):
        if self.settings.llm_primary == "groq" and self.settings.groq_api_key:
            logger.info("llm.primary", provider="groq", model=self.settings.groq_model)
            return ChatGroq(
                api_key=self.settings.groq_api_key,
                model=self.settings.groq_model,
                temperature=0.3,
                max_tokens=4096,
            )
        return None

    def _build_fallback(self):
        if self.settings.gemini_api_key:
            logger.info("llm.fallback", provider="gemini", model=self.settings.gemini_model)
            return ChatGoogleGenerativeAI(
                google_api_key=self.settings.gemini_api_key,
                model=self.settings.gemini_model,
                temperature=0.3,
                max_output_tokens=4096,
            )
        return None

    async def design(self, request: ArchitectRequest) -> ArchitectureOutput:
        """Core method: takes an idea, returns full architecture."""
        prompt = ARCHITECT_USER_PROMPT.format(
            idea=request.idea,
            constraints=", ".join(request.constraints or ["none"]),
            target_scale=request.target_scale or "medium",
        )

        messages = [
            SystemMessage(content=ARCHITECT_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]

        raw_response = await self._invoke_with_fallback(messages)
        return self._parse_response(raw_response)

    async def _invoke_with_fallback(self, messages: list) -> str:
        """Try primary LLM, fall back to secondary on failure."""
        llm = self._primary_llm or self._fallback_llm
        if not llm:
            raise RuntimeError(
                "No LLM configured. Set GROQ_API_KEY or GEMINI_API_KEY in .env"
            )

        try:
            logger.info("llm.invoke", provider=self.settings.llm_primary)
            response = await llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.warning("llm.primary_failed", error=str(e), fallback="gemini")
            if self._fallback_llm and llm != self._fallback_llm:
                response = await self._fallback_llm.ainvoke(messages)
                return response.content
            raise

    def _parse_response(self, raw: str) -> ArchitectureOutput:
        """Parse LLM JSON response into validated Pydantic model."""
        # Strip markdown code fences if present
        clean = raw.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            clean = "\n".join(lines[1:-1])

        try:
            data = json.loads(clean)
            return ArchitectureOutput(**data)
        except (json.JSONDecodeError, Exception) as e:
            logger.error("parse.failed", error=str(e), raw_length=len(raw))
            raise ValueError(f"LLM returned invalid JSON: {e}\n\nRaw: {raw[:500]}")
