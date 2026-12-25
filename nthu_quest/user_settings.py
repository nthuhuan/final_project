"""Persistent local user settings (volume, sidestep sound and optional OpenAI API config)."""
from .strings import tr
from dataclasses import dataclass
import json
import os
from pathlib import Path
import tempfile

USER_SETTINGS_PATH = Path(__file__).resolve().parents[1] / "user-settings.json"
DEFAULT_BGM_VOLUME_PERCENT = 80
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_BGM_REFERENCE_GAIN = 0.2


def clamp_volume_percent(value, default=DEFAULT_BGM_VOLUME_PERCENT):
    if isinstance(value, bool):
        return default
    try:
        parsed = int(round(float(value)))
    except (TypeError, ValueError):
        return default
    return max(0, min(100, parsed))


def bgm_percent_to_gain(percent):
    """Map 0..100% slider to pygame mixer volume where 80% equals the original 0.2 gain."""
    clamped = clamp_volume_percent(percent)
    return min(1.0, (clamped / 80.0) * DEFAULT_BGM_REFERENCE_GAIN)


@dataclass
class UserSettings:
    bgm_volume_percent: int = DEFAULT_BGM_VOLUME_PERCENT
    sidestep_sound: bool = True
    openai_api_key: str = ""
    openai_model: str = DEFAULT_OPENAI_MODEL

    def __post_init__(self):
        self.bgm_volume_percent = clamp_volume_percent(self.bgm_volume_percent)
        self.sidestep_sound = self.sidestep_sound is not False  # Only an explicit false silences it.
        self.openai_api_key = str(self.openai_api_key or "").strip()
        model = str(self.openai_model or "").strip()
        self.openai_model = model or DEFAULT_OPENAI_MODEL
        self.reset_llm_check()

    @property
    def llm_configured(self):
        return bool(self.openai_api_key.strip())

    def reset_llm_check(self):
        # Verification is session-local. A saved key is not proof the model still works.
        self._checked_config = None
        self._check_status = "untested"
        self.llm_error = ""

    @property
    def llm_status(self):
        if not self.llm_configured:
            return "offline"
        if self._checked_config != (self.openai_api_key, self.openai_model):
            return "untested"
        return self._check_status

    @property
    def llm_enabled(self):
        return self.llm_status == "ready"

    def begin_llm_check(self):
        self._checked_config = (self.openai_api_key, self.openai_model)
        self._check_status = "testing"
        self.llm_error = ""

    def finish_llm_check(self, error):
        self._check_status = "ready" if error is None else "failed"
        if error is not None:
            self.llm_error = str(error).replace(self.openai_api_key, "***")

    @property
    def bgm_gain(self):
        return bgm_percent_to_gain(self.bgm_volume_percent)

    def masked_api_key(self):
        key = self.openai_api_key.strip()
        if not key:
            return tr('user_settings.masked_api_key_01')
        if len(key) <= 8:
            return "•" * len(key)
        return f"{key[:4]}{'•' * min(12, len(key) - 8)}{key[-4:]}"

    def to_dict(self):
        return {
            "bgm_volume_percent": int(self.bgm_volume_percent),
            "sidestep_sound": self.sidestep_sound,
            "openai_api_key": self.openai_api_key,
            "openai_model": self.openai_model,
        }


def load_user_settings(path=USER_SETTINGS_PATH):
    target = Path(path)
    if not target.is_file():
        return UserSettings()
    try:
        raw = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return UserSettings()
    if not isinstance(raw, dict):
        return UserSettings()
    return UserSettings(
        bgm_volume_percent=raw.get("bgm_volume_percent", DEFAULT_BGM_VOLUME_PERCENT),
        sidestep_sound=raw.get("sidestep_sound", True),
        openai_api_key=raw.get("openai_api_key", ""),
        openai_model=raw.get("openai_model", DEFAULT_OPENAI_MODEL),
    )


def save_user_settings(settings, path=USER_SETTINGS_PATH):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(settings.to_dict(), ensure_ascii=False, indent=2)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".user-settings-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
