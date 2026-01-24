"""
LangGraph implementation for EMR handover multi-agent system.

This module defines the graph structure with 9 nodes:
1. load_inputs - Load EMR and template data
2. build_5day_window - Filter records to 5-day window
3. orchestrate_routing - Route records to appropriate agents
4. run_doctor_agent - Process medical/diagnostic records
5. run_nurse_agent - Process nursing records
6. run_pharmacist_agent - Process medication records
7. synthesize_results - Merge and deduplicate outputs
8. nurse_validate - Assign confidence scores
9. render_final_handover - Generate final Markdown
"""

import json
from datetime import datetime, timedelta
from typing import Any, Callable, Optional, TypedDict

from langgraph.graph import END, StateGraph

from .emr_loader import EMRLoader, filter_records_by_window
from .llm_backend import LLMBackend, parse_llm_response
from .prompts import (
    build_doctor_prompt,
    build_final_writer_prompt,
    build_nurse_prompt,
    build_pharmacist_prompt,
    build_synthesizer_prompt,
    build_validator_prompt,
)
from .template_parser import TemplateParser, get_default_template
from .utils_chatlog import ChatLog, NodeStatus


class GraphState(TypedDict):
    """State schema for the LangGraph."""
    # Input data
    emr_file_path: str
    template_file_path: str
    emr_records: list[dict]
    template: dict
    routing_rules: dict

    # Window configuration
    window_start: Optional[datetime]
    window_end: Optional[datetime]
    window_days: int

    # Filtered and routed records
    filtered_records: list[dict]
    doctor_records: list[dict]
    nurse_records: list[dict]
    pharmacist_records: list[dict]

    # Agent outputs
    doctor_output: dict
    nurse_output: dict
    pharmacist_output: dict

    # Synthesized and validated outputs
    synthesized_output: dict
    validated_output: dict

    # Final output
    final_handover: str

    # Logging
    chat_log: list[dict]

    # Error tracking
    errors: list[str]


class EMRHandoverGraph:
    """
    LangGraph-based multi-agent system for EMR handover generation.
    """

    NODE_NAMES = [
        "load_inputs",
        "build_5day_window",
        "orchestrate_routing",
        "run_doctor_agent",
        "run_nurse_agent",
        "run_pharmacist_agent",
        "synthesize_results",
        "nurse_validate",
        "render_final_handover"
    ]

    def __init__(
        self,
        llm_backend: LLMBackend,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ):
        """
        Initialize the handover graph.

        Args:
            llm_backend: LLM backend for generating responses
            temperature: Sampling temperature for LLM
            max_tokens: Maximum tokens for LLM responses
        """
        self.llm = llm_backend
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.chat_log = ChatLog()
        self.node_status = NodeStatus(self.NODE_NAMES)
        self._graph = self._build_graph()
        self._node_callbacks: list[Callable[[str, str], None]] = []

    def add_node_callback(self, callback: Callable[[str, str], None]) -> None:
        """
        Add a callback to be called when nodes start/complete.

        Args:
            callback: Function taking (node_name, status) arguments
        """
        self._node_callbacks.append(callback)

    def _notify_node_status(self, node: str, status: str) -> None:
        """Notify all callbacks of node status change."""
        for callback in self._node_callbacks:
            try:
                callback(node, status)
            except Exception:
                pass

    def _log_to_state(
        self,
        state: GraphState,
        node: str,
        agent: str,
        role: str,
        content: str
    ) -> None:
        """Add an entry to the chat log in state."""
        entry = {
            "node": node,
            "agent": agent,
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        state["chat_log"].append(entry)
        self.chat_log.append(node, agent, role, content)

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        graph = StateGraph(GraphState)

        # Add nodes
        graph.add_node("load_inputs", self._node_load_inputs)
        graph.add_node("build_5day_window", self._node_build_5day_window)
        graph.add_node("orchestrate_routing", self._node_orchestrate_routing)
        graph.add_node("run_doctor_agent", self._node_run_doctor_agent)
        graph.add_node("run_nurse_agent", self._node_run_nurse_agent)
        graph.add_node("run_pharmacist_agent", self._node_run_pharmacist_agent)
        graph.add_node("synthesize_results", self._node_synthesize_results)
        graph.add_node("nurse_validate", self._node_nurse_validate)
        graph.add_node("render_final_handover", self._node_render_final_handover)

        # Define edges
        graph.set_entry_point("load_inputs")
        graph.add_edge("load_inputs", "build_5day_window")
        graph.add_edge("build_5day_window", "orchestrate_routing")

        # Parallel execution of agents (in LangGraph this is sequential but logically parallel)
        graph.add_edge("orchestrate_routing", "run_doctor_agent")
        graph.add_edge("run_doctor_agent", "run_nurse_agent")
        graph.add_edge("run_nurse_agent", "run_pharmacist_agent")

        graph.add_edge("run_pharmacist_agent", "synthesize_results")
        graph.add_edge("synthesize_results", "nurse_validate")
        graph.add_edge("nurse_validate", "render_final_handover")
        graph.add_edge("render_final_handover", END)

        return graph.compile()

    def _node_load_inputs(self, state: GraphState) -> GraphState:
        """Load EMR and template data."""
        node_name = "load_inputs"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            # Load EMR data
            emr_loader = EMRLoader(state["emr_file_path"])
            emr_records = emr_loader.get_all_records()

            # Load template data
            template_parser = TemplateParser(state["template_file_path"])
            template = template_parser.get_template()
            routing_rules = template_parser.get_routing_rules()

            # Use default template if empty
            if not template:
                template = get_default_template()

            state["emr_records"] = emr_records
            state["template"] = template
            state["routing_rules"] = routing_rules

            self._log_to_state(
                state, node_name, "system", "assistant",
                f"EMR 데이터 로드 완료: {len(emr_records)}개 기록\n"
                f"템플릿 로드 완료: {len(template)}개 Level 1 카테고리"
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"load_inputs: {str(e)}")
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_build_5day_window(self, state: GraphState) -> GraphState:
        """Filter records to 5-day window."""
        node_name = "build_5day_window"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            records = state["emr_records"]
            window_days = state.get("window_days", 5)

            # Determine window end (latest record or specified)
            window_end = state.get("window_end")
            if window_end is None:
                # Find latest record datetime
                max_dt = None
                for record in records:
                    record_dt = record.get("record_datetime")
                    if record_dt:
                        if hasattr(record_dt, 'to_pydatetime'):
                            record_dt = record_dt.to_pydatetime()
                        if max_dt is None or record_dt > max_dt:
                            max_dt = record_dt
                window_end = max_dt or datetime.now()

            # Determine window start
            window_start = state.get("window_start")
            if window_start is None:
                window_start = window_end - timedelta(days=window_days)

            # Filter records
            filtered = filter_records_by_window(records, window_start, window_end)

            state["filtered_records"] = filtered
            state["window_start"] = window_start
            state["window_end"] = window_end

            self._log_to_state(
                state, node_name, "system", "assistant",
                f"5일 윈도우 필터링 완료\n"
                f"기간: {window_start.strftime('%Y-%m-%d')} ~ {window_end.strftime('%Y-%m-%d')}\n"
                f"필터링된 기록: {len(filtered)}개 / 전체 {len(records)}개"
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"build_5day_window: {str(e)}")
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_orchestrate_routing(self, state: GraphState) -> GraphState:
        """Route records to appropriate agents."""
        node_name = "orchestrate_routing"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            template_parser = TemplateParser(state["template_file_path"])
            routed = template_parser.route_records(state["filtered_records"])

            state["doctor_records"] = routed["doctor"]
            state["nurse_records"] = routed["nurse"]
            state["pharmacist_records"] = routed["pharmacist"]

            self._log_to_state(
                state, node_name, "system", "assistant",
                f"기록 라우팅 완료\n"
                f"의사 에이전트: {len(routed['doctor'])}개\n"
                f"간호사 에이전트: {len(routed['nurse'])}개\n"
                f"약사 에이전트: {len(routed['pharmacist'])}개"
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"orchestrate_routing: {str(e)}")
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_run_doctor_agent(self, state: GraphState) -> GraphState:
        """Run the Doctor agent."""
        node_name = "run_doctor_agent"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            records = state["doctor_records"]

            if not records:
                state["doctor_output"] = {"deliberation": "해당 기록 없음", "decision": {"items": []}}
                self._log_to_state(
                    state, node_name, "doctor", "assistant",
                    "의사 에이전트에 할당된 기록이 없습니다."
                )
            else:
                # Build prompt and call LLM
                messages = build_doctor_prompt(records)

                # Log the prompt
                self._log_to_state(
                    state, node_name, "doctor", "user",
                    messages[-1]["content"][:500] + "..."
                )

                # Generate response
                response = self.llm.generate(
                    messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )

                # Parse response
                parsed = parse_llm_response(response)
                state["doctor_output"] = parsed

                # Log deliberation
                self._log_to_state(
                    state, node_name, "doctor", "assistant",
                    parsed.get("deliberation", response)
                )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"run_doctor_agent: {str(e)}")
            state["doctor_output"] = {"deliberation": f"오류 발생: {str(e)}", "decision": {"items": []}}
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_run_nurse_agent(self, state: GraphState) -> GraphState:
        """Run the Nurse agent."""
        node_name = "run_nurse_agent"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            records = state["nurse_records"]

            if not records:
                state["nurse_output"] = {"deliberation": "해당 기록 없음", "decision": {"items": []}}
                self._log_to_state(
                    state, node_name, "nurse", "assistant",
                    "간호사 에이전트에 할당된 기록이 없습니다."
                )
            else:
                messages = build_nurse_prompt(records)

                self._log_to_state(
                    state, node_name, "nurse", "user",
                    messages[-1]["content"][:500] + "..."
                )

                response = self.llm.generate(
                    messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )

                parsed = parse_llm_response(response)
                state["nurse_output"] = parsed

                self._log_to_state(
                    state, node_name, "nurse", "assistant",
                    parsed.get("deliberation", response)
                )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"run_nurse_agent: {str(e)}")
            state["nurse_output"] = {"deliberation": f"오류 발생: {str(e)}", "decision": {"items": []}}
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_run_pharmacist_agent(self, state: GraphState) -> GraphState:
        """Run the Pharmacist agent."""
        node_name = "run_pharmacist_agent"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            records = state["pharmacist_records"]

            if not records:
                state["pharmacist_output"] = {"deliberation": "해당 기록 없음", "decision": {"items": []}}
                self._log_to_state(
                    state, node_name, "pharmacist", "assistant",
                    "약사 에이전트에 할당된 기록이 없습니다."
                )
            else:
                messages = build_pharmacist_prompt(records)

                self._log_to_state(
                    state, node_name, "pharmacist", "user",
                    messages[-1]["content"][:500] + "..."
                )

                response = self.llm.generate(
                    messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )

                parsed = parse_llm_response(response)
                state["pharmacist_output"] = parsed

                self._log_to_state(
                    state, node_name, "pharmacist", "assistant",
                    parsed.get("deliberation", response)
                )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"run_pharmacist_agent: {str(e)}")
            state["pharmacist_output"] = {"deliberation": f"오류 발생: {str(e)}", "decision": {"items": []}}
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_synthesize_results(self, state: GraphState) -> GraphState:
        """Synthesize results from all agents."""
        node_name = "synthesize_results"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            messages = build_synthesizer_prompt(
                state["doctor_output"],
                state["nurse_output"],
                state["pharmacist_output"],
                state["template"]
            )

            self._log_to_state(
                state, node_name, "synthesizer", "user",
                "에이전트 출력 통합 요청"
            )

            response = self.llm.generate(
                messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            parsed = parse_llm_response(response)
            state["synthesized_output"] = parsed

            self._log_to_state(
                state, node_name, "synthesizer", "assistant",
                parsed.get("deliberation", response)
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"synthesize_results: {str(e)}")
            state["synthesized_output"] = {"deliberation": f"오류 발생: {str(e)}", "decision": {"synthesized_items": []}}
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_nurse_validate(self, state: GraphState) -> GraphState:
        """Validate synthesized results with nurse perspective."""
        node_name = "nurse_validate"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            messages = build_validator_prompt(state["synthesized_output"])

            self._log_to_state(
                state, node_name, "validator", "user",
                "인수인계 내용 검증 요청"
            )

            response = self.llm.generate(
                messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            parsed = parse_llm_response(response)
            state["validated_output"] = parsed

            self._log_to_state(
                state, node_name, "validator", "assistant",
                parsed.get("deliberation", response)
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"nurse_validate: {str(e)}")
            state["validated_output"] = {
                "deliberation": f"오류 발생: {str(e)}",
                "decision": {"validated_items": [], "missing_items": [], "safety_concerns": []}
            }
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def _node_render_final_handover(self, state: GraphState) -> GraphState:
        """Render final handover document."""
        node_name = "render_final_handover"
        self.node_status.set_running(node_name)
        self._notify_node_status(node_name, "running")

        try:
            messages = build_final_writer_prompt(state["validated_output"])

            self._log_to_state(
                state, node_name, "writer", "user",
                "최종 인수인계 문서 작성 요청"
            )

            response = self.llm.generate(
                messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            # Final writer returns markdown directly
            state["final_handover"] = response

            self._log_to_state(
                state, node_name, "writer", "assistant",
                f"최종 문서 생성 완료 ({len(response)} 문자)"
            )

            self.node_status.set_completed(node_name)
            self._notify_node_status(node_name, "completed")

        except Exception as e:
            state["errors"].append(f"render_final_handover: {str(e)}")
            state["final_handover"] = f"# 오류 발생\n\n문서 생성 중 오류가 발생했습니다: {str(e)}"
            self.node_status.set_error(node_name)
            self._notify_node_status(node_name, "error")

        return state

    def run(
        self,
        emr_file_path: str,
        template_file_path: str,
        window_days: int = 5,
        window_start: Optional[datetime] = None,
        window_end: Optional[datetime] = None
    ) -> dict:
        """
        Run the full handover pipeline.

        Args:
            emr_file_path: Path to EMR Excel file
            template_file_path: Path to template Excel file
            window_days: Number of days in the window (default 5)
            window_start: Optional start of window
            window_end: Optional end of window

        Returns:
            Final state dictionary with all outputs
        """
        # Reset status
        self.node_status.reset()
        self.chat_log.clear()

        # Initialize state
        initial_state: GraphState = {
            "emr_file_path": emr_file_path,
            "template_file_path": template_file_path,
            "emr_records": [],
            "template": {},
            "routing_rules": {},
            "window_start": window_start,
            "window_end": window_end,
            "window_days": window_days,
            "filtered_records": [],
            "doctor_records": [],
            "nurse_records": [],
            "pharmacist_records": [],
            "doctor_output": {},
            "nurse_output": {},
            "pharmacist_output": {},
            "synthesized_output": {},
            "validated_output": {},
            "final_handover": "",
            "chat_log": [],
            "errors": []
        }

        # Run the graph
        final_state = self._graph.invoke(initial_state)

        return final_state

    def get_graph_visualization(self) -> str:
        """
        Get ASCII art visualization of the graph.

        Returns:
            ASCII diagram of the graph
        """
        statuses = self.node_status.get_all_statuses()

        def get_status_indicator(node: str) -> str:
            return self.node_status.get_status_emoji(node)

        viz = """
┌─────────────────────────────────────────────────────────────────────┐
│                   EMR Handover Pipeline                              │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ {s0} load_inputs       │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ {s1} build_5day_window │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ {s2} orchestrate_routing│
                    └───────────┬───────────┘
                                │
           ┌────────────────────┼────────────────────┐
           │                    │                    │
           ▼                    ▼                    ▼
  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐
  │{s3} doctor_agent │  │ {s4} nurse_agent │  │{s5} pharmacist_agent│
  └────────┬────────┘  └────────┬────────┘  └──────────┬──────────┘
           │                    │                      │
           └────────────────────┼──────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ {s6} synthesize_results│
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ {s7} nurse_validate    │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │{s8} render_final_handover│
                    └───────────────────────┘
                                │
                                ▼
                         ┌───────────┐
                         │    END    │
                         └───────────┘
""".format(
            s0=get_status_indicator("load_inputs"),
            s1=get_status_indicator("build_5day_window"),
            s2=get_status_indicator("orchestrate_routing"),
            s3=get_status_indicator("run_doctor_agent"),
            s4=get_status_indicator("run_nurse_agent"),
            s5=get_status_indicator("run_pharmacist_agent"),
            s6=get_status_indicator("synthesize_results"),
            s7=get_status_indicator("nurse_validate"),
            s8=get_status_indicator("render_final_handover")
        )

        return viz

    def get_mermaid_diagram(self) -> str:
        """
        Get Mermaid diagram definition for the graph.

        Returns:
            Mermaid diagram string
        """
        statuses = self.node_status.get_all_statuses()

        def get_style(node: str) -> str:
            status = statuses.get(node, "pending")
            if status == "completed":
                return "fill:#90EE90"  # Light green
            elif status == "running":
                return "fill:#FFD700"  # Gold
            elif status == "error":
                return "fill:#FF6B6B"  # Light red
            return "fill:#E0E0E0"  # Gray

        mermaid = f"""
graph TD
    A[load_inputs] --> B[build_5day_window]
    B --> C[orchestrate_routing]
    C --> D[run_doctor_agent]
    C --> E[run_nurse_agent]
    C --> F[run_pharmacist_agent]
    D --> G[synthesize_results]
    E --> G
    F --> G
    G --> H[nurse_validate]
    H --> I[render_final_handover]
    I --> J((END))

    style A {get_style("load_inputs")}
    style B {get_style("build_5day_window")}
    style C {get_style("orchestrate_routing")}
    style D {get_style("run_doctor_agent")}
    style E {get_style("run_nurse_agent")}
    style F {get_style("run_pharmacist_agent")}
    style G {get_style("synthesize_results")}
    style H {get_style("nurse_validate")}
    style I {get_style("render_final_handover")}
"""
        return mermaid


def create_handover_graph(
    llm_backend: LLMBackend,
    temperature: float = 0.7,
    max_tokens: int = 2048
) -> EMRHandoverGraph:
    """
    Factory function to create a handover graph.

    Args:
        llm_backend: LLM backend for generating responses
        temperature: Sampling temperature
        max_tokens: Maximum tokens

    Returns:
        Configured EMRHandoverGraph instance
    """
    return EMRHandoverGraph(
        llm_backend=llm_backend,
        temperature=temperature,
        max_tokens=max_tokens
    )
