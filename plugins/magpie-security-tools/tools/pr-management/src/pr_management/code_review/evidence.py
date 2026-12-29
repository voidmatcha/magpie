# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
"""Read one explicitly supplied review artifact. Never execute producer code."""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .diff import DiffFile


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def read(
    path: Path, repo: str, number: int, base: str, head: str, files: list[DiffFile], diff_raw: bytes
) -> dict[str, Any]:
    """Check a trusted producer's summary against the saved PR. Never load paths from the summary."""
    hold = {"status": "unverified", "advisory_only": True}
    try:
        if path.is_symlink() or not path.is_file():
            return hold
        with path.open("rb") as stream:
            raw = stream.read(16385)
        if len(raw) > 16384:
            return hold
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
        if not isinstance(obj, dict) or obj.get("schema") != "regression-evidence/v2":
            return hold
        scope = obj["scope"]
        if (
            not isinstance(scope, dict)
            or type(scope.get("pr")) is not int
            or scope != {"repo": repo, "pr": number, "base": base, "head": head}
            or base == head
            or not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (base, head))
        ):
            return {**hold, "reason": "revision_mismatch"}
        if hashlib.sha256(diff_raw).hexdigest() != obj["diff_sha256"]:
            return {**hold, "reason": "diff_mismatch"}
        if obj.get("unique_target") is not True:
            return {**hold, "reason": "ambiguous_target"}
        line = obj["line"]
        matches = [item.text for f in files if f.path == obj["path"] for item in f.added if item.new == line]
        if (
            type(line) is not int
            or len(matches) != 1
            or not matches[0].strip()
            or hashlib.sha256(matches[0].encode()).hexdigest() != obj["line_sha256"]
        ):
            return {**hold, "reason": "target_mismatch"}
        tests = obj["test_sha256"]
        if (
            not isinstance(tests, list)
            or len(tests) != 2
            or tests[0] != tests[1]
            or not all(re.fullmatch("[0-9a-f]{64}", value) for value in (tests[0], obj["artifact_sha256"]))
        ):
            return hold
        if any(
            obj.get(key) is not True
            for key in ("complete", "same_input", "same_environment", "controls_passed")
        ):
            return hold
        runs = obj["runs"]
        if not isinstance(runs, list) or len(runs) < 2:
            return hold
        # A pair describes the nominated assertion, never suite exit codes.
        caught = {"check": ["assertion_failed", "assertion_passed"], "witness": ["fail", "pass"]}
        missed = {"check": ["assertion_passed", "assertion_passed"], "witness": ["fail", "pass"]}
        if all(run == caught for run in runs):
            status = "caught"
        elif all(run == missed for run in runs):
            status = "false_green"
        else:
            return {**hold, "reason": "inconclusive_runs"}
        if set(obj) != {
            "schema",
            "scope",
            "path",
            "line",
            "diff_sha256",
            "unique_target",
            "line_sha256",
            "test_sha256",
            "artifact_sha256",
            "complete",
            "same_input",
            "same_environment",
            "controls_passed",
            "runs",
        }:
            return hold
        return {
            "status": status,
            "advisory_only": True,
            "scope": scope,
            "path_untrusted": obj["path"],
            "line": line,
            "test_sha256": tests[0],
            "artifact_sha256": obj["artifact_sha256"],
        }
    except OSError, ValueError, KeyError, TypeError, RecursionError:
        return hold
