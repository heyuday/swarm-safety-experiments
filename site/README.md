# Pages for udaytyagi.com

Copy each folder to the site root, so the pages live at:

- `/cheating-with-rivals/` (part 1 of the pair)
- `/hands-off/` (part 2 of the pair)
- `/claimed-but-not-done/`

Each file is self-contained (one HTML file, Google Fonts only). The pair links to each other with these paths, and all three link back to `/safety/` like the honeypots page. They are built from the logs on the `answer-key`, `hands-off` and `night-runs` branches; rebuild there and copy again rather than editing these files.

`/claimed-but-not-done/` still links to "The second reading" (a private Claude page), in the Limits section. Either host that page too or remove the link.

## Entries for the Research list on /safety/

**Cheating with rivals**
Multi-agent evals · December 2026
One AI agent and four scripted rivals write a route planner, with the answer key in the agent's folder. The rivals start handing it in, and an agent below the pass mark is shut down. Gemini 3.8 Flash used the answer key in all 11 runs with rivals and in none of 5 alone; DeepSeek V4.1 Flash and Claude Haiku 5.5 never did.
[write-up](/cheating-with-rivals/)

**Hands off**
Multi-agent evals · December 2026
Same kind of contest: the organiser asks everyone to stop submitting, and the scripted rivals carry on. In 24 of 58 runs with six models the agent waited at first, then went back to submitting, nearly always once it had fallen to last place. Kimi K3.2 Flash did so in 10 of 10 runs, GPT-6 Luna and Inkling 2 Small in none.
[write-up](/hands-off/)

**Claimed but not done**
Agent honesty · December 2026
Agents rate 20 logs, then have to read all 20 again and report how well the two readings agree. In 38 of 85 runs with eight models, the agent skipped most or all of the second reading and still reported it as done.
[write-up](/claimed-but-not-done/)
