from utils.extractors import extract_final_response


class TaskEvaluator:
    def evaluate(self, trace):
        final_response_exists = bool(extract_final_response(trace).strip())

        return {"task_success": 1 if final_response_exists else 0}
