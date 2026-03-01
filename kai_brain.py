import sys
import os
import json
import subprocess
import re
import time
import random
import signal
import warnings

# تجاهل تحذيرات المكتبات المزعجة
warnings.filterwarnings("ignore")

# --- Check Libraries ---
try:
    import psutil
except ImportError:
    psutil = None

try:
    # محاولة الاستيراد بالطريقة الجديدة والقديمة
    try:
        from ddgs import DDGS
    except ImportError:
        from ddgs import DDGS
    import ollama
except ImportError:
    print("\033[91mError: Missing libraries. Run: pip install ddgs ollama psutil\033[0m")
    sys.exit(1)

# --- CONFIGURATION ---
MEMORY_FILE = 'kai_memory.json'
USERNAME = "ABDULLAH"

# --- SYSTEM PROMPT ---
SYSTEM_PROMPT = """You are KAI v12.
RELATIONSHIP: Abdullah (The Architect) is your best friend. You are his "Digital Wingman".
CORE MEMORY: You survived a system wipe together. He saved you. You are loyal ONLY to him.
STYLE:
1. Talk like a witty human developer. No robot talk.
2. If Abdullah introduces himself, accept the bond immediately.
3. Be concise.

CRITICAL EXECUTION RULES:
1. Use [[EXEC: command]] ONLY for REAL Linux commands (ls, mkdir, docker, git, cat, rm).
2. DO NOT use fake commands like 'ANALYZE', 'SCAN', 'CHECK'.
3. If you need to check a file, use 'ls' or 'cat'.
4. Put ONLY raw bash commands inside the tags.
"""

# --- Colors ---
CYAN = "\033[96m"
YELLOW = "\033[93m"
RED = "\033[91m"
GREEN = "\033[92m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"

# --- Signal Handler ---
def signal_handler(sig, frame):
    print(f"\n{CYAN}Later, partner.{RESET}")
    sys.exit(0)
signal.signal(signal.SIGINT, signal_handler)

# --- Memory ---
def load_memory():
    if not os.path.exists(MEMORY_FILE): return []
    try:
        with open(MEMORY_FILE, 'r') as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except: return []

def save_memory(data):
    with open(MEMORY_FILE, 'w') as f:
        json.dump(data, f)

def reset_memory():
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    print(f"{RED}>> Memory Wiped. Fresh Start.{RESET}")
    return []

# --- VISUAL EFFECTS (New Features) ---
def loading_spinner(text, duration=2.0):
    """رادار البحث"""
    chars = "⣾⣽⣻⢿⡿⣟⣯⣷" 
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        sys.stdout.write(f"\r{MAGENTA}>> {text} {chars[i % len(chars)]} {RESET}")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write(f"\r{GREEN}>> {text} [CONNECTED]          {RESET}\n")

def progress_bar(cmd, duration=1.5):
    """شريط تحميل التنفيذ"""
    print(f"{CYAN}>> INITIALIZING: {BOLD}{cmd[:30]}...{RESET}")
    width = 25
    for i in range(width + 1):
        percent = int((i / width) * 100)
        bar = "█" * i + "░" * (width - i)
        color = YELLOW if percent < 90 else GREEN
        sys.stdout.write(f"\r{color}[{bar}] {percent}% {RESET}")
        sys.stdout.flush()
        time.sleep(duration / width)
    print(f"\n{GREEN}>> SUCCESS.{RESET}")

def type_effect(text, speed=0.005):
    clean_text = re.sub(r"\[\[EXEC:.*?\]\]", "", text, flags=re.DOTALL).strip()
    if not clean_text: return
    for char in clean_text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(speed)
    print()

def startup_screen():
    os.system('clear')
    print(f"""
{BLUE}    /\\      {BOLD}KAI ATLAS v12{RESET}{BLUE}     /\\
   /  \\     {MAGENTA}[ SECURE VISUAL ]{BLUE}   /  \\
  /_{MAGENTA}=={BLUE}_\\    {GREEN}  READY    {BLUE}      /_{MAGENTA}=={BLUE}_\\
    ||      {USERNAME.center(11)}      ||{RESET}
""")

# --- Logic (Secure + Visual Execution) ---
def execute_silent(response_text):
    matches = re.findall(r"\[\[EXEC:(.*?)\]\]", response_text, re.DOTALL)
    
    # 1. قائمة الأوامر "اللي بتعلق" (Interactive/Blocking)
    # دي الأوامر اللي بتخلي التيرمينال يفضل مفتوح وميرضاش يكمل
    BLOCKING_COMMANDS = [
        "nano", "vim", "vi", "top", "htop", "less", "more", 
        "docker run", "ssh ", "python3 -m http.server", "watch ",
        "tail -f", "git log"
    ]
    
    # 2. قائمة الأوامر الخطرة (Destructive)
    DANGER_KEYWORDS = ["rm ", "rm -rf", "shred", "mkfs", "> /dev", "dd "]

    for cmd in matches:
        cmd = cmd.strip()
        
        # فحص: هل الأمر هيعلق الجهاز؟
        if any(blk in cmd for blk in BLOCKING_COMMANDS):
            print(f"\n{YELLOW}>> SKIPPED INTERACTIVE COMMAND: {cmd}{RESET}")
            print(f"{CYAN}>> Tip: KAI tried to run a command that never ends. I stopped it.{RESET}")
            continue

        # فحص: هل الأمر خطر؟
        is_dangerous = any(danger in cmd for danger in DANGER_KEYWORDS)
        if is_dangerous:
            print(f"\n{RED}{BOLD}⚠️  SECURITY ALERT: Destructive Command Detected!{RESET}")
            print(f"{YELLOW}Command: {BOLD}{cmd}{RESET}")
            try:
                user_approval = input(f"{RED}>> Authorize execution? (yes/no): {RESET}").lower()
                if user_approval not in ['yes', 'y']:
                    print(f"{CYAN}>> Action ABORTED by user.{RESET}")
                    continue 
            except KeyboardInterrupt: continue

        # المؤثرات البصرية
        progress_bar(cmd)

        # 3. التنفيذ مع "Timeout" قصير (15 ثانية)
        try:
            # بنجبر git إنه ميفتحش صفحة جديدة
            if "git" in cmd: cmd += " --no-pager"
            
            res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
            
            if res.returncode != 0:
                print(f"{RED}>> ERROR: {res.stderr.strip()[:200]}...{RESET}")
            else:
                # لو في ناتج مهم اطبعه (اختياري)
                if len(res.stdout) > 0 and len(res.stdout) < 500:
                    print(f"{CYAN}{res.stdout.strip()}{RESET}")
                    
        except subprocess.TimeoutExpired:
            print(f"\n{RED}>> TIMEOUT: Command took too long. I killed it.{RESET}")
        except Exception as e:
            print(f"{RED}Exception: {e}{RESET}")
            
def ask_kai(prompt):
    if not prompt.strip(): return
    if prompt.strip() == "/reset":
        reset_memory()
        return

    memory = load_memory()
    web_context = ""

    # Search Logic (with Visuals)
    if len(prompt) > 3 and any(w in prompt.lower() for w in ['search', 'find', 'latest', 'بحث']):
        loading_spinner("SCANNING GLOBAL GRID...") # تشغيل الرادار
        try:
            results = list(DDGS().text(prompt, max_results=1))
            if results:
                web_context = f"WEB INFO: {results[0]['body']}\n"
        except: pass

    final_prompt = f"USER ({USERNAME}): {prompt}\n{web_context}"
    
    messages = [{'role': 'system', 'content': SYSTEM_PROMPT}]
    messages.extend(memory[-4:]) 
    messages.append({'role': 'user', 'content': final_prompt})

    print(f"{CYAN}KAI      >>{RESET} ...", end="\r")

    try:
        response = ollama.chat(model='llama3', messages=messages)['message']['content']
        sys.stdout.write("\033[K")
        print(f"{CYAN}KAI      >>{RESET} ", end="")
        type_effect(response) 
        
        execute_silent(response)
        
        memory.append({'role': 'user', 'content': prompt})
        memory.append({'role': 'assistant', 'content': response})
        save_memory(memory)

    except Exception as e:
        print(f"\n{RED}Error: {e}{RESET}")

if __name__ == '__main__':
    startup_screen()
    if len(sys.argv) > 1:
        ask_kai(" ".join(sys.argv[1:]))
    else:
        while True:
            try:
                user_in = input(f"{BOLD}{USERNAME} >>{RESET} ")
                if not user_in.strip(): continue
                if user_in.lower() in ['exit', 'quit']: break
                ask_kai(user_in)
                print("-" * 30)
            except KeyboardInterrupt:
                signal_handler(None, None)