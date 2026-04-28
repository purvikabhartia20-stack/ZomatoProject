from llm_connector import LLMConnector
from models import RecommendationRequest, RecommendationResponse
from parser import parse_and_normalize_output
from prompt_engine import SYSTEM_PROMPT, build_user_prompt


class RecommendationService:
    def __init__(self, connector: LLMConnector) -> None:
        self.connector = connector

    def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        user_prompt = build_user_prompt(
            preference_payload=request.preference_payload,
            candidates=request.candidates,
            top_n=request.top_n,
        )
        llm_raw_output = self.connector.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
        return parse_and_normalize_output(
            llm_raw_output=llm_raw_output,
            candidates=request.candidates,
            top_n=request.top_n,
        )
