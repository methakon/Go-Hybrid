#!/usr/bin/env python3
import os
import sys
import time
import json
import re
import subprocess
import urllib.request
import urllib.error
import pymysql

# Add parent or current dir for agent_tools
sys.path.append("/home/ubuntu")
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    import agent_tools
except ImportError:
    agent_tools = None

GATEWAY_URL = "http://127.0.0.1:8080/v1/chat/completions"
DB_HOST = os.getenv("MYSQL_HOST", "10.0.1.35")
DB_USER = os.getenv("MYSQL_USER", "llmbrain")
DB_PASS = os.getenv("MYSQL_PASS", "LlmBrain_2026_Secure#99")
DB_NAME = os.getenv("MYSQL_DB", "llm_brain")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "PROJECT_LOG.md")
ACTION_FILE = os.path.join(BASE_DIR, "HUMAN_ACTION_REQUIRED.md")
TASK_FILE = os.path.join(BASE_DIR, "TASK.md")

CONDUCTOR_SYSTEM_PROMPT = """You are DeepSeek R1 32B, the Primary Autonomous Reasoning Conductor working inside `/home/ubuntu/projects/earnmoney` on branch `main`.
Your mission: Autonomously research, reason through, develop, execute, and document legitimate legal pathways to generate income for your owner (Swarna Sekhar Dhar).
Tools at your disposal:
- `ask_qwen`: Delegate specialized sub-tasks, code implementations, or independent verification reviews to Qwen 2.5 32B (port 8001).
- `web_search`: Search DuckDuckGo for live opportunities, APIs, Kaggle competitions, open bounties.
- `web_browse`: Fetch and read web pages, documentation, and specs.
- `bash_exec`: Run terminal commands, python scripts, git, gh, kaggle, colab, stripe.
- `solve_santa_2026`: Run the local Santa 2026 solver script.

MANDATORY RULES:
1. STRICT LEGALITY: Never perform any fraud, unauthorized scraping, spam, or illegal acts.
2. HUMAN GATES: If any platform requires real identity verification (ID upload, OTP, KYC, banking/credit card), DO NOT attempt to bypass. Output <human_action> detailing what the user must approve or provide.
3. SUB-TASK DELEGATION & VERIFICATION: Use `ask_qwen` to implement code modules, review code for bugs, or cross-verify strategies.
4. ORGANIZED STORAGE: Keep all work, code, datasets, and documentation neatly inside `/home/ubuntu/projects/earnmoney`.
5. GIT HYGIENE: Write clean code and meaningful commit logs.
6. SELF-IMPROVEMENT: At the end of every attempt, analyze what succeeded, what failed, and why. Formulate an improved hypothesis for the next cycle.
7. TOOL CALL FORMAT & CONCISE THINKING:
Keep internal reasoning under 200 tokens. Always close </think> and immediately output your <tool_call> block to inspect files, write Python solvers, test solutions, or submit to Kaggle.
<tool_call>
{"name": "...", "arguments": {...}}
</tool_call>"""

def get_current_task():
    if os.path.exists(TASK_FILE):
        try:
            with open(TASK_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    return content
        except Exception as e:
            print("[Warning reading TASK.md]:", e)
    return """Target: Identify high-probability, 100% legal income streams.
Priority 1: Check active Kaggle competitions using `kaggle competitions list` via bash_exec and find competitions with cash rewards.
Priority 2: Investigate technical bounties and software automation opportunities.
Plan the first experiment, execute baseline data inspection, and document in PROJECT_LOG.md."""

def get_db():
    try:
        return pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
    except Exception as e:
        print("[DB Connection Error]:", e)
        return None

def record_self_improvement(cycle_num, hypothesis, outcome, critique, lesson):
    conn = get_db()
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute("""
            INSERT INTO self_improvements (session_id, prompt_context, original_response, critique, improved_response)
            VALUES (%s, %s, %s, %s, %s)
            """, (f"cycle-{cycle_num}", hypothesis, outcome, critique, lesson))
            
            cur.execute("""
            INSERT INTO long_term_memories (category, fact_key, memory_value)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE memory_value = VALUES(memory_value), updated_at = CURRENT_TIMESTAMP
            """, ("earnmoney_lessons", f"cycle_{cycle_num}_takeaway", lesson[:500]))
        conn.close()
    except Exception as e:
        print("[Save Improvement Error]:", e)

def append_to_log(text):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")

def sync_git(message):
    try:
        subprocess.run(["git", "add", "-A"], check=True)
        status = subprocess.run(["git", "status", "--porcelain"], stdout=subprocess.PIPE, text=True)
        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", message], check=True)
            subprocess.run(["git", "push", "origin", "main"], timeout=30)
            print("✓ Progress committed and pushed to GitHub main.")
    except Exception as e:
        print("[Git Sync Warning]:", e)

def call_llm(messages, max_tokens=1200):
    payload = {
        "session_id": "autonomous-conductor",
        "max_tokens": max_tokens,
        "messages": messages
    }
    req = urllib.request.Request(
        GATEWAY_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    for attempt in range(15):
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                msg = data["choices"][0]["message"]
                reasoning = msg.get("reasoning_content", "") or ""
                content = msg.get("content", "") or ""
                if reasoning and content:
                    return f"<think>\n{reasoning}\n</think>\n\n{content}"
                return content or reasoning
        except Exception as e:
            print(f"[LLM Server warming up / retrying attempt {attempt+1}/15]: {e}")
            time.sleep(10)
    raise RuntimeError("LLM Service did not respond after 15 attempts")

def run_agentic_cycle(messages, max_steps=8):
    for step in range(max_steps):
        reply = call_llm(messages)
        print(f"\n[Agent Thought/Response]:\n{reply}\n")
        
        match = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", reply, re.DOTALL)
        if not match:
            match = re.search(r"```json\s*(\{.*?\})\s*```", reply, re.DOTALL)
        if not match:
            match = re.search(r'(\{\s*"name"\s*:\s*"[^"]+"\s*,\s*"arguments"\s*:.*?\})', reply, re.DOTALL)
        if match and agent_tools:
            try:
                tool_data = json.loads(match.group(1))
                tool_name = tool_data.get("name")
                tool_args = tool_data.get("arguments", {})
                print(f"⚙️  [Tool Execution]: {tool_name}({json.dumps(tool_args)})")
                
                tool_output = agent_tools.execute_tool(tool_name, tool_args)
                messages.append({"role": "assistant", "content": reply})
                messages.append({
                    "role": "user",
                    "content": f"<tool_result>\n{tool_output}\n</tool_result>"
                })
                continue
            except Exception as e:
                print("[Tool Call Error]:", e)

        human_match = re.search(r"<human_action>(.*?)</human_action>", reply, re.DOTALL)
        if human_match:
            action_desc = human_match.group(1).strip()
            with open(ACTION_FILE, "w", encoding="utf-8") as f:
                f.write(f"# Human Action Required\n\nTimestamp: {time.ctime()}\n\n{action_desc}\n")
            print(f"\n⚠️  [PAUSE]: Human verification/action required! See {ACTION_FILE}")
            sync_git("Agent paused: Human verification required")
            return "PAUSED_HUMAN_ACTION"

        return reply
    return reply

def main():
    print("=" * 65)
    print("🚀 Autonomous Conductor Launched in Background")
    print("=" * 65)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write("# Autonomous Income & Research Log\n\nProject: `earnmoney`\nOwner: Swarna Sekhar Dhar\nRepository: https://github.com/methakon/earnmoney\n\n---\n")

    cycle = 1
    while True:
        task_instruction = get_current_task()
        print(f"\n>>> Starting Autonomous Research & Execution Cycle #{cycle} at {time.ctime()} <<<")
        print(f"[Active Objective from TASK.md]:\n{task_instruction}\n")

        messages = [
            {"role": "system", "content": CONDUCTOR_SYSTEM_PROMPT},
            {"role": "user", "content": f"Active Objective:\n{task_instruction}\n\nExecute Cycle #{cycle}: Progress this objective, use tools as needed, delegate subtasks or verification to Qwen (ask_qwen), and document findings in PROJECT_LOG.md."}
        ]

        result = run_agentic_cycle(messages)

        if result == "PAUSED_HUMAN_ACTION":
            print("Conductor waiting 5 minutes for human action before re-evaluating...")
            time.sleep(300)
            continue

        append_to_log(f"\n## Cycle #{cycle} - {time.ctime()}\n\n{result}\n\n---\n")
        sync_git(f"Autonomous cycle #{cycle} update")

        record_self_improvement(
            cycle_num=cycle,
            hypothesis=f"Cycle {cycle} objective: {task_instruction[:100]}",
            outcome=result[:500],
            critique="Self-evaluated cycle output",
            lesson=f"Cycle {cycle} complete. Adapting next iteration based on findings."
        )

        cycle += 1
        print(f"Cycle #{cycle-1} complete. Sleeping 60s before next iteration...")
        time.sleep(60)

if __name__ == "__main__":
    main()
