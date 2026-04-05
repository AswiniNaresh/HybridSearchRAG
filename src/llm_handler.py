import logging
from typing import List, Dict
from importlib import reload
import langchain_groq
reload(langchain_groq)
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

from src.config import (
    GROQ_API_KEY,
    LLM_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
)

logger = logging.getLogger(__name__)


class LLMHandler:
    """Handle LLM operations using Groq."""

    def __init__(self):
        if not GROQ_API_KEY:
            logger.warning("GROQ_API_KEY not set.")

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model="llama-3.1-8b-instant",
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )

        self.prompt_template = PromptTemplate.from_template(
            """You are a helpful AI assistant. Answer the question based on the provided context.

Context:
{context}

Question:
{question}

Answer:"""
        )

        # ✅ NEW: Runnable chain (replaces LLMChain)
        self.chain = self.prompt_template | self.llm

        logger.info(f"LLMHandler initialized with model: {LLM_MODEL}")

    def generate_response(
        self, question: str, context: List[Dict], max_context: int = 3
    ) -> str:

        context_text = ""
        for i, doc in enumerate(context[:max_context], 1):
            text = doc.get("text", "")
            score = doc.get("similarity_score", 0)
            context_text += f"\n[Document {i} (Relevance: {score:.2f})]:\n{text}\n"

        if not context_text:
            context_text = "No relevant context found."

        try:
            # ✅ NEW: invoke instead of run
            response = self.chain.invoke({
                "context": context_text,
                "question": question
            })

            # ChatGroq returns AIMessage
            return response.content.strip()

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def generate_response_with_metadata(
        self, question: str, context: List[Dict], max_context: int = 3
    ) -> Dict:

        response = self.generate_response(question, context, max_context)

        return {
            "response": response,
            "question": question,
            "context_used": len(context[:max_context]),
            "model": LLM_MODEL,
        }

    def test_connection(self) -> bool:
        try:
            response = self.llm.invoke("Say hello")

            logger.info("LLM connection test successful")
            return True

        except Exception as e:
            logger.error(f"LLM connection test failed: {e}")
            return False