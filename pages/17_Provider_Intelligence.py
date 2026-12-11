from navigation import render_sidebar
import json, keyring, streamlit as st
from providers import PROVIDER_PRESETS, discover_models
from provider_intelligence import (
    cache_capabilities, check_provider_health, health_history, health_summaries,
    infer_capabilities, list_capabilities, list_routing_decisions,
    rank_candidates, record_routing_decision,
)
from reliability import migrate
from storage import init_db, load_config
from token_adapters import token_count

st.set_page_config(page_title="Provider Intelligence | PeaBox", page_icon="🧭", layout="wide")
init_db(); migrate()
render_sidebar("Provider Intelligence")
st.title("Provider Intelligence")
st.caption("Capability discovery, recorded health history and explainable Auto-routing. Inference is heuristic unless a provider reports capabilities directly — source and confidence are shown for every model.")

config = load_config()
enabled = [p for p in PROVIDER_PRESETS if config.get("providers", {}).get(p, {}).get("enabled", True)]
tab_caps, tab_health, tab_route, tab_tok = st.tabs(["Capabilities", "Health history", "Auto-routing", "Tokenizer probe"])

with tab_caps:
    provider = st.selectbox("Provider", enabled) if enabled else None
    if provider and st.button("Discover models & cache capabilities", type="primary"):
        cfg = config.get("providers", {}).get(provider, {})
        if provider != "SSH Ollama":
            cfg.setdefault("base_url", PROVIDER_PRESETS[provider].get("base_url", ""))
        try:
            with st.spinner("Discovering models..."):
                models = discover_models(provider, cfg, keyring.get_password("PeaBoxStreamlitLLM", provider) or "")
            records = [infer_capabilities(provider, m.id, m) for m in models]
            cache_capabilities(records)
            st.success(f"Cached capabilities for {len(records)} model(s) from {provider}.")
        except Exception as exc:
            st.error(f"Discovery failed: {exc}")
    cached = list_capabilities(provider) if provider else []
    if cached:
        st.dataframe(
            [{k: v for k, v in r.items() if k not in ("id", "capabilities_json")} |
             {"capabilities": ", ".join(r["capabilities"])} for r in cached],
            use_container_width=True, hide_index=True)
    else:
        st.info("No cached capabilities yet. Discover models above, or chat with a provider first — Chat records health, this page records capabilities.")

with tab_health:
    summaries = health_summaries(enabled or None)
    for name, s in summaries.items():
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(name, s["last_status"])
        c2.metric("Success rate", f"{s['success_rate']:.0%}" if s["success_rate"] is not None else "—")
        c3.metric("Avg latency", f"{s['avg_latency_ms']:.0f} ms" if s["avg_latency_ms"] is not None else "—")
        c4.metric("Checks", s["checks"])
    if st.button("Run health checks now"):
        for name in enabled:
            cfg = config.get("providers", {}).get(name, {})
            if name != "SSH Ollama":
                cfg.setdefault("base_url", PROVIDER_PRESETS[name].get("base_url", ""))
            result = check_provider_health(name, cfg, keyring.get_password("PeaBoxStreamlitLLM", name) or "")
            (st.success if result["status"] == "healthy" else st.error)(
                f"{name}: {result['status']} · {result['latency_ms']:.0f} ms")
        st.rerun()
    history = health_history(limit=100)
    if history:
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.caption("No health observations recorded yet.")

with tab_route:
    needs = st.multiselect("Required capabilities", ["vision", "thinking", "tools", "structured"], default=["tools"])
    min_context = st.number_input("Minimum context window (tokens)", 0, 2000000, 32768, 4096)
    candidates = list_capabilities()
    if not candidates:
        st.info("Auto-routing needs cached capabilities. Use the Capabilities tab first.")
    elif st.button("Rank candidates", type="primary"):
        ranked, rejected = rank_candidates(candidates, needs=tuple(needs),
                                           health_by_provider=health_summaries(),
                                           min_context=int(min_context))
        st.session_state["v716_ranked"] = ranked
        if ranked:
            st.dataframe(
                [{"rank": i + 1, "provider": r["provider"], "model": r["model"], "score": r["score"],
                  "capabilities": ", ".join(r["capabilities"]), "context": r["context_window"],
                  "health %": f"{r['health_success_rate']:.0%}" if r["health_success_rate"] is not None else "—",
                  "components": json.dumps(r["score_components"])} for i, r in enumerate(ranked)],
                use_container_width=True, hide_index=True)
            best = ranked[0]
            st.success(f"Recommended: {best['provider']} · {best['model']} (score {best['score']})")
            if st.button("Use recommended provider in Chat"):
                record_routing_decision("provider-intelligence-page", needs, ranked, best)
                st.session_state["recommended_provider"] = best["provider"]
                st.session_state["recommended_model"] = best["model"]
                st.toast("Chat will default to the recommended provider.")
                st.page_link("app.py", label="Open Chat", icon="💬")
        else:
            st.warning("No candidate meets all hard requirements — see rejections below.")
        for r in rejected:
            st.caption(f"Rejected {r['provider']} · {r['model']}: {'; '.join(r['rejection_reasons'])}")
    decisions = list_routing_decisions(5)
    if decisions:
        st.subheader("Recent routing decisions")
        st.dataframe(decisions, use_container_width=True, hide_index=True)

with tab_tok:
    st.caption("Exact/offline counts use tiktoken when it knows the model; otherwise the character estimate is reported honestly as an estimate.")
    sample = st.text_area("Sample text", "Hello PeaBox — count my tokens exactly if you can.", height=120)
    tok_provider = st.selectbox("Provider (for the probe)", enabled) if enabled else None
    tok_model = st.text_input("Model", config.get("providers", {}).get(tok_provider or "", {}).get("default_model", "gpt-4o"))
    if st.button("Count tokens"):
        result = token_count(sample, tok_provider or "", tok_model)
        st.json(result)
        if result["method"] == "character-estimate":
            st.caption("Install tiktoken (pip install tiktoken) for exact counts on OpenAI/o-series models, or use Ollama /api/tokenize via count_tokens_exact for Direct Ollama.")
