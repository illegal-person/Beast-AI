import requests
import json
import random
import time
import sys
import os
import re
import urllib.request
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from colorama import Fore, Style, init
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: sklearn not available. RAG functionality will be limited.")

# Initialize colorama
init(autoreset=True)

# ==========================================
# CONFIGURATION: ADJUST DARKNESS HERE
# ==========================================
DARKNESS_LEVEL = 0.2  # 0.0 = Intense/Vibrant | 0.8 = Dark/Grim
API_KEY = os.getenv("OPENROUTER_API_KEY")
ENDPOINT = os.getenv("OPENROUTER_ENDPOINT", "https://openrouter.ai/api/v1/chat/completions")

# Palette: Red, White, Grey
C_RED   = (220, 20, 60)   # Crimson Red
C_WHITE = (240, 240, 240) # Sharp White
C_GREY  = (80, 80, 80)    # Deep Shadow Grey
RESET_ANSI = "\033[0m"

# RAG Configuration
RAG_DIR = os.getenv("RAG_DIR", "rag_storage")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
MAX_CONTEXT_LENGTH = int(os.getenv("MAX_CONTEXT_LENGTH", "2000"))

STREAM_COLORS = [
    Fore.CYAN, Fore.LIGHTCYAN_EX, Fore.LIGHTBLUE_EX,
    Fore.LIGHTGREEN_EX, Fore.LIGHTYELLOW_EX, Fore.LIGHTMAGENTA_EX
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# --- ASCII ART DATA ---
ascii_art_raw = r"""
███████████████████████████████████
███████████████████████████████████
█████████████▒▒▒▒▒▒▒▒▒█████████████ 
█████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒█████████
███████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒███████
██████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒██████
█████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒█████
█████▒▒▒▒█▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒█▒▒▒▒█████
████▒▒▒▒███▒▒▒▒▒▒▒▒▒▒▒▒▒███▒▒▒▒████
███▒▒▒▒██████▒▒▒▒▒▒▒▒▒██████▒▒▒▒███
███▒▒▒███▐▀███▒▒▒▒▒▒▒███▀▌███▒▒▒███
███▒▒▒██▄▐▌▄███▒▒▒▒▒███▄▐▌▄██▒▒▒███
███▒▒▒▒██▌███▒▒▒█▒█▒▒▒███▐██▒▒▒▒███
██▒▒▒▒▒▒███▒▒▒▒██▒██▒▒▒▒███▒▒▒▒▒▒██
█▒▒▒▒▒▒▒▒█▒▒▒▒██▒▒▒██▒▒▒▒█▒▒▒▒▒▒▒▒█
█▒▒▒▒▒▒▒▒▒▒▒▒▒█▒▒▒▒▒█▒▒▒▒▒▒▒▒▒▒▒▒▒█
█▒▒▒▒█▒▒█▒▒▒▒██▒▒▒▒▒██▒▒▒▒█▒▒█▒▒▒▒█
██▒▒▒█▒▒█▒▒▒▒█▒██▒██▒█▒▒▒▒█▒▒█▒▒▒██
███▒█▒▒█▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒█▒▒█▒███
█████▒▒█▒▒▒▐███████████▌▒▒▒█▒▒█████
███████▒▒▒▐█▀██▀███▀██▀█▌▒▒▒███████
███████▒▒▒▒█▐██▐███▌██▌█▒▒▒▒███████
███████▒▒▒▒▒▐▒▒▐▒▒▒▌▒▒▌▒▒▒▒▒███████
████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒████████
████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒████████
█████████▒▒█▒█▒▒▒█▒▒▒█▒█▒▒█████████
█████████▒██▒█▒▒▒█▒▒▒█▒██▒█████████
██████████████▒▒███▒▒██████████████
██████████████▒█████▒██████████████
███████████████████████████████████
███████████████████████████████████

██████╗ ███████╗ █████╗ ███████╗████████╗      █████╗   ██╗
██╔══██╗██╔════╝██╔══██╗██╔════╝╚══██╔══╝      ██╔══██╗  ██║
██████╔╝█████╗  ███████║███████╗   ██║ █████╗  ███████║  ██║
██╔══██╗██╔══╝  ██╔══██║╚════██║   ██║ ╚════╝  ██╔══██║  ██║
██████╔╝███████╗██║  ██║███████║   ██║          ██║  ██║  ██║
╚═════╝ ╚══════╝╚═╝  ╚═╝╚══════    ╚═╝          ╚═╝  ╚═╝  ╚═╝
"""

def get_color(r, g, b, darkness):
    factor = 1.0 - darkness
    return f"\033[38;2;{int(r*factor)};{int(g*factor)};{int(b*factor)}m"

def display_welcome_art():
    """
    Renders the custom RGB ASCII art with specific character mapping.
    """
    c_r = get_color(*C_RED, DARKNESS_LEVEL)
    c_w = get_color(*C_WHITE, DARKNESS_LEVEL)
    c_g = get_color(*C_GREY, DARKNESS_LEVEL)
    
    is_text = False
    newline_count = 0
    output = []

    print(f"{Fore.LIGHTBLACK_EX}Initializing {Fore.RED}BEAST-AI{Style.RESET_ALL} System...")
    
    for char in ascii_art_raw:
        if char == '\n':
            output.append(char)
            newline_count += 1
            if newline_count > 1:
                is_text = True
            continue
        
        newline_count = 0
        
        if is_text:
            output.append(f"{c_r}{char}")
        else:
            if char in ['█', '▀', '▄']:
                output.append(f"{c_r}{char}")
            elif char in ['▐', '▌']:
                output.append(f"{c_w}{char}")
            elif char == '▒':
                output.append(f"{c_g}{char}")
            else:
                output.append(char)

    print("".join(output) + RESET_ANSI)
    print(f"{Style.BRIGHT}{Fore.RED}⚠ System Online. Proceed with caution.{Style.RESET_ALL}\n")

# --- RAG Functions (Keep as they were) ---

def initialize_rag_storage():
    if not os.path.exists(RAG_DIR):
        os.makedirs(RAG_DIR)
    for subdir in ["documents", "links", "chunks"]:
        subdir_path = os.path.join(RAG_DIR, subdir)
        if not os.path.exists(subdir_path):
            os.makedirs(subdir_path)

def get_rag_files():
    files = []
    documents_dir = os.path.join(RAG_DIR, "documents")
    links_dir = os.path.join(RAG_DIR, "links")
    if os.path.exists(documents_dir):
        files.extend([os.path.join(documents_dir, f) for f in os.listdir(documents_dir) if f.endswith(('.txt', '.md', '.py', '.js', '.html', '.css', '.json'))])
    if os.path.exists(links_dir):
        files.extend([os.path.join(links_dir, f) for f in os.listdir(links_dir) if f.endswith('.txt')])
    return files

def clean_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/\\]', '', text)
    return text.strip()

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    if len(text) <= chunk_size: return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end < len(text):
            sentence_end = text.rfind('.', start, end)
            if sentence_end > start: end = sentence_end + 1
        chunks.append(text[start:end].strip())
        start = end - overlap if end - overlap > start else end
    return [c for c in chunks if c]

def save_chunks(chunks, source_file):
    chunks_dir = os.path.join(RAG_DIR, "chunks")
    base_name = os.path.splitext(os.path.basename(source_file))[0]
    for i, chunk in enumerate(chunks):
        chunk_path = os.path.join(chunks_dir, f"{base_name}_chunk_{i+1}.txt")
        with open(chunk_path, 'w', encoding='utf-8') as f:
            f.write(f"Source: {source_file}\nChunk: {i+1}/{len(chunks)}\n" + "="*50 + "\n" + chunk)
    return len(chunks)

def scrape_webpage(url):
    try:
        headers_scrape = {'User-Agent': 'Mozilla/5.0'}
        response = urllib.request.urlopen(urllib.request.Request(url, headers=headers_scrape))
        soup = BeautifulSoup(response.read().decode('utf-8'), 'html.parser')
        for s in soup(["script", "style"]): s.decompose()
        return ' '.join(soup.get_text().split())
    except Exception as e:
        print(f"Scrape error: {e}")
        return None

def save_link_content(url, content):
    links_dir = os.path.join(RAG_DIR, "links")
    filename = f"{urlparse(url).netloc.replace('.', '_')}_{int(time.time())}.txt"
    filepath = os.path.join(links_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"Source URL: {url}\n" + "="*50 + "\n" + content)
    return filepath

def load_all_chunks():
    chunks_dir = os.path.join(RAG_DIR, "chunks")
    chunks = []
    if not os.path.exists(chunks_dir): return chunks
    for filename in os.listdir(chunks_dir):
        if filename.endswith('.txt'):
            try:
                with open(os.path.join(chunks_dir, filename), 'r', encoding='utf-8') as f:
                    content = f.read().split('='*50)[-1].strip()
                    if content: chunks.append({'content': content, 'source': filename})
            except: pass
    return chunks

def search_chunks(query, top_k=3):
    chunks = load_all_chunks()
    if not chunks: return []
    if not SKLEARN_AVAILABLE:
        query_words = query.lower().split()
        scored = sorted([(c, sum(1 for w in query_words if w in c['content'].lower())) for c in chunks], key=lambda x: x[1], reverse=True)
        return [x[0] for x in scored if x[1] > 0][:top_k]
    
    docs = [c['content'] for c in chunks] + [query]
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform(docs)
    sims = cosine_similarity(tfidf[-1], tfidf[:-1]).flatten()
    return [chunks[i] for i in sims.argsort()[-top_k:][::-1] if sims[i] > 0.1]

def get_rag_context(query):
    chunks = search_chunks(query)
    return "".join([f"[From: {c['source']}]\n{c['content']}\n\n" for c in chunks])

# --- Chat Interface ---

def add_file_to_rag_direct(file_path):
    if not os.path.exists(file_path): return f"Error: File not found"
    try:
        with open(file_path, 'r', encoding='utf-8') as f: content = clean_text(f.read())
        dest = os.path.join(RAG_DIR, "documents", os.path.basename(file_path))
        with open(dest, 'w', encoding='utf-8') as f: f.write(content)
        count = save_chunks(chunk_text(content), dest)
        return f"✓ Added {file_path} ({count} chunks)"
    except Exception as e: return str(e)

def add_link_to_rag_direct(url):
    content = scrape_webpage(url)
    if not content: return "Scrape failed"
    cleaned = clean_text(content)
    path = save_link_content(url, cleaned)
    count = save_chunks(chunk_text(cleaned), path)
    return f"✓ Added {url} ({count} chunks)"

def list_rag_content():
    files = get_rag_files()
    print(f"\n{Fore.CYAN}--- RAG Content ---")
    for f in files: print(f" - {os.path.basename(f)}")

def chat_with_ai(use_rag=False):
    display_welcome_art()
    messages = []
    
    while True:
        user_input = input(f"\n{Fore.GREEN}You: {Style.RESET_ALL}").strip()
        if user_input.lower() in ['quit', 'exit']: break
        
        if user_input.startswith('/'):
            parts = user_input.split(' ', 1)
            cmd, param = parts[0], parts[1] if len(parts)>1 else ""
            if cmd == '/addfile': print(add_file_to_rag_direct(param))
            elif cmd == '/addlink': print(add_link_to_rag_direct(param))
            elif cmd == '/ragstatus': list_rag_content()
            continue

        if use_rag:
            ctx = get_rag_context(user_input)
            if ctx: messages.append({"role": "system", "content": f"Context:\n{ctx}"})

        messages.append({"role": "user", "content": user_input})
        data = {
            "model": os.getenv("AI_MODEL", "cognitivecomputations/dolphin-mistral-24b-venice-edition:free"),
            "messages": messages, "stream": True
        }
        
        print(f"{Fore.MAGENTA}AI: {Style.RESET_ALL}", end="", flush=True)
        full_res = ""
        color = random.choice(STREAM_COLORS)
        
        try:
            with requests.post(ENDPOINT, headers=headers, json=data, stream=True) as res:
                for line in res.iter_lines():
                    if line:
                        line = line.decode('utf-8')
                        if line.startswith('data: '):
                            chunk = line[6:]
                            if chunk.strip() == '[DONE]': break
                            try:
                                content = json.loads(chunk)['choices'][0].get('delta', {}).get('content', '')
                                print(f"{color}{content}", end='', flush=True)
                                full_res += content
                            except: continue
                messages.append({"role": "assistant", "content": full_res})
                print(Style.RESET_ALL)
        except Exception as e: print(f"\nError: {e}")

if __name__ == "__main__":
    initialize_rag_storage()
    while True:
        print(f"\n{Fore.CYAN}=== BEAST AI System ===")
        print("1. Chat (Normal)\n2. Chat (RAG)\n3. Exit")
        c = input(f"\n{Fore.YELLOW}Choice: {Style.RESET_ALL}")
        if c == '1': chat_with_ai(False)
        elif c == '2': chat_with_ai(True)
        elif c == '3': break