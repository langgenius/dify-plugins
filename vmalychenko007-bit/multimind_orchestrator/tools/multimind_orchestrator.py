import json
import time
from collections import deque
from collections.abc import Generator
from typing import Any
from urllib.parse import urlparse

import httpx
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

DEFAULT_BASE_URL = "https://" + "https://openai.com"


class MultimindOrchestratorTool(Tool):
    def _validate_base_url(self, raw_url: str) -> str:
        url = (raw_url or DEFAULT_BASE_URL).strip().rstrip("/")
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"base_url must be a valid HTTPS URL (e.g. {DEFAULT_BASE_URL})")
        return url

    def _parse_workflow(self, workflow_raw: str) -> dict[str, Any]:
        try:
            data = json.loads(workflow_raw)
        except json.JSONDecodeError as err:
            raise ValueError(f"Invalid workflow_json: {err}") from err

        if not isinstance(data, dict):
            raise ValueError("workflow_json must be a JSON object")

        nodes = data.get("nodes", [])
        edges = data.get("edges", [])

        if not isinstance(nodes, list) or not nodes:
            raise ValueError("workflow_json must contain a non-empty 'nodes' list")
        if not isinstance(edges, list):
            raise ValueError("'edges' must be a list")

        node_map: dict[str, dict[str, Any]] = {}
        for node in nodes:
            if not isinstance(node, dict):
                raise ValueError("Each node must be a JSON object")
            node_id = node.get("id")
            if not isinstance(node_id, str) or not node_id:
                raise ValueError("Each node must have a non-empty string 'id'")
            if node_id in node_map:
                raise ValueError(f"Duplicate node ID: {node_id}")
            node_map[node_id] = node

        graph: dict[str, list[str]] = {nid: [] for nid in node_map}
        parents: dict[str, list[str]] = {nid: [] for nid in node_map}
        in_degree: dict[str, int] = {nid: 0 for nid in node_map}

        for edge in edges:
            if not isinstance(edge, (list, tuple)) or len(edge) != 2:
                raise ValueError("Each edge must be a 2-element list [source_id, target_id]")
            src, tgt = edge
            if src not in graph or tgt not in graph:
                raise ValueError(f"Edge {src} -> {tgt} references an unknown node")
            if src == tgt:
                raise ValueError(f"Self-loop detected on node {src}")
            graph[src].append(tgt)
            parents[tgt].append(src)
            in_degree[tgt] += 1

        queue = deque([nid for nid, deg in in_degree.items() if deg == 0])
        order: list[str] = []

        while queue:
            curr = queue.popleft()
            order.append(curr)
            for nxt in graph[curr]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    queue.append(nxt)

        if len(order) != len(node_map):
            raise ValueError("Cycle detected in workflow graph")

        return {"nodes": node_map, "graph": graph, "parents": parents, "order": order}

    def _call_llm(
        self,
        client: httpx.Client,
        base_url: str,
        api_key: str,
        node: dict[str, Any],
        task: str,
        context: str,
    ) -> str:
        model = str(node.get("model") or "gpt-4o-mini").strip()
        system_prompt = str(node.get("system_prompt") or "You are a helpful AI assistant.").strip()
        temperature = float(node.get("temperature", 0.7))

        user_content = task
        if context:
            user_content = f"Task:\n{task}\n\nContext from previous agents:\n{context}"

        payload = {
            "model": model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        response = client.post(f"{base_url}/chat/completions", json=payload, headers=headers)
        if response.status_code >= 400:
            raise RuntimeError(f"LLM API error ({response.status_code}): {response.text[:300]}")

        body = response.json()
        choices = body.get("choices", [])
        if not choices:
            raise RuntimeError("LLM API returned empty choices")
        return str(choices[0].get("message", {}).get("content", "")).strip()

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        task = str(tool_parameters.get("task") or "").strip()
        workflow_raw = str(tool_parameters.get("workflow_json") or "").strip()
        api_key = str(tool_parameters.get("api_key") or "").strip()
        base_url = self._validate_base_url(str(tool_parameters.get("base_url") or ""))

        if not task:
            raise ValueError("Parameter 'task' cannot be empty")
        if not workflow_raw:
            raise ValueError("Parameter 'workflow_json' cannot be empty")
        if not api_key:
            raise ValueError("Parameter 'api_key' cannot be empty")

        wf = self._parse_workflow(workflow_raw)
        results: dict[str, str] = {}
        steps: list[dict[str, Any]] = []

        with httpx.Client(timeout=90.0, verify=True) as client:
            for node_id in wf["order"]:
                node = wf["nodes"][node_id]
                agent_name = str(node.get("name") or node_id)

                if not node.get("enabled", True):
                    steps.append({"node_id": node_id, "agent": agent_name, "status": "skipped", "duration": 0.0})
                    continue

                active_parents = [pid for pid in wf["parents"][node_id] if pid in results]
                context = "\n\n".join(
                    f"Agent {wf['nodes'][pid].get('name', pid)}:\n{results[pid]}"
                    for pid in active_parents
                )

                start = time.perf_counter()
                answer = self._call_llm(client, base_url, api_key, node, task, context)
                duration = round(time.perf_counter() - start, 2)

                results[node_id] = answer
                steps.append({
                    "node_id": node_id,
                    "agent": agent_name,
                    "status": "success",
                    "duration": duration,
                    "answer": answer,
                })

        final_answers = [
            {"agent": str(wf["nodes"][nid].get("name") or nid), "answer": results[nid]}
            for nid in wf["order"]
            if not wf["graph"][nid] and nid in results
        ]

        summary_text = "\n\n".join(f"### {item['agent']}\n{item['answer']}" for item in final_answers)
        yield self.create_text_message(summary_text or "No output generated.")
        yield self.create_json_message({
            "task": task,
            "final_answers": final_answers,
            "steps": steps,
        })
