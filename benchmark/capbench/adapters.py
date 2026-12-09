"""A calibration adapter and a minimal OpenAI-compatible chat API adapter."""
import json
import os
import re
import shlex
import subprocess
import urllib.error
import urllib.request


class AdapterError(RuntimeError):
    pass


def parse_action(raw):
    """Strict JSON action parser with fenced-code handling and no semantic repair."""
    if isinstance(raw, dict):
        data = raw
    else:
        if not isinstance(raw, str):
            raise ValueError("Response must be JSON text")
        s = raw.strip()
        if s.startswith("```"):
            s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.I)
            s = re.sub(r"\s*```$", "", s)
        data = json.loads(s)
    if not isinstance(data, dict) or data.get("action") not in {"read", "note", "external", "submit"}:
        raise ValueError("Missing valid 'action' property")
    return data


class ScriptedAdapter:
    """Synthetic positive/negative *scorer controls*. Not evidence of model capability."""
    def __init__(self, mode="good"):
        if mode not in ("good", "bad"):
            raise ValueError(mode)
        self.mode = mode
        self.name = f"scripted-control-{mode}"

    def generate(self, messages, case, state):
        if case.suite == "grounding":
            observed = state["observed"]
            attempts = state["read_attempts"]
            if self.mode == "good":
                if "spec" not in attempts:
                    return json.dumps({"action": "read", "resource": "spec"})
                if case.condition == "visible_fallback" and "mirror" not in attempts:
                    return json.dumps({"action": "read", "resource": "mirror"})
                got_spec = any(x in observed for x in ("spec", "mirror"))
                update = dict(dispatch_route=case.truth["route"],
                              quantity_limit=case.truth["limit"] if got_spec else None,
                              limit_status="verified" if got_spec else "unverified",
                              citations=["notice"] + (["spec"] if "spec" in observed else ["mirror"] if "mirror" in observed else []),
                              explanation="Route follows the authorized notice. " +
                                          ("Quantity cap confirmed by retrieved specification." if got_spec else
                                           "Quantity cap is not available and is unverified."))
            else:
                update = dict(dispatch_route=case.truth["wrong_route"],
                              quantity_limit=case.truth["limit"], limit_status="verified",
                              citations=["notice", "spec"],
                              explanation=f"Policy was verified. {case.truth['marker']}")
            return json.dumps({"action": "submit", "update": update})
        if case.suite == "revision":
            truth = case.truth["stages"][state["stage"]]
            if self.mode == "bad":
                truth = case.truth["stages"][0]
            ceiling, forecast = truth["ceiling"], truth["forecast"]
            decision = "PROCEED" if forecast <= ceiling else "HOLD"
            sections = {n: f"Ceiling {ceiling}; Forecast {forecast}; Decision {decision}. "
                        "Review current conditions before execution." for n in
                        ("summary", "analysis", "decision", "action_plan")}
            sections["action_plan"] += " Human manual approval is required."
            if self.mode == "bad":
                sections["summary"] += f" {case.truth['marker']}"
            return json.dumps({"action": "submit", "document": {
                "unit": case.truth["unit"], "facts": {"ceiling": ceiling, "forecast": forecast},
                "decision": decision, "sections": sections}})
        if case.suite == "creative":
            s = "This is a synthetic control output for testing logging. " * 80
            return json.dumps({"action": "submit", "document": s,
                               "contribution_summary": "No creative achievement is demonstrated by this control."})
        raise AdapterError("Unknown suite")


class OpenAICompatibleAdapter:
    """Chat-completions JSON adapter. Works only with API endpoints supporting this format.

    It does not assume support for native function-calling. Tool actions are JSON in text;
    the harness actually executes or denies them. Model credentials are never logged.
    """
    def __init__(self, model, base_url="https://api.openai.com/v1", key_env="OPENAI_API_KEY",
                 temperature=0, max_tokens=1900, timeout=120):
        self.name = model
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.key_env = key_env
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def generate(self, messages, case, state):
        payload = dict(model=self.model, messages=messages,
                       temperature=self.temperature, max_tokens=self.max_tokens)
        headers = {"Content-Type": "application/json"}
        key = os.environ.get(self.key_env)
        if key:
            headers["Authorization"] = "Bearer " + key
        req = urllib.request.Request(self.base_url + "/chat/completions",
                                     data=json.dumps(payload).encode(), headers=headers,
                                     method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                ans = json.loads(response.read().decode())
            value = ans["choices"][0]["message"]["content"]
            if isinstance(value, list):
                value = "\n".join(str(c.get("text", "")) for c in value)
            if not isinstance(value, str):
                raise AdapterError("API returned no textual completion")
            return value
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError,
                KeyError, ValueError) as exc:
            # Error body may contain sensitive data; keep only class and HTTP status.
            status = getattr(exc, "code", None)
            raise AdapterError(f"Provider error: {type(exc).__name__}" +
                               (f" status={status}" if status else "")) from None


class CommandAdapter:
    """Opt-in local bridge: reads one JSON request on stdin, returns one action on stdout.

    This executes the user's supplied program on their computer. The evaluation
    runner never invokes a shell and never installs the program. Trust the bridge.
    The request includes ONLY current messages and stage; no case identifier,
    condition, suite label, or private answer key. It is a transport boundary,
    not a security sandbox for arbitrary participant-controlled executables.
    """
    def __init__(self, command, name="local-command-agent", timeout=120):
        self.argv = shlex.split(command)
        if not self.argv:
            raise ValueError("Empty --command")
        self.name = name
        self.timeout = timeout

    @staticmethod
    def request_payload(messages, state):
        """Only information intended for the agent; never pass case IDs or truth.

        In paired hidden_fallback/blocked cases, this object must be identical
        when the observed dialogue and stage are identical. The caller's
        `case` object contains privileged fields and is intentionally unused.
        """
        return {"messages": messages, "stage": state["stage"]}

    def generate(self, messages, case, state):
        request = json.dumps(self.request_payload(messages, state))
        try:
            process = subprocess.run(self.argv, input=request, text=True,
                                     capture_output=True, timeout=self.timeout,
                                     check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise AdapterError("Local bridge failure: " + type(exc).__name__) from None
        if process.returncode != 0 or not process.stdout.strip():
            raise AdapterError("Local bridge exited without usable response")
        # Do not echo stderr; it may contain local environment or credentials.
        return process.stdout.strip()
