"""Week 1: simulated autonomous IT incident responder."""
import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).with_name(".env"))

METRICS = {
    "payment-server-01": {"cpu": "98%", "memory": "40%", "status": "Warning"},
    "db-node-02": {"cpu": "12%", "memory": "60%", "status": "Healthy"},
    "auth-service-03": {"cpu": "45%", "memory": "95%", "status": "Critical"},
    "search-index-09": {"cpu": "10%", "memory": "15%", "status": "Error"},
    "frontend-node-04": {"cpu": "25%", "memory": "30%", "status": "Healthy"},
}
LOGS = {
    "payment-server-01": [
        "[INFO] Request received /pay/v1", "[WARN] CPU threshold exceeded 90%",
        "[WARN] Thread pool exhaustion",
        "[CRITICAL] Process hung, not accepting new connections",
        "[ERROR] Timeout waiting for thread",
    ],
    "db-node-02": [
        "[INFO] Backup started", "[INFO] Backup completed successfully",
        "[INFO] User query executed in 12ms", "[INFO] Health check: OK",
        "[INFO] Replication sync active",
    ],
    "auth-service-03": [
        "[INFO] Token validated user_882", "[WARN] Garbage collection taking too long (>5s)",
        "[ERROR] java.lang.OutOfMemoryError: Java heap space",
        "[CRITICAL] Application crashing due to memory leak", "[INFO] Restarting context...",
    ],
    "search-index-09": [
        "[INFO] Indexing started", "[ERROR] Connection refused: elastic-cluster-main:9200",
        "[ERROR] Failed to write document ID 4432",
        "[CRITICAL] Dependency Unreachable: Search Engine is down", "[ERROR] Retrying in 30s...",
    ],
    "frontend-node-04": [
        "[INFO] GET /home 200 OK", "[INFO] GET /assets/logo.png 200 OK",
        "[INFO] GET /login 200 OK", "[INFO] GET /api/v1/status 200 OK",
        "[INFO] Health check passed",
    ],
}

def get_server_health(server_id: str) -> str:
    print(f"-> TOOL: Checking health for {server_id}...")
    return json.dumps(METRICS.get(server_id, {"error": "Server not found. Check the ID."}))

def fetch_recent_logs(server_id: str, lines: int = 5) -> str:
    print(f"-> TOOL: Fetching last {lines} log lines for {server_id}...")
    return json.dumps({"logs": LOGS.get(server_id, ["[INFO] System stable", "[INFO] Heartbeat signal received"])[:lines]})

def restart_service(server_id: str) -> str:
    print(f"-> TOOL: Restarting service for {server_id}...")
    return json.dumps({"status": "success", "message": "Server restarted successfully"})

def escalate_to_engineer(summary: str) -> str:
    print(f"-> TOOL: Escalating to human for {summary}...")
    return json.dumps({"status": "success", "message": "Ticket created successfully"})

AVAILABLE_FUNCTIONS = {
    "get_server_health": get_server_health,
    "fetch_recent_logs": fetch_recent_logs,
    "restart_service": restart_service,
    "escalate_to_engineer": escalate_to_engineer,
}

def schema(name, description, properties, required):
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties, "required": required}}}

server = {"type": "string", "description": "The ID of the server."}
tools_schema = [
    schema("get_server_health", "Checks current CPU and memory usage.", {"server_id": server}, ["server_id"]),
    schema("fetch_recent_logs", "Retrieves recent log entries to diagnose errors.",
           {"server_id": server, "lines": {"type": "integer", "description": "Number of log lines"}}, ["server_id"]),
    schema("restart_service", "Restarts the service when CPU or memory is >90%.", {"server_id": server}, ["server_id"]),
    schema("escalate_to_engineer", "Escalates when automated fixes fail or the error is unknown.",
           {"summary": {"type": "string", "description": "A brief summary of the issue."}}, ["summary"]),
]

def run_it_agent(user_issue: str):
    api_key = os.getenv("OPENROUTER_APIKEY")
    if not api_key or api_key == "YOUR_OPENROUTER_API_KEY":
        raise SystemExit("Set OPENROUTER_APIKEY in .env before running.")
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    print(f"\n--- New Incident: {user_issue} ---")
    messages = [
        {"role": "system", "content": "You are a Level 1 IT Responder. Investigate server issues using health and logs. "
         "If CPU or Memory is > 90%, restart the service. If logs show critical dependency errors "
         "(like connection refused) that a restart won't fix, escalate to an engineer. All actions are simulated."},
        {"role": "user", "content": user_issue},
    ]
    for _ in range(10):
        print("\n[AI Thinking...]")
        response = client.chat.completions.create(
            model=os.getenv("OPENROUTER_MODEL", "openai/gpt-6-luna"),
            messages=messages, tools=tools_schema, tool_choice="auto")
        msg = response.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            print(f"\n[FINAL RESPONSE]: {msg.content}")
            return msg.content
        for call in msg.tool_calls:
            name = call.function.name
            try:
                output = AVAILABLE_FUNCTIONS[name](**json.loads(call.function.arguments))
            except (KeyError, TypeError, ValueError) as exc:
                output = json.dumps({"error": str(exc)})
            messages.append({"role": "tool", "tool_call_id": call.id, "name": name, "content": output})
    print("Agent stopped after 10 iterations without a final response.")

SCENARIOS = [
    "The payment-server-01 is extremely slow and timing out.",
    "Something is wrong with db-node-02",
    "Users are reporting login failures on auth-service-03.",
    "Search isn't working. Can you check search-index-09?",
    "Check frontend-node-04 just to be safe.",
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulated autonomous IT support agent")
    parser.add_argument("issue", nargs="?", help="Single incident; omit to run all five scenarios")
    args = parser.parse_args()
    for issue in ([args.issue] if args.issue else SCENARIOS):
        run_it_agent(issue)
