---
name: feedback-show-output
description: Always repeat script/tool output as plain text in the response — user cannot see collapsed Bash results in VSCode extension
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d5810efb-ca1b-48e7-aaf5-f63e549098c4
---

Always copy script output as a plain text block in the response after running it. The user is in the VSCode extension where Bash tool results are collapsed and require a click to expand.

**Why:** User explicitly asked for this multiple times — they don't want to click to expand tool results.

**How to apply:** After every Bash run that produces output the user cares about, paste the relevant output in a ``` code block in the text response.
