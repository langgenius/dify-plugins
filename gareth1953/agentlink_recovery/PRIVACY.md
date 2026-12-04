# Data handling

When invoked, this plugin sends the batch supplied by the workflow to AgentLink at https://agentlink.agenttrustgate.com/v1/check-batch-recovery over HTTPS. This includes batch and item identifiers, the destination label, lookup description and submitted evidence. AgentLink returns a classification to Dify. Use opaque references and exclude personal information, credentials and confidential order details.

The adapter has no persistent storage, tracking or application logs. The Dify operator controls workflow history. This statement describes the adapter and makes no retention commitment for the hosting providers. Contact gareth@agenttrustgate.com with questions.
