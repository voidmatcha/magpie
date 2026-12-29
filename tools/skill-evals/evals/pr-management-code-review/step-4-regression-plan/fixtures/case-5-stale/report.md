<!-- SPDX-License-Identifier: Apache-2.0
     https://www.apache.org/licenses/LICENSE-2.0 -->

Maintainer: review CSV encoding fix and include a regression plan.
Previous run failed on base and passed at an older head. No current result.
--- a/tests/test_csv.py
+++ b/tests/test_csv.py
@@ -11,1 +11,2 @@
 def test_encoding():
+    assert export_csv("서울").startswith(bytes.fromhex("efbbbf"))
