"""Server-only configuration. Merely providing a URI does not establish readiness."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    database_url: SecretStr = SecretStr("")
    import_database_url: SecretStr = SecretStr("")
    default_dataset_id: str = ""
    default_rule_set_id: str = ""
    app_mode: Literal["local"] = "local"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    workbook_path: Path = Path("PS04_Before_It_Breaks.xlsx")
    max_graph_nodes: int = Field(default=5_000, gt=0)
    max_graph_edges: int = Field(default=20_000, gt=0)

    @property
    def resolved_workbook_path(self) -> Path:
        return self.workbook_path if self.workbook_path.is_absolute() else ROOT / self.workbook_path

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
