# AgentLink Batch Recovery

Use this tool after a batch times out. It sends the supplied batch to AgentLink and returns three lists of record IDs. Skip records reported as applied, consider retrying records with final evidence of no write, and investigate records whose outcomes remain uncertain. The caller decides whether to act.

Install the package in Dify, add **AgentLink Batch Recovery** to a workflow, and paste a JSON object into **Batch evidence (JSON)**. Start with the [fictional example](https://agentlink.agenttrustgate.com/recovery-example-request.json). Its expected results are record-a to skip, record-b to retry and record-c to investigate.

The plugin requires HTTPS access to agentlink.agenttrustgate.com. The public recovery check requires no API key. See the [AgentLink task guide](https://agentlink.agenttrustgate.com/task-guide.json).

Contact: gareth@agenttrustgate.com. The adapter source accompanies the package in the Dify submission.

[Public adapter source](https://github.com/Tempest1953/dify-plugins/tree/main/gareth1953/agentlink_recovery).
