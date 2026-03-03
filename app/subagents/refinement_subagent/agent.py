from google.adk.agents.llm_agent import Agent
from ...config import config
from .prompt import AUTOCORRECT_PROMPT


def create_autocorrect_agent(name: str) -> Agent:
    return Agent(
        model=config.root_agent_model,
        name=name,
        description='Aplica correções ao código SQL baseado no feedback do revisor para melhorar a pontuação de qualidade. SAÍDA INTERNA - NÃO MOSTRAR AO USUÁRIO.',
        instruction=AUTOCORRECT_PROMPT,
        tools=[],
    )
