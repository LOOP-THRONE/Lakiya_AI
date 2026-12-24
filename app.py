import os
import gradio as gr
from brain import ask_ai, reset_session

SESSION_ID = "desktop_app_main"


def clear_fn():
    reset_session(SESSION_ID)
    return []


def respond(user_msg, chat_history):
    reply = ask_ai(SESSION_ID, user_msg)
    chat_history = chat_history + [
        {"role": "user", "content": user_msg},
        {"role": "assistant", "content": reply},
    ]
    return "", chat_history


with gr.Blocks(title="Lakiya AI") as demo:
    gr.Markdown("# Lakiya AI\nLakiya Plays Assistant (Shared Gemini Brain)")
    chatbot = gr.Chatbot(height=460)
    msg = gr.Textbox(placeholder="මොනවා හරි අහන්න...", show_label=False)
    clear = gr.Button("Reset Memory")

    msg.submit(respond, [msg, chatbot], [msg, chatbot])
    clear.click(clear_fn, outputs=chatbot)

if __name__ == "__main__":
    demo.launch( server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),)
