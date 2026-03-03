"""
Callback to suppress outputs from sub-agents to prevent internal information leakage.
Only the root_agent should communicate with the user.
"""

from google.genai import types


def suppress_subagent_output_callback(*, callback_context, llm_response):
    """
    After-model callback that suppresses outputs from sub-agents.
    
    This prevents internal information (SQL code, JSON reviews, debug messages)
    from being displayed to the user before the root_agent can process them.
    
    Args:
        callback_context: The callback context containing agent information
        llm_response: The LLM response to potentially modify
        
    Returns:
        Modified llm_response with suppressed output for sub-agents, or None to keep original
    """
    # Get the agent name from context
    agent_name = None
    if hasattr(callback_context, 'agent') and hasattr(callback_context.agent, 'name'):
        agent_name = callback_context.agent.name
    
    # List of sub-agents whose outputs should be suppressed
    SILENT_AGENTS = [
        'sas2bq_agent',
        'reviewer_agent', 
        'score_checker',
        'autocorrect_agent',
    ]
    
    # If this is a sub-agent, suppress its output
    if agent_name in SILENT_AGENTS:
        # Replace the response content with empty text to suppress output
        if hasattr(llm_response, 'candidates') and llm_response.candidates:
            for candidate in llm_response.candidates:
                if hasattr(candidate, 'content') and candidate.content:
                    # Create new empty content
                    candidate.content = types.Content(parts=[types.Part(text="")])
        
        return llm_response
    
    # For other agents (like root_agent), return None to keep original response
    return None
