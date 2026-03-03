import json
import re

def check_reviewer_result(response: str, min_score: int = 70) -> bool:
    """
    Parses the reviewer agent's response and checks if the score meets the minimum threshold.
    """
    try:
        # Attempt to extract JSON from markdown code blocks
        json_match = re.search(r"```json\s*(\{.*?\})\s*```", response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Fallback: try to find the first '{' and last '}'
            start = response.find('{')
            end = response.rfind('}')
            if start != -1 and end != -1:
                json_str = response[start:end+1]
            else:
                json_str = response

        data = json.loads(json_str)
        score = data.get("score", 0)
        
        print(f"DEBUG: Reviewer Score: {score}")
        
        return score >= min_score
    except json.JSONDecodeError:
        print("DEBUG: Failed to parse JSON from reviewer response.")
        return False
    except Exception as e:
        print(f"DEBUG: Error checking reviewer result: {e}")
        return False

# Callback function for the loop agent.
def loop_callback(response):
    print("Loop callback processing...")
    if check_reviewer_result(response):
        print("Review passed with sufficient score. Stopping loop.")
        raise StopIteration("Score threshold reached")
    return response