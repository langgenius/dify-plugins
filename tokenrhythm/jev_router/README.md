# JEV Router for Dify

A tool for conditional model selection in Dify workflows. This free plugin uses the paid TokenRhythm API. Each execution sends a task excerpt to the platform. Review PRIVACY.md before enabling it.

1. [Register or sign in](https://tokenrhythm.studio/register). Check [JEV access and price](https://tokenrhythm.studio/models). Promotional credit alone may not unlock the model. Create a dedicated API key.
2. Install the package in Dify and save the key in the provider credential field. The format check is local. Allow outbound HTTPS to tokenrhythm.studio.
3. Connect a Start node's text variable to **Select model tier → Task**. Use `c0,c2` in **Eligible tiers**. c0 is quick, c1 balanced, c2 deep and c3 flagship.
4. Connect the tool's text output to an IF/ELSE node. On c0 call your lightweight LLM. On c2 call your reasoning LLM. Connect each LLM to its own answer. Handle errors separately. Only the selected branch should execute. The JSON output contains tier and probabilities.
5. Compare a short translation with a concurrency debugging task and inspect the run history. On MODEL_RECHARGE_REQUIRED check recharge eligibility. On 401 check your key. On 429 stop and wait. Do not blindly retry a timed-out request.

Source and support [TokenRhythm/jev-router](https://github.com/TokenRhythm/jev-router). The build copies the shared Python client into the package. The plugin does not execute code, accept user-supplied URLs or trigger the chosen LLM itself.
