# src/datapilot/core/reporter.py
"""
Report generation for DataPilot.

Provides summary generation, Excel/HTML export, and basic charts.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

logger = logging.getLogger(__name__)


@dataclass
class ReportConfig:
    """Configuration for report generation."""

    include_summary: bool = True
    include_charts: bool = True
    chart_style: str = "bar"  # bar, line, scatter
    output_format: str = "excel"  # excel, html, text
    decimal_places: int = 2


class ReportGenerator:
    """Generate reports and charts from a pandas DataFrame."""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.wb: Optional[Workbook] = None
        self.ws = None

    # -------------------------------
    # Summary
    # -------------------------------
    def generate_summary(self) -> str:
        """Generate textual summary of the data."""
        if self.df.empty:
            return "DataFrame is empty."

        lines = ["=" * 60, "DATA SUMMARY", "=" * 60]
        lines.append(f"Total Rows: {self.df.shape[0]:,}")
        lines.append(f"Total Columns: {self.df.shape[1]}\n")

        # Column info
        lines.append("COLUMN INFORMATION:")
        lines.append("-" * 40)
        for col in self.df.columns:
            dtype = str(self.df[col].dtype)
            non_null = self.df[col].count()
            null_pct = (1 - non_null / max(self.df.shape[0], 1)) * 100
            lines.append(
                f"{col:20} | {dtype:10} | {non_null:6,} non-null | {
                    null_pct:5.1f}% missing"
            )

        # Numeric stats
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if numeric_cols.any():
            lines.append("\nNUMERIC COLUMNS STATISTICS:")
            lines.append("-" * 40)
            for col in numeric_cols:
                stats = self.df[col].describe()
                lines.append(f"{col}:")
                lines.append(f"  count: {stats['count']:12.2f}")
                lines.append(f"  mean : {stats['mean']:12.2f}")
                lines.append(f"  std  : {stats['std']:12.2f}")
                lines.append(f"  min  : {stats['min']:12.2f}")
                lines.append(f"  25%  : {stats['25%']:12.2f}")
                lines.append(f"  50%  : {stats['50%']:12.2f}")
                lines.append(f"  75%  : {stats['75%']:12.2f}")
                lines.append(f"  max  : {stats['max']:12.2f}")
                lines.append("")

        # Categorical stats
        cat_cols = self.df.select_dtypes(include=["object", "category"]).columns
        if cat_cols.any():
            lines.append("\nCATEGORICAL COLUMNS:")
            lines.append("-" * 40)
            for col in cat_cols:
                unique_count = self.df[col].nunique()
                mode_val = self.df[col].mode()
                top_value = mode_val.iloc[0] if not mode_val.empty else "N/A"
                top_count = (
                    (self.df[col] == top_value).sum() if top_value != "N/A" else 0
                )
                lines.append(
                    f"{col:20} | {unique_count:3} unique | Most common: {
                        str(top_value)[:30]:30} ({top_count:,})"
                )

        return "\n".join(lines)

    # -------------------------------
    # Excel charts
    # -------------------------------
    def add_charts(self, output_path: Optional[str] = None) -> Workbook:
        """Create Excel workbook with numeric charts."""
        if self.wb is None:
            self.wb = Workbook()
            self.ws = self.wb.active
            self.ws.title = "Data"

            # Write headers
            for col_idx, col_name in enumerate(self.df.columns, start=1):
                cell = self.ws.cell(row=1, column=col_idx, value=col_name)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(
                    start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
                )

            # Write data
            for row_idx, row in enumerate(self.df.values, start=2):
                for col_idx, value in enumerate(row, start=1):
                    self.ws.cell(row=row_idx, column=col_idx, value=value)

        # Charts sheet
        charts_ws = self.wb.create_sheet("Charts")
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        # Limit chart generation for performance
        for idx, col in enumerate(numeric_cols[:5]):
            self._create_column_chart(charts_ws, col, idx)

        if output_path:
            try:
                self.wb.save(output_path)
                logger.info("Excel report saved to '%s'", output_path)
            except Exception as e:
                logger.error("Failed to save Excel report: %s", e)
                raise

        return self.wb

    def _create_column_chart(self, ws, column_name: str, chart_index: int):
        """Add a single column chart for numeric data."""
        if self.df.shape[0] > 1000:
            data = self.df[column_name].sample(n=100, random_state=42)
        else:
            data = self.df[column_name]

        start_row = 2 + chart_index * 25
        ws.cell(row=start_row, column=1, value=f"{column_name} Distribution")
        ws.cell(row=start_row, column=1).font = Font(bold=True)

        for i, val in enumerate(data.head(20), start=start_row + 1):
            ws.cell(row=i, column=1, value=val)

        chart = BarChart()
        chart.title = f"{column_name} Distribution"
        chart.style = 13
        data_ref = Reference(
            ws, min_col=1, min_row=start_row + 1, max_row=start_row + 20
        )
        chart.add_data(data_ref, titles_from_data=False)
        ws.add_chart(chart, f"C{start_row}")

    # -------------------------------
    # HTML Export
    # -------------------------------
    def export_to_html(self, output_path: str):
        """Export report to HTML with summary and data preview."""
        import jinja2

        template_str = """
        <!DOCTYPE html>
        <html>
        <head>
        <title>DataPilot Report</title>
        <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        table { border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        pre { white-space: pre-wrap; background-color: #f5f5f5; padding: 10px; }
        </style>
        </head>
        <body>
        <h1>DataPilot Report</h1>
        <p>Generated on {{ timestamp }}</p>
        <div class="summary">
        <h2>Summary</h2>
        <pre>{{ summary }}</pre>
        </div>
        <h2>Data Preview (First 100 rows)</h2>
        {{ table_html|safe }}
        </body>
        </html>
        """

        summary = self.generate_summary()
        table_html = self.df.head(100).to_html(index=False, classes="dataframe")
        template = jinja2.Template(template_str)
        html_content = template.render(
            timestamp=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
            summary=summary,
            table_html=table_html,
        )

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            logger.info("HTML report saved to '%s'", output_path)
        except Exception as e:
            logger.error("Failed to save HTML report: %s", e)
            raise

    # -------------------------------
    # Statistical Report
    # -------------------------------
    def create_statistical_report(self) -> Dict[str, Any]:
        """Return detailed statistics as a dictionary."""
        report: Dict[str, Any] = {
            "basic_stats": {
                "rows": self.df.shape[0],
                "columns": self.df.shape[1],
                "memory_usage_bytes": int(self.df.memory_usage(deep=True).sum()),
            },
            "column_types": {col: str(self.df[col].dtype) for col in self.df.columns},
            "numeric_stats": {},
            "categorical_stats": {},
            "missing_values": {},
        }

        # Missing values
        missing = self.df.isna().sum()
        report["missing_values"] = {
            col: {
                "count": int(missing[col]),
                "percentage": float((missing[col] / max(self.df.shape[0], 1)) * 100),
            }
            for col in missing.index
        }

        # Numeric stats
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            report["numeric_stats"][col] = {
                "mean": float(self.df[col].mean()),
                "std": float(self.df[col].std()),
                "min": float(self.df[col].min()),
                "max": float(self.df[col].max()),
                "median": float(self.df[col].median()),
                "skew": float(self.df[col].skew()),
                "kurtosis": float(self.df[col].kurtosis()),
            }

        # Categorical stats
        cat_cols = self.df.select_dtypes(include=["object", "category"]).columns
        for col in cat_cols:
            report["categorical_stats"][col] = {
                "unique": int(self.df[col].nunique()),
                "top": str(self.df[col].mode().iloc[0])
                if not self.df[col].mode().empty
                else None,
                "freq": int(self.df[col].value_counts().iloc[0])
                if not self.df[col].empty
                else 0,
            }

        return report
