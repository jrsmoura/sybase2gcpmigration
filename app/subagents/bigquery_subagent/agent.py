from google.adk.agents.llm_agent import Agent
from ...config import config
from .prompt import MAIN_PROMPT

sas2bq_agent = Agent(
    model=config.root_agent_model,
    name='sas2bq_agent',
    description='Assistente especializado em converter scripts SAS para BigQuery SQL',
    instruction=MAIN_PROMPT,
    tools=[],
)
