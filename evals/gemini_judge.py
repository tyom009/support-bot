import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from deepeval.models import DeepEvalBaseLLM


# ---------------------------------------------------------
# Load environment variables
# ---------------------------------------------------------

ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_FILE)


# ---------------------------------------------------------
# Gemini Judge
# ---------------------------------------------------------

class GeminiJudge(DeepEvalBaseLLM):

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing from .env"
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

        self.model_name = "gemini-3.5-flash-lite"


    # -----------------------------------------------------
    # Required by DeepEval
    # -----------------------------------------------------

    def load_model(self):
        return self.client


    # -----------------------------------------------------
    # Synchronous generation
    # -----------------------------------------------------

    def generate(self, prompt: str) -> str:

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        return response.text


    # -----------------------------------------------------
    # Asynchronous generation
    # -----------------------------------------------------

    async def a_generate(self, prompt: str) -> str:

        response = await self.client.aio.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        return response.text


    # -----------------------------------------------------
    # Model name for DeepEval
    # -----------------------------------------------------

    def get_model_name(self):
        return self.model_name