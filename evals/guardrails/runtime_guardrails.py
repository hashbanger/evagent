class RuntimeGuardrails:

    MAX_TOOL_CALLS = 5

    def check(self, trace):

        tool_calls = 0

        for event in trace["events"]:

            if "tools" in event:
                tool_calls += 1

        violations = []

        if tool_calls > self.MAX_TOOL_CALLS:
            violations.append("Too many tool calls")

        return {"violations": violations}
