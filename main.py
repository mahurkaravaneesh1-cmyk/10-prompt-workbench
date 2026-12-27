import argparse, json
from pathlib import Path
from provider import chat

STORE=Path("prompts.json")
def load():
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}
def save(data): STORE.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description="Prompt Workbench")
    sub=p.add_subparsers(dest="cmd",required=True)
    add=sub.add_parser("add"); add.add_argument("name"); add.add_argument("template"); add.add_argument("--system",default="You are a helpful assistant.")
    ls=sub.add_parser("list")
    show=sub.add_parser("show"); show.add_argument("name")
    run=sub.add_parser("run"); run.add_argument("name"); run.add_argument("--var",action="append",default=[],help="KEY=VALUE; repeat as needed")
    rm=sub.add_parser("delete"); rm.add_argument("name")
    a=p.parse_args(); data=load()
    if a.cmd=="add":
        data[a.name]={"template":a.template,"system":a.system}; save(data); print("Saved prompt:",a.name)
    elif a.cmd=="list":
        print("\n".join(sorted(data)) if data else "No prompts saved.")
    elif a.cmd=="show":
        if a.name not in data: raise SystemExit("Prompt not found.")
        print(json.dumps(data[a.name],indent=2))
    elif a.cmd=="delete":
        if a.name not in data: raise SystemExit("Prompt not found.")
        del data[a.name]; save(data); print("Deleted:",a.name)
    elif a.cmd=="run":
        if a.name not in data: raise SystemExit("Prompt not found.")
        variables={}
        for item in a.var:
            if "=" not in item: raise SystemExit(f"Invalid --var {item!r}; expected KEY=VALUE")
            k,v=item.split("=",1); variables[k]=v
        try: rendered=data[a.name]["template"].format(**variables)
        except KeyError as e: raise SystemExit(f"Missing template variable: {e}")
        try: print(chat([{"role":"user","content":rendered}],data[a.name].get("system","You are helpful.")))
        except RuntimeError as e: raise SystemExit(str(e))
if __name__=="__main__": main()
