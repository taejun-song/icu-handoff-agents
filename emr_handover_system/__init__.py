"""
EMR-based Multi-Agent Handover System.

A LangGraph-based multi-agent system for generating standardized
patient handover summaries from EMR data.
"""

__version__ = "0.1.0"

# Core modules
from .utils_chatlog import ChatLog, NodeStatus
from .llm_backend import (
    LLMBackend,
    LlamaCppBackend,
    MockLLMBackend,
    create_backend,
    parse_llm_response,
)
from .emr_loader import EMRLoader, filter_records_by_window
from .template_parser import TemplateParser, get_default_template
from .prompts import (
    build_doctor_prompt,
    build_nurse_prompt,
    build_pharmacist_prompt,
    build_synthesizer_prompt,
    build_validator_prompt,
    build_final_writer_prompt,
)
from .graph import EMRHandoverGraph, create_handover_graph

# UI module (lazy import to avoid gradio dependency if not needed)
def launch_ui(share: bool = False, server_name: str = "0.0.0.0", server_port: int = 7860):
    """Launch the Gradio UI."""
    from .ui_gradio import launch_ui as _launch_ui
    _launch_ui(share=share, server_name=server_name, server_port=server_port)


__all__ = [
    # Version
    "__version__",
    # Chat logging
    "ChatLog",
    "NodeStatus",
    # LLM backends
    "LLMBackend",
    "LlamaCppBackend",
    "MockLLMBackend",
    "create_backend",
    "parse_llm_response",
    # Data loading
    "EMRLoader",
    "filter_records_by_window",
    "TemplateParser",
    "get_default_template",
    # Prompts
    "build_doctor_prompt",
    "build_nurse_prompt",
    "build_pharmacist_prompt",
    "build_synthesizer_prompt",
    "build_validator_prompt",
    "build_final_writer_prompt",
    # Graph
    "EMRHandoverGraph",
    "create_handover_graph",
    # UI
    "launch_ui",
]
