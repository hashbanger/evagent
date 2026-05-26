from utils.extractors import extract_used_tools


class ToolEvaluator:
    def evaluate(self, trace, expected_tool):
        used_tools = extract_used_tools(trace)
        score = 1 if expected_tool in used_tools else 0

        return {"tool_selection_accuracy": score}
