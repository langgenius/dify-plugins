# MultiMind Orchestrator

**MultiMind Orchestrator** is a lightweight DAG (Directed Acyclic Graph) multi-agent execution tool for Dify. It allows you to define custom teams of specialized AI agents, connect them into directed workflows, and execute them sequentially in topological order—automatically passing parent outputs as context to downstream agents.

## Key Features

- **DAG Topological Execution:** Automatically resolves execution order using Kahn's algorithm and validates graphs against cycles or self-loops.
- **Context Chaining:** Aggregates outputs from all parent nodes and injects them into child agents as structured context.
- **OpenAI-Compatible Support:** Works with OpenAI, Groq, DeepSeek, OpenRouter, or any custom HTTPS OpenAI-compatible `/chat/completions` endpoint.
- **Step-by-Step Telemetry:** Returns both a formatted final summary and a detailed JSON execution trace with per-agent latency and status.

## Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `task` | `string` | Yes | The main question or task for the multi-agent pipeline. |
| `workflow_json` | `string` | Yes | A JSON string defining `nodes` and `edges`. |
| `api_key` | `secret-input` | Yes | API key for your chosen OpenAI-compatible LLM provider. |
| `base_url` | `string` | No | HTTPS base URL of the API (defaults to OpenAI API v1 endpoint). |

## Workflow JSON Format

Provide a JSON object with `nodes` (list of agents) and `edges` (list of `[source_id, target_id]` pairs):

```json
{
  "nodes": [
    {
      "id": "researcher",
      "name": "Research Analyst",
      "model": "gpt-4o-mini",
      "system_prompt": "Break down the user task into key facts, risks, and structured points.",
      "temperature": 0.5
    },
    {
      "id": "reviewer",
      "name": "Technical Reviewer",
      "model": "gpt-4o-mini",
      "system_prompt": "Critique the analyst notes, fix logical gaps, and improve clarity.",
      "temperature": 0.4
    },
    {
      "id": "editor",
      "name": "Final Editor",
      "model": "gpt-4o-mini",
      "system_prompt": "Synthesize all previous inputs into a clear, final answer for the user.",
      "temperature": 0.7
    }
  ],
  "edges": [
    ["researcher", "reviewer"],
    ["reviewer", "editor"]
  ]
}
```

## Output

The tool yields:
1. **Text Output:** Combined final answers from all terminal (leaf) nodes in the graph.
2. **JSON Output:** Full execution payload containing `task`, `final_answers`, and `steps` (`node_id`, `agent`, `status`, `duration`, `answer`).

## Author

- **GitHub:** [vmalychenko007-bit](https://github.com)
