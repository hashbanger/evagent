import json
from datetime import datetime

from utils.json_utils import make_json_serializable


class TraceCollector:
    def collect(self, execution_result):

        trace = {
            "query": execution_result["query"],
            "latency": execution_result["latency"],
            "events": execution_result["events"],
            "timestamp": str(datetime.now()),
        }

        return trace

    def save_trace(self, trace, filename):

        with open(filename, "w") as f:
            json.dump(make_json_serializable(trace), f, indent=2)
