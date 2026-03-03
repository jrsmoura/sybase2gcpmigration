"""
Centralized configuration for the SAS to BigQuery conversion application.
All agents and tools use this single configuration file.
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AliasChoices


class Config(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env_example", env_file_encoding="utf-8", extra="ignore"
    )

    # Google Cloud Configuration
    project_id: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "GOOGLE_CLOUD_PROJECT", "GCP_PROJECT_ID"),
    )
    location: str = Field(
        default="us-central1", validation_alias="GOOGLE_CLOUD_LOCATION"
    )
    storage_bucket: Optional[str] = Field(
        default=None, validation_alias="GOOGLE_CLOUD_STORAGE_BUCKET"
    )

    # Model Configuration
    root_agent_model: str = Field(
        default="gemini-2.5-flash-lite", validation_alias="ROOT_AGENT_MODEL"
    )

    reviewer_model: str = Field(
        default="gemini-2.5-flash-lite", validation_alias="REVIEWER_MODEL"
    )

    use_vertex_ai: bool = Field(
        default=False, validation_alias="GOOGLE_GENAI_USE_VERTEXAI"
    )

    # Helper Properties
    @property
    def project_location(self) -> str:
        """Get the project location in the format required by BigQuery."""
        return f"{self.project_id}.{self.location}"

    @property
    def vertex_project_location(self) -> str:
        """Get the project location in the format required by Vertex AI."""
        return f"{self.project_id}.{self.location}"


# Create singleton config instance
try:
    config = Config()  # type: ignore[call-arg]
except Exception as e:
    raise ValueError(f"Configuration Error: {e}") from e
