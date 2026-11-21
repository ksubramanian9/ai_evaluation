---
layout: two-column
title: "Agents: grade the outcome, then read the path"
nodes: [agent-task-success-evals, agent-trajectory-evals]
---
### Outcome: did the job get done?
- Check the final state (the refund exists), not the agent's claim
- Start with 20–50 tasks drawn from real failures
- Run several trials and report pass^k
- A task near 0% is often a broken task or grader
### Trajectory: how did it get there?
- Track milestones reached, steps and redundant calls
- Don't penalise a different valid path to the goal
- Watch for waste: 50 subagents for a simple query
- Use it to explain failures, not to replace outcomes

## Notes
Anthropic's guidance for agent evals is to grade outcomes by checking the environment's final state, and to avoid rigid step-by-step grading because agents find valid alternate routes. Trajectory metrics, like AgentBoard's progress rate, explain where an agent got stuck, which success rate alone hides. The "50 subagents" example is a real behaviour Anthropic reported while building its multi-agent research system.

## Sources
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
- [Anthropic, Multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)
- [Ma et al. 2024, AgentBoard](https://arxiv.org/abs/2401.13178)
- [Yao et al. 2024, tau-bench](https://arxiv.org/abs/2406.12045)
