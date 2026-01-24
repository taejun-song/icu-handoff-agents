"""
Gradio UI for EMR Handover System.

This module provides a web interface with 6 tabs:
1. Upload - EMR and Template Excel upload
2. Settings - Model and pipeline configuration
3. Graph - LangGraph visualization
4. Run - Execute pipeline with progress
5. Deliberation - View agent reasoning
6. Output - Final handover with download
"""

import json
import os
import tempfile
from datetime import datetime
from typing import Optional

import gradio as gr

from .emr_loader import EMRLoader
from .graph import EMRHandoverGraph, create_handover_graph
from .llm_backend import LLMBackend, MockLLMBackend, create_backend
from .template_parser import TemplateParser


class HandoverUI:
    """
    Gradio-based UI for the EMR Handover System.
    """

    def __init__(self):
        """Initialize the UI."""
        self.emr_file_path: Optional[str] = None
        self.template_file_path: Optional[str] = None
        self.llm_backend: Optional[LLMBackend] = None
        self.graph: Optional[EMRHandoverGraph] = None
        self.last_result: Optional[dict] = None
        self.current_status: dict = {}

    def upload_emr(self, file) -> str:
        """Handle EMR file upload."""
        if file is None:
            return "No file uploaded"

        try:
            self.emr_file_path = file.name
            loader = EMRLoader(file.name)
            summary = loader.get_summary()

            return (
                f"EMR file loaded successfully!\n\n"
                f"Total records: {summary['total_records']}\n"
                f"Record types: {', '.join(summary['record_types'][:5])}...\n"
                f"Date range: {summary['date_range']['start']} to {summary['date_range']['end']}\n"
                f"Departments: {', '.join(summary['departments'][:5])}..."
            )
        except Exception as e:
            return f"Error loading EMR file: {str(e)}"

    def upload_template(self, file) -> str:
        """Handle template file upload."""
        if file is None:
            return "No file uploaded"

        try:
            self.template_file_path = file.name
            parser = TemplateParser(file.name)
            template = parser.get_template()
            routing = parser.get_routing_rules()

            level1_count = len(template)
            routing_count = len(routing)

            return (
                f"Template file loaded successfully!\n\n"
                f"Level 1 categories: {level1_count}\n"
                f"Routing rules: {routing_count}\n"
                f"Categories: {', '.join(list(template.keys())[:5])}..."
            )
        except Exception as e:
            return f"Error loading template file: {str(e)}"

    def initialize_backend(
        self,
        backend_type: str,
        model_path: str,
        n_ctx: int,
        n_gpu_layers: int,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Initialize the LLM backend."""
        try:
            if backend_type == "Mock (Testing)":
                self.llm_backend = MockLLMBackend()
                self.graph = create_handover_graph(
                    self.llm_backend,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return "Mock backend initialized successfully! (For testing without GPU)"

            elif backend_type == "Llama.cpp (GGUF)":
                if not model_path or not os.path.exists(model_path):
                    return f"Error: Model file not found at {model_path}"

                self.llm_backend = create_backend(
                    backend_type="llama_cpp",
                    model_path=model_path,
                    n_ctx=int(n_ctx),
                    n_gpu_layers=int(n_gpu_layers)
                )
                self.graph = create_handover_graph(
                    self.llm_backend,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return f"Llama.cpp backend initialized with model: {model_path}"

            else:
                return f"Unknown backend type: {backend_type}"

        except Exception as e:
            return f"Error initializing backend: {str(e)}"

    def run_pipeline(
        self,
        window_days: int,
        progress=gr.Progress()
    ) -> tuple[str, str, str]:
        """
        Run the handover pipeline.

        Returns:
            Tuple of (status_message, graph_viz, final_output)
        """
        if self.emr_file_path is None:
            return "Error: Please upload EMR file first", "", ""

        if self.template_file_path is None:
            return "Error: Please upload template file first", "", ""

        if self.graph is None:
            return "Error: Please initialize LLM backend first", "", ""

        try:
            # Set up progress callback
            total_nodes = len(EMRHandoverGraph.NODE_NAMES)
            completed_nodes = 0

            def node_callback(node: str, status: str):
                nonlocal completed_nodes
                if status == "completed":
                    completed_nodes += 1
                    progress(completed_nodes / total_nodes, desc=f"Completed: {node}")
                elif status == "running":
                    progress(completed_nodes / total_nodes, desc=f"Running: {node}")

            self.graph.add_node_callback(node_callback)

            # Run pipeline
            progress(0, desc="Starting pipeline...")
            self.last_result = self.graph.run(
                emr_file_path=self.emr_file_path,
                template_file_path=self.template_file_path,
                window_days=int(window_days)
            )

            # Get outputs
            graph_viz = self.graph.get_graph_visualization()
            final_output = self.last_result.get("final_handover", "No output generated")
            errors = self.last_result.get("errors", [])

            if errors:
                status = f"Pipeline completed with {len(errors)} error(s):\n" + "\n".join(errors)
            else:
                status = "Pipeline completed successfully!"

            return status, graph_viz, final_output

        except Exception as e:
            return f"Pipeline error: {str(e)}", "", ""

    def get_deliberation(self, agent_filter: str) -> str:
        """Get deliberation text for selected agent."""
        if self.last_result is None:
            return "No pipeline results available. Please run the pipeline first."

        chat_log = self.last_result.get("chat_log", [])

        if not chat_log:
            return "No deliberation entries found."

        # Filter by agent if specified
        if agent_filter and agent_filter != "All":
            agent_map = {
                "Doctor": "doctor",
                "Nurse": "nurse",
                "Pharmacist": "pharmacist",
                "Synthesizer": "synthesizer",
                "Validator": "validator",
                "Writer": "writer",
                "System": "system"
            }
            filter_agent = agent_map.get(agent_filter, agent_filter.lower())
            chat_log = [e for e in chat_log if e.get("agent") == filter_agent]

        # Format output
        lines = []
        for entry in chat_log:
            timestamp = entry.get("timestamp", "")[:19]
            node = entry.get("node", "unknown")
            agent = entry.get("agent", "unknown")
            role = entry.get("role", "unknown")
            content = entry.get("content", "")

            lines.append(f"### [{timestamp}] {node} ({agent}) - {role}")
            lines.append(content)
            lines.append("---")
            lines.append("")

        return "\n".join(lines) if lines else "No entries match the filter."

    def get_graph_visualization(self) -> str:
        """Get current graph visualization."""
        if self.graph is None:
            return self._get_static_graph()
        return self.graph.get_graph_visualization()

    def _get_static_graph(self) -> str:
        """Get static graph visualization before initialization."""
        return """
┌─────────────────────────────────────────────────────────────────────┐
│                   EMR Handover Pipeline                              │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ ⏳ load_inputs         │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ ⏳ build_5day_window   │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ ⏳ orchestrate_routing │
                    └───────────┬───────────┘
                                │
           ┌────────────────────┼────────────────────┐
           │                    │                    │
           ▼                    ▼                    ▼
  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐
  │ ⏳ doctor_agent  │  │ ⏳ nurse_agent   │  │ ⏳ pharmacist_agent │
  └────────┬────────┘  └────────┬────────┘  └──────────┬──────────┘
           │                    │                      │
           └────────────────────┼──────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ ⏳ synthesize_results  │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ ⏳ nurse_validate      │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │⏳ render_final_handover│
                    └───────────────────────┘
                                │
                                ▼
                         ┌───────────┐
                         │    END    │
                         └───────────┘

Legend: ⏳ Pending | 🔄 Running | ✅ Completed | ❌ Error
"""

    def download_json(self) -> Optional[str]:
        """Generate JSON download of results."""
        if self.last_result is None:
            return None

        # Create downloadable JSON
        output = {
            "generated_at": datetime.now().isoformat(),
            "final_handover": self.last_result.get("final_handover", ""),
            "doctor_output": self.last_result.get("doctor_output", {}),
            "nurse_output": self.last_result.get("nurse_output", {}),
            "pharmacist_output": self.last_result.get("pharmacist_output", {}),
            "validated_output": self.last_result.get("validated_output", {}),
            "errors": self.last_result.get("errors", [])
        }

        # Write to temp file
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False,
            encoding='utf-8'
        ) as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
            return f.name

    def download_markdown(self) -> Optional[str]:
        """Generate Markdown download of handover."""
        if self.last_result is None:
            return None

        content = self.last_result.get("final_handover", "")

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.md',
            delete=False,
            encoding='utf-8'
        ) as f:
            f.write(content)
            return f.name


def create_ui() -> gr.Blocks:
    """
    Create the Gradio UI.

    Returns:
        Gradio Blocks interface
    """
    ui = HandoverUI()

    with gr.Blocks(
        title="EMR Handover System",
        theme=gr.themes.Soft()
    ) as demo:
        gr.Markdown("""
        # EMR-based Multi-Agent Handover System

        This system uses LangGraph to coordinate Doctor, Nurse, and Pharmacist agents
        for generating standardized patient handover summaries from EMR data.
        """)

        with gr.Tabs():
            # Tab 1: Upload
            with gr.Tab("1. Upload"):
                gr.Markdown("### Upload EMR and Template Files")

                with gr.Row():
                    with gr.Column():
                        emr_upload = gr.File(
                            label="EMR Excel File",
                            file_types=[".xlsx", ".xls"],
                            type="filepath"
                        )
                        emr_status = gr.Textbox(
                            label="EMR Status",
                            interactive=False,
                            lines=6
                        )

                    with gr.Column():
                        template_upload = gr.File(
                            label="Template Excel File",
                            file_types=[".xlsx", ".xls"],
                            type="filepath"
                        )
                        template_status = gr.Textbox(
                            label="Template Status",
                            interactive=False,
                            lines=6
                        )

                emr_upload.change(
                    fn=ui.upload_emr,
                    inputs=[emr_upload],
                    outputs=[emr_status]
                )

                template_upload.change(
                    fn=ui.upload_template,
                    inputs=[template_upload],
                    outputs=[template_status]
                )

            # Tab 2: Settings
            with gr.Tab("2. Settings"):
                gr.Markdown("### LLM and Pipeline Configuration")

                with gr.Row():
                    with gr.Column():
                        backend_type = gr.Dropdown(
                            label="LLM Backend",
                            choices=["Mock (Testing)", "Llama.cpp (GGUF)"],
                            value="Mock (Testing)"
                        )
                        model_path = gr.Textbox(
                            label="Model Path (for GGUF)",
                            placeholder="/path/to/model.gguf",
                            value=""
                        )
                        n_ctx = gr.Slider(
                            label="Context Window Size",
                            minimum=512,
                            maximum=8192,
                            value=4096,
                            step=512
                        )
                        n_gpu_layers = gr.Slider(
                            label="GPU Layers (-1 for all)",
                            minimum=-1,
                            maximum=100,
                            value=-1,
                            step=1
                        )

                    with gr.Column():
                        temperature = gr.Slider(
                            label="Temperature",
                            minimum=0.0,
                            maximum=1.0,
                            value=0.7,
                            step=0.1
                        )
                        max_tokens = gr.Slider(
                            label="Max Tokens",
                            minimum=256,
                            maximum=4096,
                            value=2048,
                            step=256
                        )
                        window_days = gr.Slider(
                            label="Window Days",
                            minimum=1,
                            maximum=14,
                            value=5,
                            step=1
                        )

                init_btn = gr.Button("Initialize Backend", variant="primary")
                init_status = gr.Textbox(
                    label="Initialization Status",
                    interactive=False
                )

                init_btn.click(
                    fn=ui.initialize_backend,
                    inputs=[backend_type, model_path, n_ctx, n_gpu_layers, temperature, max_tokens],
                    outputs=[init_status]
                )

            # Tab 3: Graph Visualization
            with gr.Tab("3. Graph"):
                gr.Markdown("### LangGraph Pipeline Visualization")

                graph_viz = gr.Code(
                    label="Pipeline Graph",
                    language=None,
                    value=ui._get_static_graph(),
                    lines=35
                )

                refresh_graph_btn = gr.Button("Refresh Graph")
                refresh_graph_btn.click(
                    fn=ui.get_graph_visualization,
                    outputs=[graph_viz]
                )

            # Tab 4: Run
            with gr.Tab("4. Run"):
                gr.Markdown("### Execute Handover Pipeline")

                run_btn = gr.Button("Run Pipeline", variant="primary", size="lg")
                run_status = gr.Textbox(
                    label="Execution Status",
                    interactive=False,
                    lines=3
                )

                with gr.Row():
                    run_graph = gr.Code(
                        label="Pipeline Progress",
                        language=None,
                        lines=30
                    )

                run_btn.click(
                    fn=ui.run_pipeline,
                    inputs=[window_days],
                    outputs=[run_status, run_graph, gr.Textbox(visible=False)]
                )

            # Tab 5: Deliberation
            with gr.Tab("5. Deliberation"):
                gr.Markdown("### Agent Deliberation Viewer")

                agent_filter = gr.Dropdown(
                    label="Filter by Agent",
                    choices=["All", "Doctor", "Nurse", "Pharmacist", "Synthesizer", "Validator", "Writer", "System"],
                    value="All"
                )

                deliberation_output = gr.Markdown(
                    label="Deliberation Log"
                )

                refresh_delib_btn = gr.Button("Refresh Deliberation")
                refresh_delib_btn.click(
                    fn=ui.get_deliberation,
                    inputs=[agent_filter],
                    outputs=[deliberation_output]
                )

                agent_filter.change(
                    fn=ui.get_deliberation,
                    inputs=[agent_filter],
                    outputs=[deliberation_output]
                )

            # Tab 6: Output
            with gr.Tab("6. Output"):
                gr.Markdown("### Final Handover Document")

                final_output = gr.Markdown(
                    label="Handover Summary"
                )

                with gr.Row():
                    download_json_btn = gr.Button("Download JSON")
                    download_md_btn = gr.Button("Download Markdown")

                json_file = gr.File(label="JSON Download", visible=False)
                md_file = gr.File(label="Markdown Download", visible=False)

                def get_final_output():
                    if ui.last_result:
                        return ui.last_result.get("final_handover", "No output available")
                    return "Please run the pipeline first."

                refresh_output_btn = gr.Button("Refresh Output")
                refresh_output_btn.click(
                    fn=get_final_output,
                    outputs=[final_output]
                )

                download_json_btn.click(
                    fn=ui.download_json,
                    outputs=[json_file]
                )

                download_md_btn.click(
                    fn=ui.download_markdown,
                    outputs=[md_file]
                )

        # Footer
        gr.Markdown("""
        ---
        **EMR Handover System** | LangGraph + HuggingFace | Korean Medical NLP
        """)

    return demo


def launch_ui(
    share: bool = False,
    server_name: str = "0.0.0.0",
    server_port: int = 7860
) -> None:
    """
    Launch the Gradio UI.

    Args:
        share: Whether to create a public link
        server_name: Server hostname
        server_port: Server port
    """
    demo = create_ui()
    demo.launch(
        share=share,
        server_name=server_name,
        server_port=server_port
    )


if __name__ == "__main__":
    launch_ui()
