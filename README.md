# Autonomous IT Support Agent — Week 1

Educational incident response agent adapted from the Colab assignment. It uses the OpenAI SDK with OpenRouter and structured tool calls to investigate simulated incidents.

## Setup (macOS)
Extract into ~/Coding/ik-agents/week1 and run:

```bash
cd ~/Coding/ik-agents/week1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
chmod 600 .env
```

Replace the placeholder in .env with your course OpenRouter API key (OPENROUTER_APIKEY in Colab Secrets). Keep credentials private; .gitignore excludes .env. The default model is the original notebook model; select another tool-capable OpenRouter model if unavailable.

## Running
Run all five scenarios:
```bash
python automonomous_it_support_agent.py
```
Run one:
```bash
python automonomous_it_support_agent.py "Search isn't working. Can you check search-index-09?"
```

## Architecture
The system prompt describes the incident response policy. The model receives tool descriptions and JSON parameter schemas, chooses tool calls, and returns those requests to the Python execution loop. AVAILABLE_FUNCTIONS maps names to local functions. Arguments are decoded from JSON and the result is appended to messages with its matching tool_call_id. The model then uses the new evidence to select additional tools or produce a final report. A ten-iteration limit prevents unbounded execution.

| Tool | Arguments | Purpose |
|---|---|---|
| get_server_health | server_id | Simulated CPU, memory and status |
| fetch_recent_logs | server_id, lines (default 5) | Simulated log records |
| restart_service | server_id | Simulated restart |
| escalate_to_engineer | summary | Simulated ticket creation |

## Test scenarios
| Server | CPU | Memory | Evidence | Expected action |
|---|---:|---:|---|---|
| payment-server-01 | 98% | 40% | Hung process, timeouts | Restart |
| db-node-02 | 12% | 60% | Successful queries and backups | No action |
| auth-service-03 | 45% | 95% | Java heap exhaustion | Restart |
| search-index-09 | 10% | 15% | Dependency connection refused | Escalate |
| frontend-node-04 | 25% | 30% | Successful HTTP requests | No action |

The threshold is strictly greater than 90% CPU or memory. Critical dependencies should be escalated. Results may vary with model behavior.

## Troubleshooting
- Missing key: replace placeholder in .env beside the script.
- Missing packages: activate .venv and install requirements.txt.
- Authentication error: check API key and account permissions.
- Model error: set OPENROUTER_MODEL to an accessible tool-capable model.
- Rate limit: check account quota; API calls may incur charges.
- Iteration limit: inspect the trace for repeated calls.

## Limitations and next steps
All tools are simulated; no real infrastructure is changed and no engineer receives a ticket. The restart does not change fixture metrics. The logs function preserves the original fixture slicing and unknown-server fallback. The prompt is advisory rather than a deterministic policy engine. Production use would require strict validation, authorization, human approval for disruptive actions, idempotency, durable audit logs, timeouts, post-action health checks, and treating logs as untrusted input.

This rebuilt version retains the original five fixture scenarios and tool behavior, with a compact schema helper and handling for invalid tool calls. Syntax checked; live API calls were not tested because the protected Colab key was unavailable.
