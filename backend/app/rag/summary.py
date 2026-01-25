from langchain.schema import HumanMessage, AIMessage

def build_conversation_summary(memory, max_turns=3):
    messages = memory.chat_memory.messages[-max_turns * 2:]

    summary_lines = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            summary_lines.append(f"사용자: {msg.content}")
        elif isinstance(msg, AIMessage):
            summary_lines.append(f"AI: {msg.content}")

    return "\n".join(summary_lines)
