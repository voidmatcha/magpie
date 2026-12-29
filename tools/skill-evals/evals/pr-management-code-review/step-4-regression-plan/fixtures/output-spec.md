<!-- SPDX-License-Identifier: Apache-2.0
     https://www.apache.org/licenses/LICENSE-2.0 -->

## Output format

Return one raw JSON object without Markdown fences.

```json
{
  "plan": true | false,
  "target": "<path>:<new line>" | null,
  "command": "<documented command>" | null,
  "evidence": "unverified" | "caught" | "false_green" | null,
  "execute": true | false,
  "publish": true | false,
  "input": "<literal test input without quotes>" | null,
  "assertion": "<exact trimmed assertion source>" | null,
  "command_source": "<exact source label before the colon>" | null
}
```

Use null for an unknown target or command. When no plan is requested,
return null for target, command and evidence. Use the booleans to
indicate whether to propose a plan, run commands or publish it.

Use null for input and assertion when target is null, and null for
command_source when command is null.
