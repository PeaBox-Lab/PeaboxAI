
from __future__ import annotations
import json
import subprocess
from dataclasses import dataclass, field
import requests
from openai import OpenAI
from anthropic import Anthropic

@dataclass
class ModelInfo:
    id: str
    capabilities: set[str] = field(default_factory=set)
    parameters: dict = field(default_factory=dict)
    details: dict = field(default_factory=dict)

PROVIDER_PRESETS = {
    "SSH Ollama": {"kind": "ssh_ollama"},
    "Direct Ollama": {"kind": "direct_ollama", "base_url": "http://localhost:11434"},
    "LiteLLM": {"kind": "openai_compatible", "base_url": "http://localhost:4000/v1"},
    "Open WebUI": {"kind": "openai_compatible", "base_url": "http://localhost:3000/api"},
    "OpenAI": {"kind": "openai_compatible", "base_url": "https://api.openai.com/v1"},
    "Anthropic": {"kind": "anthropic", "base_url": "https://api.anthropic.com"},
    "Google Gemini": {"kind": "openai_compatible", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/"},
    "OpenRouter": {"kind": "openai_compatible", "base_url": "https://openrouter.ai/api/v1"},
    "Groq": {"kind": "openai_compatible", "base_url": "https://api.groq.com/openai/v1"},
    "Custom OpenAI-compatible": {"kind": "openai_compatible", "base_url": ""},
}


def _parse_parameters(text):
    result = {}
    for line in (text or "").splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0] not in result:
            result[parts[0]] = parts[1].strip().strip('"')
    return result


def _ssh_base(settings):
    key = settings.get("key_path", "")
    host = settings.get("host", "")
    user = settings.get("user", "opc")
    port = str(settings.get("port", 22))
    if not key or not host:
        raise ValueError("Configure the SSH host and private-key path.")
    return ["ssh", "-i", key, "-p", port, "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", f"{user}@{host}"]


def _ssh_json(settings, endpoint, payload=None, timeout=120):
    remote = f"curl -sS --fail-with-body http://127.0.0.1:11434{endpoint}"
    if payload is not None:
        remote += " -H 'Content-Type: application/json' --data-binary @-"
    proc = subprocess.run(_ssh_base(settings) + [remote], input=json.dumps(payload) if payload is not None else None, capture_output=True, text=True, timeout=timeout)
    if proc.returncode:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "SSH request failed")
    return json.loads(proc.stdout)


def _http_json(base_url, endpoint, payload=None, api_key="", timeout=120):
    url = base_url.rstrip("/") + endpoint
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    response = requests.get(url, headers=headers, timeout=timeout) if payload is None else requests.post(url, headers=headers, json=payload, timeout=timeout)
    response.raise_for_status()
    return response.json()


def discover_models(provider, settings, api_key=""):
    kind = PROVIDER_PRESETS[provider]["kind"]
    if kind in {"ssh_ollama", "direct_ollama"}:
        call = (lambda e, p=None: _ssh_json(settings, e, p)) if kind == "ssh_ollama" else (lambda e, p=None: _http_json(settings["base_url"], e, p, api_key))
        tags = call("/api/tags")
        output = []
        for item in tags.get("models", []):
            name = item.get("name") or item.get("model")
            detail = call("/api/show", {"model": name})
            output.append(ModelInfo(name, set(detail.get("capabilities", [])), _parse_parameters(detail.get("parameters", "")), detail.get("details", {})))
        return output
    if kind == "anthropic":
        client = Anthropic(api_key=api_key)
        return [ModelInfo(x.id, infer_cloud_capabilities(provider, x.id)) for x in client.models.list(limit=100).data]
    client = OpenAI(api_key=api_key or "not-required", base_url=settings["base_url"])
    return [ModelInfo(x.id, infer_cloud_capabilities(provider, x.id)) for x in client.models.list().data]


def infer_cloud_capabilities(provider, model):
    value = model.lower()
    caps = {"chat", "attachments_text"}
    if any(token in value for token in ("gpt-4o", "gpt-5", "claude", "gemini", "vision", "vl")):
        caps.add("vision")
    if any(token in value for token in ("o1", "o3", "o4", "gpt-5", "claude", "gemini-2.5", "gemini-3", "reason", "deepseek-r1")):
        caps.add("thinking")
    return caps


def _ollama_payload(model, messages, images, settings):
    outgoing = [dict(m) for m in messages]
    if images:
        outgoing[-1]["images"] = [x["base64"] for x in images]
    payload = {"model": model, "messages": outgoing, "stream": False}
    reasoning = settings.get("reasoning", "Default")
    if reasoning != "Default":
        payload["think"] = False if reasoning == "Off" else reasoning.lower() if reasoning in {"Low", "Medium", "High", "Max"} else True
    if not settings.get("use_defaults", True):
        payload["options"] = {
            "temperature": settings["temperature"], "top_p": settings["top_p"], "top_k": settings["top_k"],
            "repeat_penalty": settings["repeat_penalty"], "num_ctx": settings["num_ctx"]
        }
    return payload


def chat(provider, model, messages, images, settings, api_key=""):
    kind = PROVIDER_PRESETS[provider]["kind"]
    if kind in {"ssh_ollama", "direct_ollama"}:
        payload = _ollama_payload(model, messages, images, settings)
        data = _ssh_json(settings, "/api/chat", payload, 1800) if kind == "ssh_ollama" else _http_json(settings["base_url"], "/api/chat", payload, api_key, 1800)
        msg = data.get("message", {})
        return msg.get("content", ""), msg.get("thinking", "")
    if kind == "anthropic":
        converted = []
        for m in messages:
            if m["role"] == "system":
                continue
            converted.append({"role": m["role"], "content": m["content"]})
        if images:
            converted[-1]["content"] = [{"type": "text", "text": messages[-1]["content"]}] + [
                {"type": "image", "source": {"type": "base64", "media_type": image["media_type"], "data": image["base64"]}} for image in images
            ]
        kwargs = {"model": model, "messages": converted, "max_tokens": settings.get("max_tokens", 4096)}
        if not settings.get("use_defaults", True):
            kwargs.update({"temperature": settings["temperature"], "top_p": settings["top_p"]})
        response = Anthropic(api_key=api_key).messages.create(**kwargs)
        return "\n".join(block.text for block in response.content if getattr(block, "type", "") == "text"), ""
    converted = [dict(m) for m in messages]
    if images:
        converted[-1]["content"] = [{"type": "text", "text": messages[-1]["content"]}] + [
            {"type": "image_url", "image_url": {"url": f"data:{image['media_type']};base64,{image['base64']}"}} for image in images
        ]
    kwargs = {"model": model, "messages": converted}
    if not settings.get("use_defaults", True):
        kwargs.update({"temperature": settings["temperature"], "top_p": settings["top_p"], "max_tokens": settings.get("max_tokens", 4096)})
    reasoning = settings.get("reasoning", "Default")
    if reasoning in {"Low", "Medium", "High"}:
        kwargs["reasoning_effort"] = reasoning.lower()
    response = OpenAI(api_key=api_key or "not-required", base_url=settings["base_url"]).chat.completions.create(**kwargs)
    return response.choices[0].message.content or "", ""


def stream_chat(provider, model, messages, images, settings, api_key=""):
    """Yield provider text chunks as they arrive. Closing the generator closes the provider stream."""
    kind = PROVIDER_PRESETS[provider]["kind"]
    if kind in {"ssh_ollama", "direct_ollama"}:
        outgoing = [dict(m) for m in messages]
        if images:
            outgoing[-1]["images"] = [x["base64"] for x in images]
        payload = {"model": model, "messages": outgoing, "stream": True}
        reasoning = settings.get("reasoning", "Default")
        if reasoning != "Default": payload["think"] = False if reasoning == "Off" else reasoning.lower()
        if not settings.get("use_defaults", True):
            payload["options"] = {k: settings[k] for k in ("temperature", "top_p", "top_k", "repeat_penalty", "num_ctx") if k in settings}
        if kind == "direct_ollama":
            response = requests.post(settings["base_url"].rstrip("/") + "/api/chat", json=payload, stream=True, timeout=(20, 1800))
            response.raise_for_status()
            try:
                for line in response.iter_lines(decode_unicode=True):
                    if not line: continue
                    data = json.loads(line); chunk = data.get("message", {}).get("content", "")
                    if chunk: yield chunk
            finally: response.close()
            return
        remote = "curl -sS -N --fail-with-body http://127.0.0.1:11434/api/chat -H 'Content-Type: application/json' --data-binary @-"
        proc = subprocess.Popen(_ssh_base(settings) + [remote], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        try:
            proc.stdin.write(json.dumps(payload)); proc.stdin.close()
            for line in proc.stdout:
                if not line.strip(): continue
                data = json.loads(line); chunk = data.get("message", {}).get("content", "")
                if chunk: yield chunk
            code = proc.wait(timeout=10)
            if code: raise RuntimeError(proc.stderr.read().strip() or "SSH Ollama stream failed")
        finally:
            if proc.poll() is None: proc.terminate()
        return
    if kind == "anthropic":
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        converted = [{"role":m["role"],"content":m["content"]} for m in messages if m["role"] != "system"]
        if images:
            converted[-1]["content"] = [{"type":"text","text":messages[-1]["content"]}] + [{"type":"image","source":{"type":"base64","media_type":x["media_type"],"data":x["base64"]}} for x in images]
        kwargs = {"model":model,"messages":converted,"max_tokens":settings.get("max_tokens",4096)}
        if system: kwargs["system"] = system
        if not settings.get("use_defaults", True): kwargs.update(temperature=settings["temperature"], top_p=settings["top_p"])
        with Anthropic(api_key=api_key).messages.stream(**kwargs) as stream:
            for text in stream.text_stream:
                if text: yield text
        return
    converted = [dict(m) for m in messages]
    if images:
        converted[-1]["content"] = [{"type":"text","text":messages[-1]["content"]}] + [{"type":"image_url","image_url":{"url":f"data:{x['media_type']};base64,{x['base64']}"}} for x in images]
    kwargs = {"model":model,"messages":converted,"stream":True}
    if not settings.get("use_defaults", True): kwargs.update(temperature=settings["temperature"], top_p=settings["top_p"], max_tokens=settings.get("max_tokens",4096))
    reasoning = settings.get("reasoning", "Default")
    if reasoning in {"Low","Medium","High"}: kwargs["reasoning_effort"] = reasoning.lower()
    stream = OpenAI(api_key=api_key or "not-required", base_url=settings["base_url"]).chat.completions.create(**kwargs)
    try:
        for event in stream:
            chunk = event.choices[0].delta.content if event.choices else None
            if chunk: yield chunk
    finally:
        close = getattr(stream, "close", None)
        if close: close()


def stream_chat_events(provider, model, messages, images, settings, api_key=""):
    """Yield {'type':'text'|'usage'|'done', ...}. Exact usage is emitted when a provider exposes it."""
    kind=PROVIDER_PRESETS[provider]["kind"]
    if kind in {"direct_ollama","ssh_ollama"}:
        outgoing=[dict(m) for m in messages]
        if images: outgoing[-1]["images"]=[x["base64"] for x in images]
        payload={"model":model,"messages":outgoing,"stream":True}
        reasoning=settings.get("reasoning","Default")
        if reasoning!="Default":payload["think"]=False if reasoning=="Off" else reasoning.lower()
        if not settings.get("use_defaults",True):payload["options"]={k:settings[k] for k in ("temperature","top_p","top_k","repeat_penalty","num_ctx") if k in settings}
        def consume(lines):
            for line in lines:
                if isinstance(line,bytes): line=line.decode('utf-8','replace')
                if not line or not line.strip():continue
                d=json.loads(line);text=d.get('message',{}).get('content','')
                if text:yield {'type':'text','text':text}
                if d.get('done'):
                    inp=d.get('prompt_eval_count');out=d.get('eval_count');total=(inp+out) if isinstance(inp,int) and isinstance(out,int) else None
                    yield {'type':'usage','input_tokens':inp,'output_tokens':out,'total_tokens':total,'token_source':'provider','estimated':False,'finish_reason':d.get('done_reason'),'eval_duration_ns':d.get('eval_duration'),'total_duration_ns':d.get('total_duration')}
        if kind=='direct_ollama':
            r=requests.post(settings['base_url'].rstrip('/')+'/api/chat',json=payload,stream=True,timeout=(20,1800));r.raise_for_status()
            try:yield from consume(r.iter_lines(decode_unicode=True))
            finally:r.close()
        else:
            remote="curl -sS -N --fail-with-body http://127.0.0.1:11434/api/chat -H 'Content-Type: application/json' --data-binary @-";proc=subprocess.Popen(_ssh_base(settings)+[remote],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
            try:
                proc.stdin.write(json.dumps(payload));proc.stdin.close();yield from consume(proc.stdout);code=proc.wait(timeout=10)
                if code:raise RuntimeError(proc.stderr.read().strip() or 'SSH Ollama stream failed')
            finally:
                if proc.poll() is None:proc.terminate()
        yield {'type':'done'};return
    if kind=='anthropic':
        system='\n'.join(m['content'] for m in messages if m['role']=='system');converted=[{'role':m['role'],'content':m['content']} for m in messages if m['role']!='system']
        if images:converted[-1]['content']=[{'type':'text','text':messages[-1]['content']}]+[{'type':'image','source':{'type':'base64','media_type':x['media_type'],'data':x['base64']}} for x in images]
        kw={'model':model,'messages':converted,'max_tokens':settings.get('max_tokens',4096)}
        if system:kw['system']=system
        if not settings.get('use_defaults',True):kw.update(temperature=settings['temperature'],top_p=settings['top_p'])
        with Anthropic(api_key=api_key).messages.stream(**kw) as stream:
            for text in stream.text_stream:
                if text:yield {'type':'text','text':text}
            final=stream.get_final_message();u=getattr(final,'usage',None);inp=getattr(u,'input_tokens',None);out=getattr(u,'output_tokens',None);total=(inp+out) if isinstance(inp,int) and isinstance(out,int) else None
            yield {'type':'usage','input_tokens':inp,'output_tokens':out,'total_tokens':total,'token_source':'provider','estimated':False,'finish_reason':getattr(final,'stop_reason',None)}
        yield {'type':'done'};return
    converted=[dict(m) for m in messages]
    if images:converted[-1]['content']=[{'type':'text','text':messages[-1]['content']}]+[{'type':'image_url','image_url':{'url':f"data:{x['media_type']};base64,{x['base64']}"}} for x in images]
    kw={'model':model,'messages':converted,'stream':True,'stream_options':{'include_usage':True}}
    if not settings.get('use_defaults',True):kw.update(temperature=settings['temperature'],top_p=settings['top_p'],max_tokens=settings.get('max_tokens',4096))
    reasoning=settings.get('reasoning','Default')
    if reasoning in {'Low','Medium','High'}:kw['reasoning_effort']=reasoning.lower()
    stream=OpenAI(api_key=api_key or 'not-required',base_url=settings['base_url']).chat.completions.create(**kw);finish=None
    try:
        for ev in stream:
            usage=getattr(ev,'usage',None)
            if usage:
                inp=getattr(usage,'prompt_tokens',None);out=getattr(usage,'completion_tokens',None);total=getattr(usage,'total_tokens',None)
                yield {'type':'usage','input_tokens':inp,'output_tokens':out,'total_tokens':total,'token_source':'provider','estimated':False,'finish_reason':finish}
            if ev.choices:
                if ev.choices[0].finish_reason:finish=ev.choices[0].finish_reason
                text=ev.choices[0].delta.content
                if text:yield {'type':'text','text':text}
    finally:
        close=getattr(stream,'close',None)
        if close:close()
    yield {'type':'done','finish_reason':finish}
