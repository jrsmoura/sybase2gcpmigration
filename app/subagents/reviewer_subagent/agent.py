from google.adk.agents.llm_agent import Agent
from ...config import config
from .prompt import REVIEWER_PROMPT


def create_reviewer_agent(name: str) -> Agent:
    return Agent(
        model=config.reviewer_model,
        name=name,
        description='Revisa código SQL quanto a qualidade, performance e corretude. SAÍDA INTERNA - NÃO MOSTRAR AO USUÁRIO.',
        instruction=REVIEWER_PROMPT,
        tools=[],
    )
