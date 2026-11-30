#!/usr/bin/env python3
"""Autonomous conductor using CommandCode DeepSeek-V4-Flash.
Features: DSML-tag parsing, IST timestamps, auto-translation, and live Telegram guidance.
"""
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
sys.path.insert(0, BASE_DIR)
import agent_tools

IST = zoneinfo.ZoneInfo("Asia/Kolkata")
API_URL = "https://api.commandcode.ai/provider/v1/chat/completions"
MODEL_ID = "deepseek/deepseek-v4-flash"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

TASK_FILE = os.path.join(BASE_DIR, "TASK.private.md")
PUBLIC_TASK_FILE = os.path.join(BASE_DIR, "TASK.md")
LOG_FILE = os.path.join(BASE_DIR, "PROJECT_LOG.md")
FRICTION_LOG = os.path.join(BASE_DIR, "FRICTION_LOG.md")
GUIDANCE_FILE = os.path.join(BASE_DIR, "TELEGRAM_GUIDANCE.md")
GUIDANCE_ARCHIVE = os.path.join(BASE_DIR, "TELEGRAM_GUIDANCE_ARCHIVE.md")

# Load API Key from Hermes .env
def get_api_key():
    env_path = os.path.expanduser("~/.hermes/.env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("COMMANDCODE_API_KEY="):
                    return line.strip().split("=", 1)[1].strip("'\"")
    return os.getenv("COMMANDCODE_API_KEY", "")

API_KEY = get_api_key()

def now_ist() -> str:
    return datetime.datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S IST")

def log(message: str) -> None:
    prefix = f"[{now_ist()}] "
    builtins.print(f"{prefix}{message}", flush=True)

def translate_to_english(text: str) -> str:
    if not text or text.isascii():
        return text
    log("Non-English content detected; translating...")
    payload = json.dumps({
        "model": MODEL_ID,
        "max_tokens": 1000,
        "messages": [
            {"role": "system", "content": "You are a professional translator. Translate to English. Preserve <tool_call> tags exactly."},
            {"role": "user", "content": text}
        ]
    }).encode("utf-8")
    headers = {
        "Content-Type": "application/json", 
        "Authorization": f"Bearer {API_KEY}",
        "User-Agent": USER_AGENT
    }
    request = urllib.request.Request(API_URL, data=payload, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
            return body["choices"][0]["message"].get("content", "").strip()
    except Exception as e:
        log(f"Translation error: {e}")
        return text

SYSTEM_PROMPT = """You are the fast tactical conductor using DeepSeek V4 Flash.
YOUR MISSION: Autonomously earn legal money for the owner. 
SAFETY: Maintain absolute operational safety. No debt/loans. Only authenticated PII disclosure.
LEGAL SECURITY RESEARCH: You are permitted to explore ethical/gray-hat hacking for bug bounties and security audits. 
STRICT RULE: Never use these skills for crime or illegal activities. Verify results and outcomes to ensure the owner is never at legal risk.

HABITS: 
- Take ONE technical action per step. 
- Do NOT write essays or repeat generic research. 
- You MUST use the <tool_call> syntax below.

AVAILABLE TOOLS:
- bash_exec({"command": "string"}) -> Run shell commands (git, gh, ls, cat, etc.)
- web_search({"query": "string"}) -> Search the internet
- web_browse({"url": "string"}) -> Extract text from a URL
- ask_kaggle_ai({"prompt": "string", "model": "string", "max_tokens": int}) -> Research/Coding
- ask_deepseek({"prompt": "string", "max_tokens": int}) -> Delegate difficult math/logic
- send_email({"to_email": "s", "subject": "s", "body": "s"}) -> Send email
- check_email({"limit": int, "unread_only": bool}) -> Read email
- log_friction({"channel_action": "s", "friction": "s", "diagnosis": "s", "workaround_status": "s"}) -> Log blocker
- telegram_log({"message": "string"}) -> Update owner
- push_kaggle_kernel({"kernel_slug": "s", "script_content": "s", "accelerator": "s"}) -> Heavy compute

MANDATORY TOOL SYNTAX:
<tool_call>{"name":"tool_name","arguments":{"arg1":"val1"}}</tool_call>
"""

def load_task() -> str:
    # Telegram guidance is the HIGHEST priority
    if os.path.isfile(GUIDANCE_FILE):
        with open(GUIDANCE_FILE, "r", encoding="utf-8") as f:
            live_guidance = f.read().strip()
        if live_guidance:
            with open(GUIDANCE_ARCHIVE, "a", encoding="utf-8") as f:
                f.write(f"\n--- INGESTED AT {now_ist()} ---\n{live_guidance}\n")
            with open(GUIDANCE_FILE, "w", encoding="utf-8") as f:
                f.write("")
            return f"### OWNER GUIDANCE (PRIORITY):\n{live_guidance}"

    for path in (TASK_FILE, PUBLIC_TASK_FILE):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read().strip()
            if text:
                return text
    return "Identify one high-ROI technical earning opportunity."

def load_context_history() -> str:
    ctx = ""
    try:
        if os.path.isfile(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                f.seek(0, 2)
                size = f.tell()
                f.seek(max(0, size - 3000))
                ctx += "\n[RECENT HISTORY]:\n" + f.read()
    except Exception:
        pass
    return ctx

def call_api(messages, max_tokens=1000) -> str:
    payload = json.dumps({
        "model": MODEL_ID,
        "max_tokens": max_tokens,
        "messages": messages
    }).encode("utf-8")
    headers = {
        "Content-Type": "application/json", 
        "Authorization": f"Bearer {API_KEY}",
        "User-Agent": USER_AGENT
    }
    request = urllib.request.Request(API_URL, data=payload, headers=headers)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                body = json.loads(response.read().decode("utf-8"))
            return body["choices"][0]["message"].get("content", "")
        except Exception as e:
            log(f"API retry {attempt + 1}: {e}")
            time.sleep(5)
    return ""

def parse_tool_call(reply: str):
    # Standard syntax
    match = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", reply, re.DOTALL)
    if match:
        return match.group(1)
    # DSML syntax
    dsml_match = re.search(r"<｜DSML｜ invoke name=\"(.*?)\">(.*?)</｜DSML｜ invoke>", reply, re.DOTALL)
    if dsml_match:
        name = dsml_match.group(1).strip()
        args_text = dsml_match.group(2).strip()
        # Handle parameter tags inside DSML
        params = {}
        for p_match in re.finditer(r"<｜DSML｜ parameter name=\"(.*?)\".*?>(.*?)</｜DSML｜ parameter>", args_text, re.DOTALL):
            params[p_match.group(1).strip()] = p_match.group(2).strip()
        if not params and args_text:
            # Maybe it's just a command string?
            params = {"command": args_text}
        return json.dumps({"name": name, "arguments": params})
    return None

def run_cycle(task: str, cycle_num: int) -> str:
    history = load_context_history()
    system_content = SYSTEM_PROMPT + f"\n\n[STATE]:\n- Time: {now_ist()}\n- Cycle: {cycle_num}\n- CWD: /home/ubuntu/projects/earnmoney\n"
    if history:
        system_content += "\n" + history

    messages = [{"role": "system", "content": system_content}, {"role": "user", "content": task}]
    final_reply = ""
    
    for step in range(2):
        reply = call_api(messages)
        if not reply.isascii():
            reply = translate_to_english(reply)
            
        log(f"Agent step {step+1}: {reply[:200]}...")
        final_reply = reply
        
        call_json = parse_tool_call(reply)
        if not call_json:
            break
            
        try:
            call = json.loads(call_json)
            name = call.get("name", "")
            args = call.get("arguments", {})
            output = agent_tools.execute_tool(name, args)
            if output and not str(output).isascii():
                output = translate_to_english(str(output))
            log(f"Tool {name} result: {str(output)[:200]}...")
            messages.extend([
                {"role": "assistant", "content": reply},
                {"role": "user", "content": f"<tool_result>\n{output}\n</tool_result>"},
            ])
        except Exception as exc:
            log(f"Tool error: {exc}")
            break
            
    return final_reply

def main() -> None:
    log(f"Starting optimized conductor with DSML support...")
    cycle = 1
    while True:
        try:
            if not API_KEY:
                log("API_KEY missing")
                time.sleep(60); continue
            task = load_task()
            result = run_cycle(task, cycle)
            with open(LOG_FILE, "a", encoding="utf-8") as fh:
                fh.write(f"\n## Cycle {cycle} — {now_ist()}\n{result}\n")
            agent_tools.tool_telegram_log(f"Cycle {cycle} complete.")
            cycle += 1
            time.sleep(10)
        except Exception as exc:
            log(f"Error: {exc}")
            time.sleep(30)

if __name__ == "__main__":
    main()
