# src/datapilot/models/config.py
"""
Configuration models for DataPilot.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class OutputFormat(str, Enum):
    """Supported output formats (lowercase values for file extensions)."""

    XLSX = "xlsx"
    CSV = "csv"
    HTML = "html"
    JSON = "json"

    @classmethod
    def from_value(cls, value: str) -> "OutputFormat":
        """Create OutputFormat from string safely."""
        value_lower = value.lower()
        try:
            return cls(value_lower)
        except ValueError as exc:
            raise ValueError(
                f"Unsupported output format '{value}'. Supported formats: "
                f"{', '.join(f.value for f in cls)}"
            ) from exc


class ChartType(str, Enum):
    """Supported chart types for visual summaries."""

    BAR = "bar"
    LINE = "line"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    PIE = "pie"


# ---------------------------------------------------------------------------
# Processing Configuration
# ---------------------------------------------------------------------------


@dataclass
class ProcessingConfig:
    """Configuration for incremental data processing."""

    remove_duplicates: bool = True
    fill_strategy: str = "literal"
    fill_value: Any = "N/A"
    remove_columns: List[str] = field(default_factory=list)
    keep_columns: List[str] = field(default_factory=list)
    date_columns: List[str] = field(default_factory=list)
    date_format: str = "%Y-%m-%d"
    normalize_text: bool = True
    strip_whitespace: bool = True
    lowercase_columns: bool = False
    validate_data: bool = True
    max_file_size_mb: int = 100
    allowed_formats: List[str] = field(
        default_factory=lambda: [".csv", ".xlsx", ".xls"]
    )
    use_chunking: bool = False
    chunk_size: int = 10_000
    parallel_processing: bool = False
    max_workers: int = 4
    custom_transformations: List[Dict[str, Any]] = field(default_factory=list)
    data_type_conversions: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            field_name: getattr(self, field_name)
            for field_name in self.__dataclass_fields__
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProcessingConfig":
        fields = cls.__dataclass_fields__.keys()
        return cls(**{k: v for k, v in data.items() if k in fields})


# ---------------------------------------------------------------------------
# Output Configuration
# ---------------------------------------------------------------------------


@dataclass
class OutputConfig:
    """Configuration for file outputs and charts."""

    format: OutputFormat = OutputFormat.XLSX
    compression: bool = False
    compression_level: int = 6
    include_index: bool = False
    sheet_name: str = "Data"
    freeze_panes: bool = True
    auto_filter: bool = True
    column_width: str = "auto"
    generate_charts: bool = True
    chart_types: List[ChartType] = field(default_factory=lambda: [ChartType.BAR])
    chart_style: int = 13
    chart_title: Optional[str] = None
    generate_summary: bool = True
    include_preview: bool = True
    preview_rows: int = 100
    timestamp_filename: bool = False
    output_directory: Optional[str] = None
    overwrite_existing: bool = False

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        for key in self.__dataclass_fields__:
            value = getattr(self, key)
            if isinstance(value, Enum):
                result[key] = value.value
            elif isinstance(value, list) and value and isinstance(value[0], Enum):
                result[key] = [v.value for v in value]
            else:
                result[key] = value
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OutputConfig":
        if "format" in data:
            data["format"] = OutputFormat.from_value(data["format"])
        if "chart_types" in data:
            data["chart_types"] = [
                ChartType(ct) if isinstance(ct, str) else ct
                for ct in data["chart_types"]
            ]
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


# ---------------------------------------------------------------------------
# Main Application Configuration
# ---------------------------------------------------------------------------


@dataclass
class AppConfig:
    """Top-level application configuration."""

    app_name: str = "DataPilot"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    ui_theme: str = "light"
    ui_scale: float = 1.0
    recent_files: List[str] = field(default_factory=list)
    window_geometry: Optional[Dict[str, int]] = None
    enable_telemetry: bool = False
    check_for_updates: bool = True
    send_error_reports: bool = False
    cache_enabled: bool = True
    cache_ttl_minutes: int = 60
    max_memory_usage_mb: int = 1024

    # -----------------------------------------------------------------------
    # Load / Save
    # -----------------------------------------------------------------------
    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "AppConfig":
        path = (
            Path(config_path)
            if config_path
            else Path.home() / ".datapilot" / "config.json"
        )
        if not path.exists():
            logger.info("Config not found, creating default configuration")
            cfg = cls()
            cfg.save(str(path))
            return cfg

        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)

            proc_data = data.pop("processing", {})
            out_data = data.pop("output", {})

            cfg = cls(**data)
            cfg.processing = ProcessingConfig.from_dict(proc_data)
            cfg.output = OutputConfig.from_dict(out_data)
            return cfg

        except Exception as exc:
            logger.error(f"Failed to load config: {exc}")
            return cls()

    def save(self, config_path: Optional[str] = None) -> bool:
        path = (
            Path(config_path)
            if config_path
            else Path.home() / ".datapilot" / "config.json"
        )
        path.parent.mkdir(parents=True, exist_ok=True)

        try:
            data: Dict[str, Any] = {
                k: getattr(self, k)
                for k in self.__dataclass_fields__
                if k not in {"processing", "output"}
            }
            data["processing"] = self.processing.to_dict()
            data["output"] = self.output.to_dict()

            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            return True
        except Exception as exc:
            logger.error(f"Failed to save config: {exc}")
            return False
