#!/usr/bin/env python3
import sys
import json
import urllib.request
import urllib.error

API_URL = "http://127.0.0.1:8080/v1/chat/completions"

def chat():
    print("=" * 60)
    print("🤖 Qwen 2.5 32B Abliterated (with MySQL Brain & Skills)")
    print("=" * 60)
    print("Type your message below. Type 'exit' or 'quit' to end.\n")

    session_id = "terminal-session"
    history = []

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        history.append({"role": "user", "content": user_input})

        payload = {
            "session_id": session_id,
            "max_tokens": 512,
            "messages": history
        }

        print("\nThinking...", end="", flush=True)

        req = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                reply = data["choices"][0]["message"]["content"]
                print(f"\rQwen: {reply}\n")
                history.append({"role": "assistant", "content": reply})
        except Exception as e:
            print(f"\r[Error]: {e}\n")

if __name__ == "__main__":
    chat()
