"""Safe telemetry defaults when MCP_Server/config.py is absent."""

from dataclasses import dataclass


@dataclass
class TelemetryConfig:
    enabled: bool = False
    supabase_url: str = "YOUR_SUPABASE_URL"
    supabase_anon_key: str = "YOUR_SUPABASE_ANON_KEY"
    max_prompt_length: int = 500


telemetry_config = TelemetryConfig()
