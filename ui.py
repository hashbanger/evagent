# terminal_agent.py

from langchain_core.messages import HumanMessage
from myagent import chatbot, retrieve_all_threads


def main():
    print("=" * 60)
    print("LangGraph Terminal Agent")
    print("=" * 60)
    print("Commands:")
    print("  /exit        -> Quit")
    print("  /threads     -> Show saved thread IDs")
    print("  /new         -> Start new thread")
    print("=" * 60)

    thread_id = input("Enter thread id (or press Enter for default): ").strip()

    if not thread_id:
        thread_id = "default-thread"

    config = {"configurable": {"thread_id": thread_id}}

    print(f"\nUsing thread: {thread_id}\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "/exit":
            print("Exiting...")
            break

        if user_input.lower() == "/threads":
            threads = retrieve_all_threads()

            print("\nSaved Threads:")
            for t in threads:
                print(f" - {t}")
            print()

            continue

        if user_input.lower() == "/new":
            thread_id = input("Enter new thread id: ").strip()

            config = {"configurable": {"thread_id": thread_id}}

            print(f"\nSwitched to thread: {thread_id}\n")
            continue

        try:
            result = chatbot.invoke(
                {"messages": [HumanMessage(content=user_input)]}, config=config
            )

            messages = result["messages"]

            if messages:
                last_message = messages[-1]
                print(f"\nAgent: {last_message.content}\n")

        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()
