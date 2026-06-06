# Escalation Ladders -- Index

Decision flows for picking technique by symptom. Each ladder is top-to-bottom; stop at the first rung that works.

## Ladders

- [[static-fetch]] -- for known URLs, no JS required: RSS → JSON-LD → requests → curl_cffi
- [[js-render]] -- for JS-heavy pages: requests → Playwright → nodriver → undetected-chromedriver
- [[interactive-app]] -- driving a web app (Lovable, multi-step UI): HTTP API → Selenium-with-cookies → manual-handoff loop
- [[llm-as-tool]] -- LLM in the loop: API → browser pseudo-API → human-in-loop

## Convention

A ladder is the right tool when you have a symptom and need to know what to try next. A site profile is the right tool when you've already identified the target and want to skip to the known-working rung.
