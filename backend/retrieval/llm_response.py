from backend.core.models import response_model
from backend.core.config import RESPONSE_MODEL_NAME


def generate_response(final_prompt):
    print(RESPONSE_MODEL_NAME)
    response = response_model.models.generate_content(
        model=RESPONSE_MODEL_NAME,
        contents=final_prompt,
        config={
            "max_output_tokens": 2048
        }
    )


    return response.text