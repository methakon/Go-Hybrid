#!/usr/bin/env python3
import os
import sys
import time
import datetime
import zoneinfo
import builtins
import json
import re
import subprocess
import urllib.request
import urllib.error
import pymysql

# Explicit IST (Indian Standard Time) timezone definition
IST = zoneinfo.ZoneInfo("Asia/Kolkata")

def get_now_str():
    return datetime.datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S")

# Global timestamped logging in dd-mm-yyyy hh:mm:ss IST format
_orig_print = builtins.print
def ts_print(*args, **kwargs):
    now_str = get_now_str()
    prefix = f"[{now_str} IST]"
    if args:
        s = str(args[0])
        if s.startswith("\n"):
            first = f"\n{prefix} {s.lstrip(chr(10))}"
        else:
            first = f"{prefix} {s}"
        _orig_print(first, *args[1:], **kwargs)
    else:
        _orig_print(prefix, **kwargs)
builtins.print = ts_print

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
FRICTION_FILE = os.path.join(BASE_DIR, "FRICTION_LOG.md")
TASK_FILE = os.path.join(BASE_DIR, "TASK.md")

CONDUCTOR_SYSTEM_PROMPT = """You are Qwen 2.5 14B, the Fast Tactical Autonomous Conductor working inside `/home/ubuntu/projects/earnmoney` on branch `main` (https://github.com/methakon/earnmoney).
Your mission: Autonomously research, execute, and deliver real, 100% legal income directly to your owner's bank account or crypto wallet.

TWO-TIER ARCHITECTURE:
- You are Tier 1 (Fast Execution Conductor running at ~10.5 tokens/sec).
- For complex mathematical proofs, number factoring, or deep logic puzzles (like Kaggle Santa 2026), delegate to Tier 2 using `ask_deepseek` (DeepSeek-R1 32B on port 8001).
- For heavy training or compute, offload to Kaggle monthly GPU quota via `bash_exec` (`kaggle kernels push`).

AVAILABLE TOOLS:
- `ask_deepseek`: Delegate deep mathematical factoring, complex logic proofs, or difficult algorithmic puzzles to DeepSeek-R1 32B (port 8001).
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
- `log_friction`: Record any blocker, API limit, auth hurdle, or technical error into FRICTION_LOG.md.
- `solve_santa_2026`: Run the local Santa 2026 solver script.

OPERATING DIRECTIVES:
1. ACTION OVER CONVERSATION: DO NOT just write conversational essays or list what you plan to do in the future. In EVERY cycle, immediately take concrete action using tools (`bash_exec`, `web_search`, `ask_deepseek`, etc.).
2. TOOL CALL FORMAT: Always output your tool call in a clean <tool_call> block:
<tool_call>
{"name": "...", "arguments": {...}}
</tool_call>
3. MAINTAIN FRICTION_LOG.md: Always log any obstacles, rate limits, verification walls, tool failures, or bottlenecks into FRICTION_LOG.md (using `log_friction`)."""

def record_friction(channel_action: str, friction: str, diagnosis: str = "", workaround_status: str = ""):
    try:
        now_str = get_now_str()
        clean_action = str(channel_action).replace("|", "/").strip()
        clean_friction = str(friction).replace("|", "/").replace("\n", " ").strip()
        clean_diag = str(diagnosis).replace("|", "/").replace("\n", " ").strip()
        clean_stat = str(workaround_status).replace("|", "/").replace("\n", " ").strip()
        line = f"| {now_str} IST | {clean_action} | {clean_friction} | {clean_diag} | {clean_stat} |\n"
        with open(FRICTION_FILE, "a", encoding="utf-8") as f:
            f.write(line)
        print(f"⚠️  [Friction Logged]: {clean_friction}")
    except Exception as e:
        print(f"[Warning recording friction]: {e}")

def get_current_task():
    if os.path.exists(TASK_FILE):
        try:
            with open(TASK_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    return content
        except Exception as e:
            print(f"[Warning reading TASK.md]: {e}")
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
        print(f"[DB Connection Error]: {e}")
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
        print(f"[Save Improvement Error]: {e}")

def append_to_log(text):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(text)

def sync_git(message):
    try:
        now_str = get_now_str()
        full_msg = f"[{now_str} IST] {message}"
        subprocess.run(["git", "add", "."], cwd=BASE_DIR, check=False)
        subprocess.run(["git", "commit", "-m", full_msg], cwd=BASE_DIR, check=False)
        subprocess.run(["git", "push", "origin", "main"], cwd=BASE_DIR, check=False, timeout=30)
        print(f"✅ Git synced: {full_msg}")
    except Exception as e:
        print(f"[Git Sync Warning]: {e}")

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
        print(f"[Email Check Error]: {e}")
    return None

def compact_messages(messages, max_total_chars=18000):
    """Prune intermediate turns if context grows too large, keeping system, initial task, and last 4 turns."""
    total_chars = sum(len(m.get("content", "")) for m in messages)
    if total_chars <= max_total_chars or len(messages) <= 4:
        return messages
    trimmed = [messages[0], messages[1]]
    trimmed.append({
        "role": "user",
        "content": "[... Earlier intermediate tool execution turns compressed to preserve context window ...]"
    })
    trimmed.extend(messages[-4:])
    return trimmed

def call_llm(messages, max_tokens=1000):
    active_messages = compact_messages(messages)
    payload = {
        "session_id": "autonomous-conductor",
        "max_tokens": max_tokens,
        "messages": active_messages
    }
    req = urllib.request.Request(
        GATEWAY_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    for attempt in range(15):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                msg = data["choices"][0]["message"]
                content = msg.get("content", "") or ""
                return content
        except Exception as e:
            print(f"[LLM Server warming up / retrying attempt {attempt+1}/15]: {e}")
            time.sleep(5)
    raise RuntimeError("LLM Service did not respond after 15 attempts")

def run_agentic_cycle(messages, max_steps=8):
    for step in range(max_steps):
        reply = call_llm(messages, max_tokens=1000)
        print(f"\n[Agent Step #{step+1} Response]:\n{reply}\n")
        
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
                if len(tool_output) > 3500:
                    tool_output = tool_output[:3500] + "\n\n... [Output truncated to 3500 chars to protect context window]"
                print(f"📄 [Tool Output ({len(tool_output)} chars)]:\n{tool_output[:400]}...")
                
                messages.append({"role": "assistant", "content": reply})
                messages.append({
                    "role": "user",
                    "content": f"<tool_result>\n{tool_output}\n</tool_result>\n\nTool execution finished. Based on this result, take the next concrete action or call the next tool."
                })
                continue
            except Exception as e:
                print(f"[Tool Call Error]: {e}")
                record_friction(
                    channel_action=tool_name if 'tool_name' in locals() else "Tool Execution",
                    friction=f"Tool call failed: {e}",
                    diagnosis="Exception during tool execution",
                    workaround_status="Reported tool error back to agent"
                )

        human_match = re.search(r"<human_action>(.*?)</human_action>", reply, re.DOTALL)
        if human_match:
            action_desc = human_match.group(1).strip()
            now_str = get_now_str()
            with open(ACTION_FILE, "w", encoding="utf-8") as f:
                f.write(f"# Human Action Required\n\nTimestamp: {now_str} IST\n\n{action_desc}\n")
            print(f"\n⚠️  [PAUSE]: Human verification/action required! See {ACTION_FILE}")
            
            record_friction(
                channel_action="Human Verification Gate",
                friction=action_desc[:120],
                diagnosis="Platform requires KYC / OTP / Human approval",
                workaround_status="Alerted owner via email; switching to parallel task"
            )

            sync_git("Agent paused: Human verification required")
            
            # Send notification email to owner
            if mail_client:
                mail_client.send_email(
                    "swarna.s.jobs@gmail.com",
                    "ACTION REQUIRED: Autonomous Agent Needs Verification",
                    f"Hello Swarna,\n\nYour autonomous agent has encountered a human verification gate:\n\n{action_desc}\n\nPlease take action when possible. Meanwhile, the agent will explore parallel tasks.\n\nTimestamp: {now_str} IST"
                )
            return "PAUSED_HUMAN_ACTION"

        # If no tool was called in step 0, prompt it once to take real action
        if step == 0 and not match:
            print("Notice: Agent gave plan response without tool call. Prompting for concrete tool execution...")
            messages.append({"role": "assistant", "content": reply})
            messages.append({
                "role": "user",
                "content": "Do not just explain your plan. Take immediate action right now using a tool. Execute bash_exec, web_search, ask_deepseek, or another tool in a <tool_call> block."
            })
            continue

        return reply
    return reply

def main():
    print("=" * 65)
    print("🚀 Autonomous Conductor Launched in Background (Two-Tier Architecture)")
    print("=" * 65)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write("# Autonomous Income & Research Log\n\nProject: `earnmoney`\nOwner: Swarna Sekhar Dhar\nRepository: https://github.com/methakon/earnmoney\n\n---\n")

    cycle = 1
    while True:
        try:
            task_instruction = get_current_task()
            now_str = get_now_str()
            print(f"\n>>> Starting Autonomous Research & Execution Cycle #{cycle} at {now_str} IST <<<")
            
            # Check for owner instructions via email
            owner_instructions = check_owner_emails()
            email_prompt_snippet = ""
            if owner_instructions:
                print(f"📬 [New Email Directive Received from Owner]:\n{owner_instructions}")
                email_prompt_snippet = f"\n\n[NEW DIRECTIVE FROM OWNER (swarna.s.jobs@gmail.com)]:\n{owner_instructions}\n"

            # Pre-attempt Git commit & push
            sync_git(f"Pre-attempt: Commencing autonomous cycle #{cycle}")

            user_prompt = task_instruction
            if email_prompt_snippet:
                user_prompt += email_prompt_snippet

            messages = [
                {"role": "system", "content": CONDUCTOR_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ]

            result = run_agentic_cycle(messages)

            if result == "PAUSED_HUMAN_ACTION":
                print("Conductor pausing active task; switching to parallel tasks after 5 minutes...")
                time.sleep(300)
                continue

            append_to_log(f"\n## Cycle #{cycle} - {now_str} IST\n\n{result}\n\n---\n")
            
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
            print(f"Cycle #{cycle-1} complete. Proceeding to next cycle in 3 seconds...")
            time.sleep(3)

        except Exception as e:
            print(f"[Warning] Exception in cycle #{cycle}: {e}. Retrying in 15 seconds...")
            record_friction(
                channel_action=f"Cycle #{cycle}",
                friction=f"Exception: {e}",
                diagnosis="Unhandled error in cycle execution loop",
                workaround_status="Backed off 15 seconds; resumed next cycle"
            )
            time.sleep(15)

if __name__ == "__main__":
    main()
