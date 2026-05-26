def _get_latest_messages(trace):
    events = trace.get("events", [])

    if not events:
        return []

    latest_event = events[-1]

    if isinstance(latest_event, dict):
        return latest_event.get("messages", [])

    return []


def _stringify_content(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))

        return "".join(parts)

    return str(content)


def extract_final_response(trace):
    messages = _get_latest_messages(trace)

    for msg in reversed(messages):
        message_type = getattr(msg, "type", "")
        tool_calls = getattr(msg, "tool_calls", None) or []

        if message_type == "ai" and not tool_calls:
            return _stringify_content(getattr(msg, "content", ""))

    return ""


def extract_used_tools(trace):
    messages = _get_latest_messages(trace)
    tools = []

    for msg in messages:
        tool_calls = getattr(msg, "tool_calls", None) or []

        for tool_call in tool_calls:
            tool_name = tool_call.get("name")

            if tool_name and tool_name not in tools:
                tools.append(tool_name)

    return tools


def extract_tool_outputs(trace):
    messages = _get_latest_messages(trace)
    outputs = []

    for msg in messages:
        if getattr(msg, "type", "") == "tool":
            outputs.append(_stringify_content(getattr(msg, "content", "")))

    return outputs
