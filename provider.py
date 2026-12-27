import json, os, urllib.request, urllib.error

def chat(messages, system="You are a helpful coding assistant.", temperature=0.2):
    base=os.getenv("AI_BASE_URL","http://localhost:11434/v1").rstrip("/")
    model=os.getenv("AI_MODEL","qwen2.5-coder:7b")
    key=os.getenv("AI_API_KEY","ollama")
    payload={"model":model,"messages":[{"role":"system","content":system}]+messages,"temperature":temperature}
    req=urllib.request.Request(base+"/chat/completions",data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=180) as r:
            return json.loads(r.read().decode())["choices"][0]["message"]["content"].strip()
    except urllib.error.URLError as e:
        raise RuntimeError(f"Cannot reach {base}. Start Ollama and pull {model}, or configure AI_BASE_URL/AI_MODEL/AI_API_KEY. Details: {e}")
