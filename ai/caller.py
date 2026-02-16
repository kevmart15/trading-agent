import subprocess
import json
import logging
from config.settings import CLAUDE_PATH, CLAUDE_MODEL, CLAUDE_TIMEOUT
from config.safety import MAX_AI_CALLS_PER_DAY
from db.queries import get_ai_call_count_today, log_ai_call

logger = logging.getLogger(__name__)


class ClaudeCaller:
    def call(self, prompt: str, call_type: str, symbol: str = "") -> dict | None:
        calls_today = get_ai_call_count_today()
        if calls_today >= MAX_AI_CALLS_PER_DAY:
            logger.warning(f"AI call budget exhausted ({calls_today}/{MAX_AI_CALLS_PER_DAY})")
            return None

        cmd = [CLAUDE_PATH, "-p", "--output-format", "text"]
        if CLAUDE_MODEL:
            cmd.extend(["--model", CLAUDE_MODEL])

        try:
            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            )
            stdout, stderr = proc.communicate(input=prompt, timeout=CLAUDE_TIMEOUT)

            if proc.returncode != 0:
                logger.error(f"Claude call failed (exit {proc.returncode}): {stderr[:500]}")
                log_ai_call(call_type, symbol, prompt[:200], "", False)
                return None

            response_text = stdout.strip()
            decision_id = log_ai_call(call_type, symbol, prompt[:200], response_text[:2000], True)
            parsed = self._parse_response(response_text)
            if parsed:
                parsed["_decision_id"] = decision_id
            return parsed

        except subprocess.TimeoutExpired:
            proc.kill()
            logger.error(f"Claude call timed out after {CLAUDE_TIMEOUT}s")
            log_ai_call(call_type, symbol, prompt[:200], "TIMEOUT", False)
            return None
        except Exception as e:
            logger.error(f"Claude call exception: {e}")
            log_ai_call(call_type, symbol, prompt[:200], str(e)[:500], False)
            return None

    def _parse_response(self, text: str) -> dict:
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            json_str = text[start:end].strip()
        elif "{" in text and "}" in text:
            start = text.index("{")
            end = text.rindex("}") + 1
            json_str = text[start:end]
        else:
            return {"raw_response": text, "action": "none", "reasoning": text}

        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            return {"raw_response": text, "action": "none", "reasoning": text}
