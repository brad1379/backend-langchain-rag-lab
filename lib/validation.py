"""Request validation helpers for POST /api/ask."""

from lib.config import MAX_QUESTION_LENGTH, MIN_QUESTION_LENGTH


def validate_question_payload(payload):
    """Validate the JSON body for POST /api/ask.

    Return:
        (question, None) when valid
        (None, error_dict) when invalid
    """

    # the body has to be a JSON object
    if not isinstance(payload, dict):
        return None, {
            "error": "invalid_request",
            "message": "Request body must be a JSON object.",
        }

    # question field is required
    if "question" not in payload:
        return None, {
            "error": "missing_question",
            "message": "The question field is required.",
        }

    question = payload["question"]

    # question has to be a string
    if not isinstance(question, str):
        return None, {
            "error": "invalid_question",
            "message": "The question must be a string.",
        }

    question = question.strip()

    if question == "":
        return None, {
            "error": "empty_question",
            "message": "The question cannot be blank.",
        }

    if len(question) < MIN_QUESTION_LENGTH:
        return None, {
            "error": "short_question",
            "message": f"The question must be at least {MIN_QUESTION_LENGTH} characters.",
        }

    if len(question) > MAX_QUESTION_LENGTH:
        return None, {
            "error": "long_question",
            "message": f"The question must be {MAX_QUESTION_LENGTH} characters or less.",
        }

    return question, None
