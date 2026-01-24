"""
Chat log utilities for tracking agent deliberations.

This module provides thread-safe logging for multi-agent interactions,
allowing visibility into agent reasoning processes.
"""

import threading
from datetime import datetime
from typing import Optional


class ChatLog:
    """
    Thread-safe chat log for tracking agent deliberations and decisions.

    Each log entry contains:
    - node: The LangGraph node name
    - agent: The agent type (doctor, nurse, pharmacist, etc.)
    - role: Message role (system, user, assistant)
    - content: The actual message content
    - timestamp: When the entry was created
    """

    def __init__(self):
        """Initialize an empty chat log with thread lock."""
        self._entries: list[dict] = []
        self._lock = threading.Lock()

    def append(
        self,
        node: str,
        agent: str,
        role: str,
        content: str,
        timestamp: Optional[str] = None
    ) -> None:
        """
        Append a new entry to the chat log.

        Args:
            node: The LangGraph node name (e.g., "run_doctor_agent")
            agent: The agent type (e.g., "doctor", "nurse", "pharmacist")
            role: Message role ("system", "user", or "assistant")
            content: The message content
            timestamp: Optional timestamp string; auto-generated if not provided
        """
        if timestamp is None:
            timestamp = datetime.now().isoformat()

        entry = {
            "node": node,
            "agent": agent,
            "role": role,
            "content": content,
            "timestamp": timestamp
        }

        with self._lock:
            self._entries.append(entry)

    def get_by_node(self, node: str) -> list[dict]:
        """
        Get all entries for a specific node.

        Args:
            node: The node name to filter by

        Returns:
            List of entries matching the node name
        """
        with self._lock:
            return [e for e in self._entries if e["node"] == node]

    def get_by_agent(self, agent: str) -> list[dict]:
        """
        Get all entries for a specific agent.

        Args:
            agent: The agent type to filter by

        Returns:
            List of entries matching the agent type
        """
        with self._lock:
            return [e for e in self._entries if e["agent"] == agent]

    def get_all(self) -> list[dict]:
        """
        Get all entries in the chat log.

        Returns:
            List of all entries in chronological order
        """
        with self._lock:
            return self._entries.copy()

    def get_deliberations(self) -> list[dict]:
        """
        Get only deliberation entries (assistant role messages).

        Returns:
            List of assistant message entries
        """
        with self._lock:
            return [e for e in self._entries if e["role"] == "assistant"]

    def get_by_role(self, role: str) -> list[dict]:
        """
        Get all entries with a specific role.

        Args:
            role: The role to filter by ("system", "user", or "assistant")

        Returns:
            List of entries matching the role
        """
        with self._lock:
            return [e for e in self._entries if e["role"] == role]

    def clear(self) -> None:
        """Clear all entries from the chat log."""
        with self._lock:
            self._entries.clear()

    def __len__(self) -> int:
        """Return the number of entries in the chat log."""
        with self._lock:
            return len(self._entries)

    def to_list(self) -> list[dict]:
        """
        Export chat log as a list of dictionaries.

        Returns:
            List of all entries
        """
        return self.get_all()

    def format_for_display(self, entries: Optional[list[dict]] = None) -> str:
        """
        Format entries for display in UI.

        Args:
            entries: Optional list of entries to format; uses all entries if None

        Returns:
            Formatted string representation
        """
        if entries is None:
            entries = self.get_all()

        if not entries:
            return "No entries in chat log."

        lines = []
        for entry in entries:
            header = f"[{entry['timestamp']}] {entry['node']} ({entry['agent']}) - {entry['role']}"
            lines.append(header)
            lines.append("-" * len(header))
            lines.append(entry['content'])
            lines.append("")

        return "\n".join(lines)


class NodeStatus:
    """
    Track execution status of graph nodes for visualization.

    Statuses:
    - pending: Node has not started
    - running: Node is currently executing
    - completed: Node has finished successfully
    - error: Node encountered an error
    """

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"

    def __init__(self, node_names: list[str]):
        """
        Initialize status tracker for given nodes.

        Args:
            node_names: List of node names to track
        """
        self._statuses: dict[str, str] = {name: self.PENDING for name in node_names}
        self._start_times: dict[str, Optional[datetime]] = {name: None for name in node_names}
        self._end_times: dict[str, Optional[datetime]] = {name: None for name in node_names}
        self._lock = threading.Lock()

    def set_running(self, node: str) -> None:
        """Mark a node as running and record start time."""
        with self._lock:
            self._statuses[node] = self.RUNNING
            self._start_times[node] = datetime.now()

    def set_completed(self, node: str) -> None:
        """Mark a node as completed and record end time."""
        with self._lock:
            self._statuses[node] = self.COMPLETED
            self._end_times[node] = datetime.now()

    def set_error(self, node: str) -> None:
        """Mark a node as having an error."""
        with self._lock:
            self._statuses[node] = self.ERROR
            self._end_times[node] = datetime.now()

    def get_status(self, node: str) -> str:
        """Get the status of a specific node."""
        with self._lock:
            return self._statuses.get(node, self.PENDING)

    def get_all_statuses(self) -> dict[str, str]:
        """Get statuses of all nodes."""
        with self._lock:
            return self._statuses.copy()

    def get_execution_time(self, node: str) -> Optional[float]:
        """
        Get execution time for a node in seconds.

        Returns None if node hasn't completed.
        """
        with self._lock:
            start = self._start_times.get(node)
            end = self._end_times.get(node)
            if start and end:
                return (end - start).total_seconds()
            elif start and self._statuses.get(node) == self.RUNNING:
                return (datetime.now() - start).total_seconds()
            return None

    def reset(self) -> None:
        """Reset all nodes to pending status."""
        with self._lock:
            for node in self._statuses:
                self._statuses[node] = self.PENDING
                self._start_times[node] = None
                self._end_times[node] = None

    def get_status_emoji(self, node: str) -> str:
        """Get status emoji for display."""
        status = self.get_status(node)
        emoji_map = {
            self.PENDING: "⏳",
            self.RUNNING: "🔄",
            self.COMPLETED: "✅",
            self.ERROR: "❌"
        }
        return emoji_map.get(status, "❓")
