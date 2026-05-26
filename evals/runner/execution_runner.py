import uuid
import time

from langchain_core.messages import HumanMessage


class ExecutionRunner:

    def __init__(self, chatbot):
        self.chatbot = chatbot

    def run(self, query):

        thread_id = str(uuid.uuid4())

        config = {
            "configurable": {
                "thread_id": thread_id
            },
            "recursion_limit": 10
        }

        events = []

        start_time = time.time()

        for event in self.chatbot.stream(
            {
                "messages": [
                    HumanMessage(content=query)
                ]
            },
            config=config,
            stream_mode="values"
        ):
            events.append(event)

        end_time = time.time()

        latency = end_time - start_time

        return {
            "query": query,
            "thread_id": thread_id,
            "events": events,
            "latency": latency
        }