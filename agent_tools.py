import os
import re
import subprocess
import urllib.request
import urllib.parse
from bs4 import BeautifulSoup
import markdownify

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

def tool_bash_exec(command: str, timeout: int = 30) -> str:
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
            result.append(f"STDOUT:\n{out}")
        if err:
            result.append(f"STDERR:\n{err}")
        if not result:
            result.append(f"(Command exited with code {res.returncode})")
        return "\n".join(result)
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout} seconds."
    except Exception as e:
        return f"Error executing command: {e}"

def tool_ask_qwen(prompt: str, max_tokens: int = 512) -> str:
    """Delegate a specialized sub-task, code implementation, or independent verification check to Qwen 2.5 32B (port 8001)."""
    try:
        import json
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
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error delegating to Qwen specialist: {e}"

def execute_tool(name: str, args: dict) -> str:
    if name == "web_search":
        return tool_web_search(args.get("query", ""))
    elif name == "web_browse":
        return tool_web_browse(args.get("url", ""))
    elif name == "bash_exec":
        return tool_bash_exec(args.get("command", ""))
    elif name == "ask_qwen":
        return tool_ask_qwen(args.get("prompt", ""), max_tokens=args.get("max_tokens", 512))
    else:
        return f"Unknown tool: {name}"
