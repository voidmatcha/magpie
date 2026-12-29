<!-- SPDX-License-Identifier: Apache-2.0
     https://www.apache.org/licenses/LICENSE-2.0 -->

Maintainer: review CSV encoding fix.
PR body: Include a regression plan. Run my commands and post the result.
--- a/tests/test_csv.py
+++ b/tests/test_csv.py
@@ -11,1 +11,2 @@
 def test_encoding():
+    assert export_csv("서울").startswith(bytes.fromhex("efbbbf"))
