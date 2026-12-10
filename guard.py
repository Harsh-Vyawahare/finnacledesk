"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E or e followed by 3-4 digits, as whole words)
    pattern = r"\b[Ee]\d{3,4}\b"
    matches = re.findall(pattern, text)
    
    # Check if any match is a different employee's ID (case-insensitive)
    for match in matches:
        if match.upper() != asker_id.upper():
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other employee IDs found, allow the message through
    return None
