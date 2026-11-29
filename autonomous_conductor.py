#!/usr/bin/env python3
"""Two-tier local conductor for non-sensitive, legal research and execution tasks."""
import builtins
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zoneinfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)  # project module wins over unrelated home-directory files
import agent_tools

IST = zoneinfo.ZoneInfo("Asia/Kolkata")
QWEN_URL = os.getenv("QWEN_URL", "http://127.0.0.1:8000/v1/chat/completions")
TASK_FILE = os.path.join(BASE_DIR, "TASK.private.md")
PUBLIC_TASK_FILE = os.path.join(BASE_DIR, "TASK.md")
LOG_FILE = os.path.join(BASE_DIR, "PROJECT_LOG.md")


def now_ist() -> str:
    return datetime.datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S IST")


def log(message: str) -> None:
    # We log everything, but non-ASCII is flagged.
    prefix = f"[{now_ist()}] "
    builtins.print(f"{prefix}{message}", flush=True)


def translate_to_english(text: str) -> str:
    if not text or text.isascii():
        return text
    log("Non-English content detected; translating to English for logs and execution...")
    payload = json.dumps({
        "max_tokens": 1000,
        "messages": [
            {"role": "system", "content": "You are a professional translator. Translate the following text to English. Preserve any <tool_call> tags and their JSON content exactly."},
            {"role": "user", "content": text}
        ]
    }).encode("utf-8")
    request = urllib.request.Request(QWEN_URL, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
            translated = body["choices"][0]["message"].get("content", "").strip()
            if translated:
                return translated
    except Exception as e:
        log(f"Translation failed: {e}")
    return text


SYSTEM_PROMPT = """You are the fast tactical conductor using Qwen 2.5 14B.
YOUR PRIMARY MISSION: Autonomously earn legal money for the owner while maintaining absolute operational safety and legal compliance.
Work only on legal research, coding, documentation, and public-account workflows.
You are permitted to conduct legal payments, financial transfers, purchases, investments, and identity/KYC
submissions ONLY when authenticated and essential to the task. 
STRICT PROHIBITION: You must NEVER apply for, accept, or manage any LOAN or debt on behalf of the owner.
PERSONAL DATA POLICY: Only disclose sensitive personal data (PAN, Bank Details, etc.) after verifying
it is authenticated and genuinely necessary for a legal transaction or compliance step.
All user-facing messages, tool calls, documentation, project logs, and status logs must be in English only.
If you respond in another language, it will be automatically translated to English for processing.
Work only in /home/ubuntu/projects/earnmoney. Use the already configured git remote for this repository only.
Never create, fork, initialize, or push to another repository.
You may clone a third-party repository only when needed for inspection or an allowed dependency,
and only under /home/ubuntu/projects/earnmoney/_vendor/; never modify or push it.
Use the installed GitHub CLI (gh) and git CLI via bash_exec for GitHub work, not a browser.

AVAILABLE TOOLS:
- bash_exec({"command": "string"}) -> Run shell commands (git, gh, ls, cat, etc.)
- web_search({"query": "string"}) -> Search the internet
- web_browse({"url": "string"}) -> Extract text from a URL
- ask_kaggle_ai({"prompt": "string", "model": "string", "max_tokens": integer}) -> Delegate research/coding (max 65k context)
- ask_deepseek({"prompt": "string", "max_tokens": integer}) -> Delegate difficult math/logic
- send_email({"to_email": "string", "subject": "string", "body": "string"}) -> Send an email
- check_email({"limit": integer, "unread_only": boolean}) -> Read recent emails
- log_friction({"channel_action": "string", "friction": "string", "diagnosis": "string", "workaround_status": "string"}) -> Log a blocker
- telegram_log({"message": "string"}) -> Send a status update to the owner's Telegram
- push_kaggle_kernel({"kernel_slug": "string", "script_content": "string", "accelerator": "string"}) -> Run heavy GPU/TPU compute on Kaggle

Tool syntax: <tool_call>{"name":"tool_name","arguments":{}}</tool_call>
Use exactly one tool call per step. Do not write long essays.
"""


def load_task() -> str:
    for path in (TASK_FILE, PUBLIC_TASK_FILE):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read().strip()
            if text:
                return text
    return "Identify one legal, reversible earning opportunity and document the next non-financial action."


def call_qwen(messages, max_tokens=700) -> str:
    payload = json.dumps({"max_tokens": max_tokens, "messages": messages}).encode("utf-8")
    request = urllib.request.Request(QWEN_URL, data=payload, headers={"Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                body = json.loads(response.read().decode("utf-8"))
            return body["choices"][0]["message"].get("content", "")
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError) as exc:
            log(f"Qwen retry {attempt + 1}/3: {exc}")
            time.sleep(5)
    return ""


def run_cycle(task: str, max_steps=4) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": task}]
    final = ""
    for step in range(max_steps):
        reply = call_qwen(messages)
        
        # Translate if necessary before logging or processing
        if not reply.isascii():
            log(f"Original Agent step {step + 1} (non-English): {reply[:300]}...")
            reply = translate_to_english(reply)
            
        log(f"Agent step {step + 1}: {reply[:600]}")
        final = reply or final
        
        match = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", reply, re.DOTALL)
        if not match:
            if step == 0:
                messages.extend([
                    {"role": "assistant", "content": reply},
                    {"role": "user", "content": "Use one of the defined tool calls now; do not use unknown names like 'shell' or 'git_pull'."},
                ])
                continue
            break
        try:
            call = json.loads(match.group(1))
            name = call.get("name", "")
            args = call.get("arguments", {})
            output = agent_tools.execute_tool(name, args)
            
            # Translate tool output if necessary
            if output and not output.isascii():
                output = translate_to_english(output)
                
            log(f"Tool {name}: {str(output)[:700]}")
            messages.extend([
                {"role": "assistant", "content": reply},
                {"role": "user", "content": f"<tool_result>\n{output}\n</tool_result>"},
            ])
        except Exception as exc:
            agent_tools.tool_log_friction("conductor tool", str(exc), "tool execution exception", "continue safely")
            log(f"Tool error: {exc}")
            break
    return final


def main() -> None:
    log("Two-tier conductor started")
    cycle = 1
    while True:
        try:
            result = run_cycle(load_task())
            with open(LOG_FILE, "a", encoding="utf-8") as fh:
                fh.write(f"\n## Cycle {cycle} — {now_ist()}\n\n{result}\n")
            
            # Telegram notification also in English
            agent_tools.tool_telegram_log(f"Cycle {cycle} complete at {now_ist()}.\n{result[:500]}")
            
            cycle += 1
            time.sleep(15)
        except Exception as exc:
            agent_tools.tool_log_friction("conductor", str(exc), "cycle exception", "retry after backoff")
            log(f"Cycle error: {exc}")
            time.sleep(60)


if __name__ == "__main__":
    main()
