import json


def build_messages(system_prompt='', few_shot_prompt='', history=None, user_prompt=''):
    messages = []

    if system_prompt:
        messages.append({'role': 'system', 'content': system_prompt})

    if few_shot_prompt:
        try:
            messages += json.loads(few_shot_prompt)
        except Exception:
            pass

    if history:
        messages.extend(history)

    if user_prompt:
        messages.append({'role': 'user', 'content': user_prompt})

    return messages


def get_llm_response(
    client,
    *,
    system_prompt='',
    few_shot_prompt='',
    history=None,
    user_prompt='',
    model='qwen3-max',
    temperature=0.7,
    stream=False
):
    messages = build_messages(
        system_prompt=system_prompt,
        few_shot_prompt=few_shot_prompt,
        history=history,
        user_prompt=user_prompt
    )

    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        stream=stream
    )

    if not stream:
        return resp.choices[0].message.content

    return resp
