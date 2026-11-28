import os
import sys
import json
import re
import datetime
import zoneinfo
import subprocess
import urllib.request
import urllib.parse
from bs4 import BeautifulSoup
import markdownify

IST = zoneinfo.ZoneInfo("Asia/Kolkata")

def tool_web_search(query: str, max_results: int = 5) -> str:
    """Search the web using DuckDuckGo."""
    try:
        data = urllib.parse.urlencode({"q": query}).encode()
        req = urllib.request.Request(
            "https://lite.duckduckgo.com/lite/",
            data=data,
            headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            soup = BeautifulSoup(resp.read(), "html.parser")
        
        results = []
        rows = soup.select("table tr")
        for row in rows:
            link = row.select_one("a.result-link")
            snippet = row.select_one("td.result-snippet")
            if link:
                title = link.get_text().strip()
                href = link.get("href", "")
                snip_text = snippet.get_text().strip() if snippet else ""
                results.append(f"- [{title}]({href})\n  {snip_text}")
                if len(results) >= max_results:
                    break
        return "\n\n".join(results) if results else "No search results found."
    except Exception as e:
        return f"Error executing web search: {e}"

def tool_web_browse(url: str, max_chars: int = 3500) -> str:
    """Fetch and parse text/markdown from a web page URL."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
            
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "iframe", "svg"]):
            tag.decompose()
            
        text = markdownify.markdownify(str(soup), heading_style="ATX").strip()
        text = re.sub(r"\n{3,}", "\n\n", text)
        if len(text) > max_chars:
            text = text[:max_chars] + f"\n\n... [Truncated to {max_chars} chars]"
        return text if text else "Page retrieved but contained no readable text."
    except Exception as e:
        return f"Error browsing webpage '{url}': {e}"

def tool_bash_exec(command: str, timeout: int = 45, max_chars: int = 3500) -> str:
    """Execute a bash command on the VM (e.g. gh, colab, stripe, kaggle, curl, git)."""
    try:
        res = subprocess.run(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout
        )
        out = res.stdout.strip()
        err = res.stderr.strip()
        result = []
        if out:
            if len(out) > max_chars:
                out = out[:max_chars] + f"\n\n... [Output truncated to {max_chars} chars to prevent context overflow]"
            result.append(f"STDOUT:\n{out}")
        if err:
            if len(err) > max_chars:
                err = err[:max_chars] + f"\n\n... [Stderr truncated to {max_chars} chars]"
            result.append(f"STDERR:\n{err}")
        if not result:
            result.append(f"(Command exited with code {res.returncode})")
        return "\n".join(result)
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout} seconds."
    except Exception as e:
        return f"Error executing command: {e}"

def tool_ask_deepseek(prompt: str, max_tokens: int = 1500) -> str:
    """Delegate deep mathematical reasoning, factoring chains, or complex algorithmic puzzles to DeepSeek-R1 32B (port 8001)."""
    try:
        payload = {
            "max_tokens": max_tokens,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        req = urllib.request.Request(
            "http://127.0.0.1:8001/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            msg = data["choices"][0]["message"]
            reasoning = msg.get("reasoning_content", "") or ""
            content = msg.get("content", "") or ""
            if reasoning and content:
                return f"<deepseek_reasoning>\n{reasoning}\n</deepseek_reasoning>\n\n{content}"
            return content or reasoning
    except Exception as e:
        return f"Error delegating to DeepSeek-R1 32B (port 8001): {e}"

def tool_solve_santa_2026(args: dict) -> str:
    script_path = "/home/ubuntu/projects/earnmoney/competitions/santa-2026/solver.py"
    if not os.path.exists(script_path):
        return "Santa solver script " + script_path + " does not exist yet. Please write your solver script using bash_exec."
    return tool_bash_exec("python3 " + script_path, timeout=300)

def tool_send_email(to_email: str, subject: str, body: str) -> str:
    try:
        sys.path.append('/home/ubuntu/projects/earnmoney')
        import mail_client
        res = mail_client.send_email(to_email, subject, body)
        return json.dumps(res)
    except Exception as e:
        return f'Error sending email: {e}'

def tool_check_email(limit: int = 5, unread_only: bool = True) -> str:
    try:
        sys.path.append('/home/ubuntu/projects/earnmoney')
        import mail_client
        res = mail_client.check_inbox(limit=limit, unread_only=unread_only)
        return json.dumps(res)
    except Exception as e:
        return f'Error checking email: {e}'

def tool_log_friction(channel_action: str, friction: str, diagnosis: str = "", workaround_status: str = "") -> str:
    """Log an obstacle, rate limit, authentication blocker, or tool failure into FRICTION_LOG.md."""
    try:
        now_str = datetime.datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S")
        log_path = "/home/ubuntu/projects/earnmoney/FRICTION_LOG.md"
        clean_action = str(channel_action).replace("|", "/").strip()
        clean_friction = str(friction).replace("|", "/").replace("\n", " ").strip()
        clean_diag = str(diagnosis).replace("|", "/").replace("\n", " ").strip()
        clean_stat = str(workaround_status).replace("|", "/").replace("\n", " ").strip()
        line = f"| {now_str} IST | {clean_action} | {clean_friction} | {clean_diag} | {clean_stat} |\n"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line)
        return f"Successfully logged friction entry to FRICTION_LOG.md at {now_str} IST."
    except Exception as e:
        return f"Error logging friction: {e}"

def execute_tool(name: str, args: dict) -> str:
    if name == 'send_email':
        return tool_send_email(args.get('to_email', ''), args.get('subject', ''), args.get('body', ''))
    elif name == 'check_email':
        return tool_check_email(limit=args.get('limit', 5), unread_only=args.get('unread_only', True))
    elif name == 'log_friction':
        return tool_log_friction(
            channel_action=args.get('channel_action', ''),
            friction=args.get('friction', ''),
            diagnosis=args.get('diagnosis', ''),
            workaround_status=args.get('workaround_status', '')
        )
    elif name == "ask_deepseek" or name == "ask_qwen":
        return tool_ask_deepseek(args.get("prompt", ""), max_tokens=args.get("max_tokens", 1500))
    elif name == "solve_santa_2026":
        return tool_solve_santa_2026(args)
    elif name == "web_search":
        return tool_web_search(args.get("query", ""))
    elif name == "web_browse":
        return tool_web_browse(args.get("url", ""))
    elif name == "bash_exec":
        return tool_bash_exec(args.get("command", ""))
    else:
        return f"Unknown tool: {name}"
