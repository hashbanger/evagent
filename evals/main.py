import json
import logging
from pprint import pformat

from myagent import chatbot

from runner.execution_runner import ExecutionRunner
from tracing.trace_collector import TraceCollector

from evaluators.tool_eval import ToolEvaluator
from evaluators.task_eval import TaskEvaluator
from evaluators.hallucination_eval import HallucinationEvaluator
from evaluators.latency_eval import LatencyEvaluator

from aggregation.result_aggregator import ResultAggregator

from guardrails.runtime_guardrails import RuntimeGuardrails

from utils.extractors import extract_final_response, extract_used_tools
from utils.json_utils import make_json_serializable


# =========================================================
# LOGGER CONFIG
# =========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# =========================================================
# LOAD TEST CASES
# =========================================================

logger.info("Loading test cases...")

with open("evals/datasets/test_cases.json") as f:
    test_cases = json.load(f)

logger.info(f"Loaded {len(test_cases)} test cases")


# =========================================================
# INITIALIZE COMPONENTS
# =========================================================

logger.info("Initializing evaluation components...")

runner = ExecutionRunner(chatbot)
collector = TraceCollector()

tool_eval = ToolEvaluator()
task_eval = TaskEvaluator()
hallucination_eval = HallucinationEvaluator()
latency_eval = LatencyEvaluator()

aggregator = ResultAggregator()

guardrails = RuntimeGuardrails()

logger.info("All components initialized successfully")


# =========================================================
# RUN EVALUATION
# =========================================================

all_results = []

logger.info("Starting evaluation pipeline...")

for idx, test_case in enumerate(test_cases, start=1):

    logger.info("=" * 80)
    logger.info(f"RUNNING TEST CASE {idx}/{len(test_cases)}")
    logger.info(f"Test Case ID: {test_case['id']}")
    logger.info(f"Query: {test_case['query']}")
    logger.info(f"Expected Tool: {test_case['expected_tool']}")

    try:

        # -------------------------------------------------
        # AGENT EXECUTION
        # -------------------------------------------------

        logger.info("Executing agent...")

        execution_result = runner.run(test_case["query"])

        logger.info("Agent execution completed")


        # -------------------------------------------------
        # TRACE COLLECTION
        # -------------------------------------------------

        logger.info("Collecting execution trace...")

        trace = collector.collect(execution_result)

        logger.info("Trace collected successfully")


        # -------------------------------------------------
        # GUARDRAILS
        # -------------------------------------------------

        logger.info("Running runtime guardrails...")

        guardrail_results = guardrails.check(trace)

        logger.info(f"Guardrail Results: {guardrail_results}")


        # -------------------------------------------------
        # EVALUATIONS
        # -------------------------------------------------

        logger.info("Running evaluators...")

        results = []

        tool_result = tool_eval.evaluate(
            trace,
            test_case["expected_tool"]
        )
        logger.info(f"Tool Evaluation: {tool_result}")
        results.append(tool_result)

        task_result = task_eval.evaluate(trace)
        logger.info(f"Task Evaluation: {task_result}")
        results.append(task_result)

        hallucination_result = hallucination_eval.evaluate(trace)
        logger.info(f"Hallucination Evaluation: {hallucination_result}")
        results.append(hallucination_result)

        latency_result = latency_eval.evaluate(trace)
        logger.info(f"Latency Evaluation: {latency_result}")
        results.append(latency_result)

        results.append(guardrail_results)


        # -------------------------------------------------
        # AGGREGATION
        # -------------------------------------------------

        logger.info("Aggregating evaluation metrics...")

        final_metrics = aggregator.aggregate(results)

        logger.info("Final Metrics:")
        logger.info(pformat(final_metrics))


        # -------------------------------------------------
        # EXTRACTIONS
        # -------------------------------------------------

        logger.info("Extracting final response and used tools...")

        final_response = extract_final_response(trace)

        used_tools = extract_used_tools(trace)

        logger.info(f"Used Tools: {used_tools}")
        logger.info(f"Final Response: {final_response}")


        # -------------------------------------------------
        # FINAL RESULT OBJECT
        # -------------------------------------------------

        full_result = {
            "test_case_id": test_case["id"],
            "query": test_case["query"],
            "expected_tool": test_case["expected_tool"],
            "used_tools": used_tools,
            "final_response": final_response,
            "metrics": final_metrics,
            "trace": trace,
        }

        all_results.append(full_result)

        logger.info(f"Test case {test_case['id']} completed successfully")


    except Exception as e:

        logger.exception(
            f"FAILED TEST CASE {test_case['id']} with error: {str(e)}"
        )

        failure_result = {
            "test_case_id": test_case["id"],
            "query": test_case["query"],
            "error": str(e),
        }

        all_results.append(failure_result)


# =========================================================
# SAVE RESULTS
# =========================================================

logger.info("Saving final evaluation results...")

with open("results/final_results.json", "w") as f:
    json.dump(make_json_serializable(all_results), f, indent=4)

logger.info("Results saved to results/final_results.json")

logger.info("=" * 80)
logger.info("EVALUATION PIPELINE COMPLETED")
logger.info("=" * 80)
