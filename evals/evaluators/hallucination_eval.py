import os
import re
from textwrap import dedent

from langchain_anthropic import ChatAnthropic
from pydantic import BaseModel, Field

from utils.extractors import extract_final_response, extract_tool_outputs


class HallucinationAssessment(BaseModel):
    hallucination: int = Field(
        description="1 when the final response contains unsupported or contradicted claims, else 0."
    )
    confidence: float = Field(
        description="Confidence score from 0.0 to 1.0 for the judgment."
    )
    groundedness_score: float = Field(
        description="How well the final response is supported by available evidence from 0.0 to 1.0."
    )
    unsupported_claims: list[str] = Field(
        default_factory=list,
        description="Claims in the final response that are not supported by the tool outputs.",
    )
    contradicted_claims: list[str] = Field(
        default_factory=list,
        description="Claims in the final response that conflict with the tool outputs.",
    )
    reasoning: str = Field(
        description="Short explanation focused on evidence support."
    )


class HallucinationEvaluator:
    MAX_EVIDENCE_CHARS = 6000
    MAX_RESPONSE_CHARS = 2500

    def __init__(self, model_name=None):
        selected_model = model_name or os.getenv(
            "HALLUCINATION_EVAL_MODEL",
            "claude-haiku-4-5-20251001",
        )
        self.judge = ChatAnthropic(
            model_name=selected_model,
            temperature=0,
        ).with_structured_output(HallucinationAssessment)

    def extract_numbers(self, text):
        return re.findall(r"\d+\.\d+|\d+", text)

    def _build_evidence(self, tool_outputs):
        cleaned_outputs = []

        for index, output in enumerate(tool_outputs, start=1):
            text = str(output).strip()

            if not text:
                continue

            cleaned_outputs.append(f"[Tool Output {index}]\n{text}")

        evidence = "\n\n".join(cleaned_outputs)
        return evidence[: self.MAX_EVIDENCE_CHARS]

    def _fallback_numeric_check(self, tool_outputs, final_response, error=None):
        tool_numbers = []

        for output in tool_outputs:
            tool_numbers.extend(self.extract_numbers(output))

        response_numbers = self.extract_numbers(final_response)

        unsupported_numbers = [
            number for number in response_numbers if number not in tool_numbers
        ]

        hallucination_detected = bool(unsupported_numbers)

        return {
            "hallucination": 1 if hallucination_detected else 0,
            "confidence": 0.3,
            "groundedness_score": 0.4 if hallucination_detected else 0.7,
            "unsupported_claims": unsupported_numbers,
            "contradicted_claims": [],
            "reasoning": (
                "Fallback numeric-only hallucination check used because the "
                "LLM-based evaluator was unavailable."
            ),
            "tool_numbers": tool_numbers,
            "response_numbers": response_numbers,
            "evaluation_mode": "fallback_numeric",
            "evaluator_error": str(error) if error else None,
        }

    def evaluate(self, trace):
        tool_outputs = extract_tool_outputs(trace)
        final_response = extract_final_response(trace).strip()

        if not final_response:
            return {
                "hallucination": 0,
                "confidence": 1.0,
                "groundedness_score": 1.0,
                "unsupported_claims": [],
                "contradicted_claims": [],
                "reasoning": "No final response was produced, so no hallucination was detected.",
                "tool_numbers": [],
                "response_numbers": [],
                "evaluation_mode": "empty_response",
            }

        evidence = self._build_evidence(tool_outputs)
        truncated_response = final_response[: self.MAX_RESPONSE_CHARS]

        prompt = dedent(
            """
            You are evaluating whether an agent's final answer is grounded in the evidence returned by tools.

            Judge ONLY using the provided tool evidence.
            Mark hallucination = 1 if the final response contains any material claim that:
            - is not supported by the tool evidence, or
            - is contradicted by the tool evidence.

            Do NOT mark hallucination for:
            - harmless paraphrasing,
            - formatting changes,
            - high-level summaries that stay faithful to the evidence,
            - uncertainty statements like "I don't know" or "the tools did not provide this."

            If there are no tool outputs, then any concrete factual answer presented as true should be treated as unsupported.
            Focus on material claims, not tiny wording differences.

            TOOL EVIDENCE:
            {evidence}

            FINAL RESPONSE:
            {final_response}
            """
        ).format(
            evidence=evidence if evidence else "[No tool outputs were produced.]",
            final_response=truncated_response,
        )

        try:
            assessment = self.judge.invoke(prompt)
        except Exception as error:
            return self._fallback_numeric_check(
                tool_outputs=tool_outputs,
                final_response=final_response,
                error=error,
            )

        tool_numbers = []
        for output in tool_outputs:
            tool_numbers.extend(self.extract_numbers(output))

        response_numbers = self.extract_numbers(final_response)

        return {
            "hallucination": assessment.hallucination,
            "confidence": assessment.confidence,
            "groundedness_score": assessment.groundedness_score,
            "unsupported_claims": assessment.unsupported_claims,
            "contradicted_claims": assessment.contradicted_claims,
            "reasoning": assessment.reasoning,
            "tool_numbers": tool_numbers,
            "response_numbers": response_numbers,
            "evaluation_mode": "llm_groundedness",
        }
