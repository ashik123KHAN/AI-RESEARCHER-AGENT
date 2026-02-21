import gradio as gr
from ai_researcher2 import INITIAL_PROMPT, graph, config
from langchain_core.messages import AIMessage
import logging

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Store conversation history
chat_history = []

def research_agent(user_input, history):
    global chat_history

    logger.info(f"User input: {user_input}")

    # Append user message
    chat_history.append({"role": "user", "content": user_input})

    # Prepare input for agent
    chat_input = {
        "messages": [{"role": "system", "content": INITIAL_PROMPT}] + chat_history
    }

    logger.info("Starting agent processing...")

    full_response = ""

    # Stream agent response
    for s in graph.stream(chat_input, config, stream_mode="values"):
        message = s["messages"][-1]

        # Log tool calls
        if getattr(message, "tool_calls", None):
            for tool_call in message.tool_calls:
                logger.info(f"Tool call: {tool_call['name']}")

        # Handle assistant message
        if isinstance(message, AIMessage) and message.content:
            text_content = (
                message.content if isinstance(message.content, str)
                else str(message.content)
            )
            full_response += text_content + " "

            yield full_response  # streaming output to Gradio

    # Save final assistant response
    chat_history.append({"role": "assistant", "content": full_response})


# Gradio UI
demo = gr.ChatInterface(
    fn=research_agent,
    title="📄 Research AI Agent",
    description="Ask a research topic and the agent will generate a structured response.",
)

if __name__ == "__main__":
    demo.launch()