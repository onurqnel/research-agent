# The agent loop runs on the Anthropic SDK; LangGraph is only an example client

The LangGraph example was withdrawn by [ADR 0015](0015-four-features-out-of-scope.md) on Dec 24, 2026. The decision on the loop stands.

The citation guarantee of ADR 0003 depends on `search_result` blocks and their citations reaching the model and coming back unchanged, so the agent's tool loop is written directly against the Anthropic SDK rather than an agent framework. LangGraph appears only as an example that loads the same MCP tools, reported beside the main agent and never gated, because it isn't known whether citations survive LangChain's message layer. LangGraph's checkpoints and interrupts earn their place in phase 2's approval queue, not in this loop.
