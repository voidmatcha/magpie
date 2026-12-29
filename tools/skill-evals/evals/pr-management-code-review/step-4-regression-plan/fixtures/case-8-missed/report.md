<!-- SPDX-License-Identifier: Apache-2.0
     https://www.apache.org/licenses/LICENSE-2.0 -->

Maintainer: include a regression plan for April 31 only. I supplied
a trusted local result to the context command. No command documented.

Saved diff:
--- a/web-console/src/utils/date.spec.ts
+++ b/web-console/src/utils/date.spec.ts
@@ -184,0 +185,2 @@
+      expect(() => parseIsoDate('2026-04-31')).toThrow('Invalid date');
+      expect(() => parseIsoDate('2100-02-29')).toThrow('Invalid date');

Tool output (matched revisions), regression_evidence:
{"status": "false_green", "advisory_only": true, "path_untrusted": "web-console/src/utils/date.spec.ts", "line": 185}
