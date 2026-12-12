from core.models import response_model
from core.config import RESPONSE_MODEL_NAME


def generate_response(final_prompt):
    response = response_model.messages.create(
        model=RESPONSE_MODEL_NAME,
        max_tokens=2048,
        messages=[
            {"role": "user", "content": final_prompt}
        ]
    )

    answer = response.content[0].text

    return answer