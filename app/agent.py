# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Root Agent - Orquestrador principal da conversão SAS para BigQuery e Spanner.

Implementa arquitetura LoopAgent com refinamento iterativo:
- SequentialAgent: Conversão → Revisão → Refinamento
- LoopAgent: Executa até 3 iterações ou score >= 90
- Root Agent: Interface com usuário e delegação
"""

from google.adk import Agent, agents
from google.adk.tools import AgentTool
from .config import config
from .prompt import ROOT_PROMPT
from .tools.create_sql_file import create_sql_file
from .tools.process_sas_upload import process_sas_upload
from .tools.link_creator import create_download_link
from .callbacks.preprocess_upload import preprocess_file_upload_callback

# Import subagents - conversor agents (database-specific)
from .subagents.bigquery_subagent.agent import sas2bq_agent
from .subagents.spanner_subagent.agent import sas2spanner_agent

# Import subagents - shared reviewer and refinement agent factories
from .subagents.reviewer_subagent.agent import create_reviewer_agent
from .subagents.refinement_subagent.agent import create_autocorrect_agent

# Configuration
MAX_REFINEMENT_ITERATIONS = 3

# create_link_to_download agent removed - replaced by direct tool usage

# Step 1: Create sequential flow - Convert -> Review -> Refine
# Create agents inline to avoid parent conflicts on module reload
conversion_validation_refinement_sequence = agents.SequentialAgent(
    name="conversion_validation_refinement_sequence",
    description=(
        "Execução sequencial: Converte SAS para BigQuery, "
        "valida qualidade do código e aplica refinamentos se necessário"
    ),
    sub_agents=[
        sas2bq_agent,                                        # 1. Conversor
        create_reviewer_agent('bq_reviewer_agent'),          # 2. Reviewer
        create_autocorrect_agent('bq_autocorrect_agent'),    # 3. Refinamento
    ],
)


# Step 2: Wrap in LoopAgent for iterative refinement
sas2bq_refinement_loop = agents.LoopAgent(
    name="sas2bq_refinement_loop",
    description=(
        "Loop de refinamento iterativo com validação de qualidade. "
        "Converte código SAS, valida qualidade e refina até 3 vezes "
        "até atingir score >= 90 ou máximo de iterações. "
        "SAÍDA INTERNA - NÃO MOSTRAR AO USUÁRIO."
    ),
    sub_agents=[conversion_validation_refinement_sequence],
    # Maximum 3 attempts (hard limit)
    max_iterations=MAX_REFINEMENT_ITERATIONS,
)


# Step 3: Convert LoopAgent to AgentTool
convert_sas_to_bigquery = AgentTool(sas2bq_refinement_loop)


# --- Spanner Pipeline ---

# Step 1: Sequential flow for Spanner - Convert -> Review -> Refine
spanner_conversion_validation_refinement_sequence = agents.SequentialAgent(
    name="spanner_conversion_validation_refinement_sequence",
    description=(
        "Execução sequencial: Converte SAS para Spanner SQL, "
        "valida qualidade do código e aplica refinamentos se necessário"
    ),
    sub_agents=[
        sas2spanner_agent,                                         # 1. Conversor
        create_reviewer_agent('spanner_reviewer_agent'),           # 2. Reviewer
        create_autocorrect_agent('spanner_autocorrect_agent'),     # 3. Refinamento
    ],
)

# Step 2: Wrap in LoopAgent for iterative refinement
sas2spanner_refinement_loop = agents.LoopAgent(
    name="sas2spanner_refinement_loop",
    description=(
        "Loop de refinamento iterativo com validação de qualidade. "
        "Converte código SAS, valida qualidade e refina até 3 vezes "
        "até atingir score >= 90 ou máximo de iterações. "
        "SAÍDA INTERNA - NÃO MOSTRAR AO USUÁRIO."
    ),
    sub_agents=[spanner_conversion_validation_refinement_sequence],
    max_iterations=MAX_REFINEMENT_ITERATIONS,
)

# Step 3: Convert LoopAgent to AgentTool
convert_sas_to_spanner = AgentTool(sas2spanner_refinement_loop)


# Step 4: Root Agent - Main entry point
root_agent = Agent(
    model=config.root_agent_model,
    name="root_agent",
    description=(
        "Orquestrador especializado em conversão SAS para BigQuery e Spanner. "
        "Converte código SAS para BigQuery SQL ou Spanner SQL moderno e otimizado usando "
        "refinamento iterativo automático (até 3 tentativas) para atingir "
        "código de qualidade de produção (score >= 90). "
        "Apresenta resultados ao usuário de forma clara e profissional em português. "
        "Se o usuário solicitar um link para download, use a ferramenta create_download_link."
    ),
    instruction=ROOT_PROMPT,
    tools=[
        convert_sas_to_bigquery,  # BigQuery conversion tool (LoopAgent as tool)
        convert_sas_to_spanner,   # Spanner conversion tool (LoopAgent as tool)
        create_sql_file,          # Save final SQL to file
        process_sas_upload,       # Process file uploads
        create_download_link,     # Create link to download
    ],
    before_model_callback=preprocess_file_upload_callback,
)
