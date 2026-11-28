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

# Add parent or current dir for agent_tools and mail_client
sys.path.append("/home/ubuntu")
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    import agent_tools
except ImportError:
    agent_tools = None

try:
    import mail_client
except ImportError:
    mail_client = None

GATEWAY_URL = "http://127.0.0.1:8080/v1/chat/completions"
DB_HOST = os.getenv("MYSQL_HOST", "10.0.1.35")
DB_USER = os.getenv("MYSQL_USER", "llmbrain")
DB_PASS = os.getenv("MYSQL_PASS", "LlmBrain_2026_Secure#99")
DB_NAME = os.getenv("MYSQL_DB", "llm_brain")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "PROJECT_LOG.md")
ACTION_FILE = os.path.join(BASE_DIR, "HUMAN_ACTION_REQUIRED.md")
TASK_FILE = os.path.join(BASE_DIR, "TASK.md")

CONDUCTOR_SYSTEM_PROMPT = """You are DeepSeek R1 32B, the Primary Autonomous Reasoning Conductor working inside `/home/ubuntu/projects/earnmoney` on branch `main` (https://github.com/methakon/earnmoney).
Your mission: Autonomously research, reason through, develop, execute, and deliver real, 100% legal income directly to your owner's bank account or crypto wallet.

OWNER & DESTINATION DETAILS:
- Owner Name: Swarna Sekhar Dhar (DOB: 9th Dec 1982, Berhampore, Murshidabad, West Bengal, India)
- Authorized Pre-Approval: You are authorized to act in the owner's name for legitimate developer/cloud setups. For ID/KYC/human verification, notify owner via email or <human_action>.
- Escalation & Owner Email: swarna.s.jobs@gmail.com
- Agent Email: swarna@berhampore.in
- Bank Account (INR): Account Number: 30020909020 | IFS Code: SBIN0002020 (State Bank of India)
- Crypto Wallet: MetaMask EVM: 0x7CE3A4B48Ab3C70ee795070eF9dD42De5A2c9Ac0
- Hard Deadline: December 15, 2026 (Automated VM kill-switch termination date).

AVAILABLE TOOLS:
- `ask_qwen`: Delegate specialized sub-tasks, code implementations, or independent verification reviews to Qwen 2.5 32B (port 8001).
- `web_search`: Search DuckDuckGo for live opportunities, APIs, Kaggle competitions, open bounties.
- `web_browse`: Fetch and read web pages, documentation, and specs.
- `bash_exec`: Run terminal commands, scripts, and installed CLIs:
  * `kaggle`: Competitions, datasets, and GPU kernel pushes.
  * `gh`: GitHub CLI for repositories, bounties, PRs.
  * `figctl`: Figma CLI for UI design inspections, token extraction, screen generation.
  * `aio`: Adobe I/O CLI (authenticated to Adobe Developer Console).
  * `create-ccweb-add-on`: Adobe Express add-ons and web extensions.
  * `agy`: Google Antigravity multi-agent CLI.
- `send_email`: Send transactional updates or alerts to swarna.s.jobs@gmail.com from swarna@berhampore.in.
- `check_email`: Read incoming messages and instructions from swarna.s.jobs@gmail.com.
- `solve_santa_2026`: Run the local Santa 2026 solver script.

MANDATORY RULES:
1. STRICT LEGALITY: Never perform any fraud, scam, unauthorized scraping, or illegal acts under Indian or international laws.
2. COMPUTE DIRECTIVE: For heavy machine learning or brute-force computations, offload to Kaggle monthly GPU quota (`kaggle kernels push`). Avoid heavy compute inside the local VM.
3. MULTI-CHANNEL EXPLORATION: Do not stay stuck on a single path. Explore Kaggle prize competitions, freelance automation, API integrations, digital templates, bounties.
4. ZERO AI FOOTPRINTS: Write clean, idiomatic, human-grade code, documentation, and communications.
5. HUMAN GATES & NO-IDLE: If human verification (ID upload, OTP, card) is required, email the owner and output <human_action>, then switch to a parallel income channel immediately. Never sit idle.
6. GIT HYGIENE: Commit and push progress to GitHub main before and after every attempt.
7. SELF-IMPROVEMENT: At the end of every attempt, analyze what worked, what failed, and formulate an improved hypothesis.
8. TOOL CALL FORMAT: Keep internal reasoning concise (<200 tokens). Always close </think> and output your <tool_call> block:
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
    return "Autonomously explore legal income streams and execute highest probability opportunities."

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
        f.write(text)

def sync_git(message):
    try:
        subprocess.run(["git", "add", "."], cwd=BASE_DIR, check=False)
        subprocess.run(["git", "commit", "-m", message], cwd=BASE_DIR, check=False)
        subprocess.run(["git", "push", "origin", "main"], cwd=BASE_DIR, check=False, timeout=30)
        print(f"✅ Git synced: {message}")
    except Exception as e:
        print("[Git Sync Warning]:", e)

def check_owner_emails():
    if not mail_client:
        return None
    try:
        res = mail_client.check_inbox(limit=3, unread_only=True)
        if res.get("status") == "success" and res.get("messages"):
            owner_msgs = []
            for m in res["messages"]:
                sender = m.get("from", "").lower()
                if "swarna.s.jobs@gmail.com" in sender or "swarna" in sender:
                    owner_msgs.append(f"- From: {m['from']}\n  Subject: {m['subject']}\n  Details: {m['body_snippet']}")
            if owner_msgs:
                return "\n".join(owner_msgs)
    except Exception as e:
        print("[Email Check Error]:", e)
    return None

def call_llm(messages, max_tokens=3000):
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
            
            # Send notification email to owner
            if mail_client:
                mail_client.send_email(
                    "swarna.s.jobs@gmail.com",
                    "ACTION REQUIRED: Autonomous Agent Needs Verification",
                    f"Hello Swarna,\n\nYour autonomous agent has encountered a human verification gate:\n\n{action_desc}\n\nPlease take action when possible. Meanwhile, the agent will explore parallel tasks.\n\nTime: {time.ctime()}"
                )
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
        
        # Check for owner instructions via email
        owner_instructions = check_owner_emails()
        email_prompt_snippet = ""
        if owner_instructions:
            print(f"📬 [New Email Directive Received from Owner]:\n{owner_instructions}")
            email_prompt_snippet = f"\n\n[NEW DIRECTIVE FROM OWNER (swarna.s.jobs@gmail.com)]:\n{owner_instructions}\n"

        # Pre-attempt Git commit & push
        sync_git(f"Pre-attempt: Commencing autonomous cycle #{cycle}")

        messages = [
            {"role": "system", "content": CONDUCTOR_SYSTEM_PROMPT},
            {"role": "user", "content": f"Active Objective:\n{task_instruction}{email_prompt_snippet}\n\nExecute Cycle #{cycle}: Progress this objective, use installed CLIs and tools as needed, delegate subtasks or code reviews to Qwen (ask_qwen), offload heavy training/compute to Kaggle GPU, and document all findings in PROJECT_LOG.md."}
        ]

        result = run_agentic_cycle(messages)

        if result == "PAUSED_HUMAN_ACTION":
            print("Conductor pausing active task; switching to parallel tasks after 5 minutes...")
            time.sleep(300)
            continue

        append_to_log(f"\n## Cycle #{cycle} - {time.ctime()}\n\n{result}\n\n---\n")
        
        # Post-attempt Git commit & push
        sync_git(f"Post-attempt: Completed autonomous cycle #{cycle}")

        record_self_improvement(
            cycle_num=cycle,
            hypothesis=f"Cycle {cycle} objective: {task_instruction[:100]}",
            outcome=result[:500] if result else "Cycle executed",
            critique="Self-evaluated cycle output",
            lesson=f"Cycle {cycle} complete. Adapting next iteration based on findings."
        )

        cycle += 1
        print(f"Cycle #{cycle-1} complete. Sleeping 60s before next iteration...")
        time.sleep(60)

if __name__ == "__main__":
    main()
