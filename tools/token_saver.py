#!/usr/bin/env python3
"""Token Saver: local, dependency-free context/prompt optimizer.

No network, no quota circumvention. Estimates tokens, compresses safely,
routes tasks to model tiers, builds cache-friendly prompts, measures savings.
"""
import argparse, hashlib, json, math, re, sys
from collections import Counter

STOP=set("the a an and or of to in is are was were be been for on with as by at from this that it its into about over after before between".split())
FILLER=[r"\bplease note that\b",r"\bit is important to note that\b",r"\bin order to\b",r"\bdue to the fact that\b",r"\bat this point in time\b",r"\bfor the purpose of\b",r"\bwith regard to\b",r"\bin the event that\b",r"\ba large number of\b",r"\bhas the ability to\b"]
REPL=[("in order to","to"),("due to the fact that","because"),("at this point in time","now"),("for the purpose of","for"),("with regard to","about"),("in the event that","if"),("a large number of","many"),("has the ability to","can"),("is able to","can"),("make use of","use")]

def estimate(text):
    if not text: return 0
    # calibrated rough BPE estimate: words + punctuation, CJK chars
    cjk=len(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]",text))
    words=re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9_]+",text)
    punct=len(re.findall(r"[^\w\s]",text,re.UNICODE))
    long=sum(max(0,len(w)-8)//6 for w in words)
    return max(1,round(len(words)*1.18+punct*0.55+cjk*0.9+long))

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+",text) if s.strip()]

def dedupe_lines(text):
    seen=set(); out=[]
    for line in text.splitlines():
        k=re.sub(r"\s+"," ",line.strip().lower())
        if k and k in seen: continue
        seen.add(k); out.append(line.rstrip())
    return "\n".join(out).strip()

def fold_logs(text, keep=3):
    lines=text.splitlines(); out=[]; i=0
    def norm(s): return re.sub(r"\d+","#",re.sub(r"\b[0-9a-f]{8,}\b","#",s.lower()))
    while i<len(lines):
        j=i+1
        while j<len(lines) and norm(lines[j])==norm(lines[i]) and lines[i].strip(): j+=1
        n=j-i
        if n>keep:
            out.extend(lines[i:i+keep]); out.append(f"[... {n-keep} similar lines folded ...]")
        else: out.extend(lines[i:j])
        i=j
    return "\n".join(out)

def minify_json_text(text):
    try:
        obj=json.loads(text); return json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True)
    except Exception: return text

def compress(text, ratio=0.6, query=""):
    original=text
    text=minify_json_text(text.strip())
    text=fold_logs(dedupe_lines(text))
    for a,b in REPL: text=re.sub(a,b,text,flags=re.I)
    text=re.sub(r"[ \t]+"," ",text); text=re.sub(r"\n{3,}","\n\n",text)
    if estimate(text)<=max(20,estimate(original)*ratio): return text.strip()
    sents=sentences(text)
    if len(sents)<=2: return text.strip()
    q=set(re.findall(r"\w+",query.lower()))-STOP
    freq=Counter(w for w in re.findall(r"\w+",text.lower()) if w not in STOP and len(w)>2)
    scored=[]
    for idx,s in enumerate(sents):
        words=[w for w in re.findall(r"\w+",s.lower()) if w not in STOP]
        score=sum(freq[w] for w in words)/max(1,len(words)) + 3*len(q & set(words))
        if re.search(r"\b(must|never|always|error|fail|important|deadline|budget|security|do not|required)\b",s,re.I): score+=4
        if idx==0: score+=2
        scored.append((score,idx,s))
    target=max(20,estimate(original)*ratio); chosen=[]; total=0
    for score,idx,s in sorted(scored,reverse=True):
        c=estimate(s)
        if chosen and total+c>target: continue
        chosen.append((idx,s)); total+=c
        if total>=target: break
    return " ".join(s for _,s in sorted(chosen)).strip()

def trim_history(messages, max_tokens=4000, keep_last=6):
    """messages list dict role/content. Keep system + summary placeholder + recent."""
    if estimate(json.dumps(messages))<=max_tokens: return messages,0
    system=[m for m in messages if m.get("role")=="system"][:1]
    rest=[m for m in messages if m.get("role")!="system"]
    recent=rest[-keep_last:]; older=rest[:-keep_last]
    summary_text=compress("\n".join(m.get("content","") for m in older),ratio=0.25)
    out=system+([{"role":"system","content":"Summary of earlier conversation:\n"+summary_text}] if summary_text else [])+recent
    while estimate(json.dumps(out))>max_tokens and len(out)>2:
        # shrink summary first, then drop oldest recent
        if len(out)>3 and out[1]["content"].startswith("Summary"):
            out[1]["content"]=compress(out[1]["content"],ratio=0.6)
            if estimate(json.dumps(out))<=max_tokens: break
        out.pop(2 if len(out)>3 else 1)
    return out, estimate(json.dumps(messages))-estimate(json.dumps(out))

def route(task):
    t=task.lower(); score=0; reasons=[]
    hard=["prove","architecture","security audit","legal","medical","research","debug complex","race condition","optimize algorithm","strategy","multi-step","agent","refactor large"]
    easy=["classify","extract","translate","summarize short","format","rename","list","yes or no","sentiment","tag","convert"]
    for k in hard:
        if k in t: score+=3; reasons.append(k)
    for k in easy:
        if k in t: score-=2; reasons.append(k)
    if len(task)>4000: score+=2; reasons.append("long input")
    if re.search(r"\b(code|bug|test|deploy|database)\b",t): score+=1; reasons.append("code")
    tier="small" if score<=-1 else "medium" if score<=2 else "frontier"
    return {"tier":tier,"score":score,"reasons":reasons,"advice":{"small":"Use cheapest capable model; short output schema.","medium":"Use mid model; verify with tests/rubric.","frontier":"Use strongest model only for hard part; delegate subtasks down."}[tier]}

def cache_prompt(system, examples, dynamic):
    stable=(system.strip()+"\n\n"+examples.strip()).strip()
    return {"stable_prefix":stable,"dynamic_suffix":dynamic.strip(),"prefix_hash":hashlib.sha256(stable.encode()).hexdigest(),"prefix_tokens_est":estimate(stable),"rules":["Keep stable prefix byte-identical","No timestamps/IDs/random order in prefix","Dynamic user data last","Reuse same tool/schema order"]}

def budget_plan(task, max_tokens):
    r=route(task)
    return {"task_tokens_est":estimate(task),"max_tokens":max_tokens,"route":r,"split":{"context":round(max_tokens*0.55),"reasoning_output":round(max_tokens*0.35),"reserve":round(max_tokens*0.10)},"steps":["Retrieve only relevant chunks","Compress logs/history","Stable prefix first","Structured short output","Stop when rubric passes","Cache exact repeats locally"]}

def report(before, after):
    b,a=estimate(before),estimate(after)
    return {"before_tokens_est":b,"after_tokens_est":a,"saved_tokens_est":b-a,"saved_percent":round(100*(b-a)/b,1) if b else 0}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    for name in ["estimate","compress","route","budget"]:
        s=sub.add_parser(name); s.add_argument("text",nargs="?",default=""); s.add_argument("--file"); s.add_argument("--ratio",type=float,default=0.6); s.add_argument("--query",default=""); s.add_argument("--max-tokens",type=int,default=4000)
    s=sub.add_parser("cache"); s.add_argument("--system",default=""); s.add_argument("--examples",default=""); s.add_argument("--dynamic",default="")
    a=p.parse_args()
    text=open(a.file,encoding="utf-8").read() if getattr(a,"file",None) else getattr(a,"text","")
    if a.cmd=="estimate": print(json.dumps({"tokens_est":estimate(text)}))
    elif a.cmd=="compress":
        out=compress(text,a.ratio,a.query); print(out); print(json.dumps(report(text,out)),file=sys.stderr)
    elif a.cmd=="route": print(json.dumps(route(text),indent=2))
    elif a.cmd=="budget": print(json.dumps(budget_plan(text,a.max_tokens),indent=2))
    elif a.cmd=="cache": print(json.dumps(cache_prompt(a.system,a.examples,a.dynamic),indent=2))
if __name__=="__main__": main()
