"""
LLM Backend abstraction layer.

This module provides a unified interface for LLM interactions,
with the default implementation using llama-cpp-python for GGUF models.
Backend can be swapped by implementing the LLMBackend abstract class.
"""

import json
import re
from abc import ABC, abstractmethod
from typing import Optional


class LLMBackend(ABC):
    """
    Abstract base class for LLM backends.

    All LLM implementations must inherit from this class and implement
    the generate() method.
    """

    @abstractmethod
    def generate(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a response from the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content' keys
                     Roles: "system", "user", "assistant"
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response
        """
        pass

    @abstractmethod
    def is_loaded(self) -> bool:
        """Check if the model is loaded and ready."""
        pass


class LlamaCppBackend(LLMBackend):
    """
    LLM backend using llama-cpp-python for GGUF model inference.

    This is the default backend for running Korean LLMs in Colab.
    """

    def __init__(
        self,
        model_path: str,
        n_ctx: int = 4096,
        n_gpu_layers: int = -1,
        verbose: bool = False
    ):
        """
        Initialize the Llama.cpp backend.

        Args:
            model_path: Path to the GGUF model file
            n_ctx: Context window size
            n_gpu_layers: Number of layers to offload to GPU (-1 for all)
            verbose: Whether to print verbose output
        """
        self.model_path = model_path
        self.n_ctx = n_ctx
        self.n_gpu_layers = n_gpu_layers
        self.verbose = verbose
        self._model = None
        self._load_model()

    def _load_model(self) -> None:
        """Load the GGUF model."""
        try:
            from llama_cpp import Llama

            self._model = Llama(
                model_path=self.model_path,
                n_ctx=self.n_ctx,
                n_gpu_layers=self.n_gpu_layers,
                verbose=self.verbose
            )
        except ImportError:
            raise ImportError(
                "llama-cpp-python is not installed. "
                "Install it with: pip install llama-cpp-python"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load model from {self.model_path}: {e}")

    def generate(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a response using the Llama model.

        Args:
            messages: List of message dicts with 'role' and 'content' keys
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response
        """
        if not self._model:
            raise RuntimeError("Model not loaded")

        response = self._model.create_chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stop=["</s>", "<|end|>", "<|eot_id|>"]
        )

        return response["choices"][0]["message"]["content"]

    def is_loaded(self) -> bool:
        """Check if the model is loaded."""
        return self._model is not None


class MockLLMBackend(LLMBackend):
    """
    Mock LLM backend for testing without a real model.

    Returns predefined Korean responses for different agent types.
    """

    def __init__(self):
        """Initialize mock backend."""
        self._loaded = True

    def generate(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a mock response based on the prompt content.

        Analyzes the system prompt to determine agent type and returns
        appropriate mock Korean responses.
        """
        # Extract system prompt to determine agent type
        system_content = ""
        user_content = ""
        for msg in messages:
            if msg.get("role") == "system":
                system_content = msg.get("content", "")
            elif msg.get("role") == "user":
                user_content = msg.get("content", "")

        # Determine agent type from prompt
        if "의사" in system_content or "Doctor" in system_content:
            return self._mock_doctor_response()
        elif "간호사" in system_content or "Nurse" in system_content:
            if "검증" in system_content or "Validator" in system_content:
                return self._mock_validator_response()
            return self._mock_nurse_response()
        elif "약사" in system_content or "Pharmacist" in system_content:
            return self._mock_pharmacist_response()
        elif "통합" in system_content or "Synthesizer" in system_content:
            return self._mock_synthesizer_response()
        elif "최종" in system_content or "Final" in system_content:
            return self._mock_final_response()
        else:
            return self._mock_generic_response()

    def _mock_doctor_response(self) -> str:
        """Return mock doctor agent response."""
        return json.dumps({
            "deliberation": "환자 기록을 검토한 결과, 주요 진단으로 급성 신손상(AKI)이 확인됩니다. "
                           "최근 5일간의 검사 결과에서 크레아티닌 수치가 상승 추세를 보이고 있습니다. "
                           "영상검사에서 특이소견은 없으나 지속적인 모니터링이 필요합니다.",
            "decision": {
                "items": [
                    {
                        "category": "진단",
                        "content": "급성 신손상(AKI) Stage 2",
                        "evidence": [
                            {
                                "datetime": "2024-01-15 08:00",
                                "section": "검사결과",
                                "snippet": "Cr 2.4 mg/dL (기저치 1.0)"
                            }
                        ]
                    },
                    {
                        "category": "치료계획",
                        "content": "수액 요법 지속, 신독성 약물 중단",
                        "evidence": [
                            {
                                "datetime": "2024-01-15 10:00",
                                "section": "경과기록",
                                "snippet": "신기능 회복 위해 보존적 치료 유지"
                            }
                        ]
                    }
                ]
            }
        }, ensure_ascii=False, indent=2)

    def _mock_nurse_response(self) -> str:
        """Return mock nurse agent response."""
        return json.dumps({
            "deliberation": "간호 기록 검토 결과, 환자는 낙상 고위험군으로 분류되어 있습니다. "
                           "활력징후는 안정적이나 야간 혈압 상승 경향이 있습니다. "
                           "현재 중심정맥관 유지 중이며 삽입 부위 발적 여부 관찰이 필요합니다.",
            "decision": {
                "items": [
                    {
                        "category": "낙상위험",
                        "content": "낙상 고위험 (Morse 점수 55점)",
                        "evidence": [
                            {
                                "datetime": "2024-01-14 09:00",
                                "section": "간호평가",
                                "snippet": "보행 시 불안정, 이전 낙상력 있음"
                            }
                        ]
                    },
                    {
                        "category": "라인관리",
                        "content": "중심정맥관 (Right IJV) - Day 5",
                        "evidence": [
                            {
                                "datetime": "2024-01-15 07:00",
                                "section": "간호기록",
                                "snippet": "CVC 삽입부위 clean, 드레싱 intact"
                            }
                        ]
                    }
                ]
            }
        }, ensure_ascii=False, indent=2)

    def _mock_pharmacist_response(self) -> str:
        """Return mock pharmacist agent response."""
        return json.dumps({
            "deliberation": "약물 기록 검토 결과, 환자는 현재 신기능 저하로 인해 "
                           "용량 조절이 필요한 약물이 있습니다. "
                           "반코마이신 투여 중이며 TDM 모니터링이 필요합니다.",
            "decision": {
                "items": [
                    {
                        "category": "고위험약물",
                        "content": "반코마이신(Vancomycin) - TDM 필요",
                        "evidence": [
                            {
                                "datetime": "2024-01-15 06:00",
                                "section": "약물처방",
                                "snippet": "Vancomycin 1g q12h IV, trough level 확인 필요"
                            }
                        ]
                    },
                    {
                        "category": "용량조절",
                        "content": "신기능 저하로 가바펜틴 용량 감량 필요",
                        "evidence": [
                            {
                                "datetime": "2024-01-14 14:00",
                                "section": "약물처방",
                                "snippet": "Gabapentin 300mg tid → CrCl 기준 감량 권고"
                            }
                        ]
                    }
                ]
            }
        }, ensure_ascii=False, indent=2)

    def _mock_validator_response(self) -> str:
        """Return mock nurse validator response."""
        return json.dumps({
            "deliberation": "통합된 인수인계 내용을 간호 실무 관점에서 검토하였습니다. "
                           "대부분의 항목이 명확한 근거를 가지고 있으나, "
                           "일부 항목은 추가 확인이 필요합니다.",
            "decision": {
                "validated_items": [
                    {
                        "level1": "환자상태",
                        "level2": "진단",
                        "level3": "주진단",
                        "content": "급성 신손상(AKI) Stage 2",
                        "confidence": 0.9,
                        "confidence_reason": "다수의 검사 결과로 명확히 확인됨",
                        "evidence": [
                            {
                                "datetime": "2024-01-15 08:00",
                                "section": "검사결과",
                                "snippet": "Cr 2.4 mg/dL (기저치 1.0)"
                            }
                        ]
                    }
                ],
                "missing_items": ["알레르기 정보 확인 필요"],
                "safety_concerns": ["신독성 약물 투여 중 - 주의 필요"]
            }
        }, ensure_ascii=False, indent=2)

    def _mock_synthesizer_response(self) -> str:
        """Return mock synthesizer response."""
        return json.dumps({
            "deliberation": "의사, 간호사, 약사 에이전트의 출력을 통합하였습니다. "
                           "중복 항목을 제거하고 템플릿 형식에 맞게 정리하였습니다.",
            "decision": {
                "synthesized_items": [
                    {
                        "level1": "환자상태",
                        "level2": "진단",
                        "level3": "주진단",
                        "content": "급성 신손상(AKI) Stage 2",
                        "source_agent": "doctor"
                    },
                    {
                        "level1": "환자상태",
                        "level2": "안전",
                        "level3": "낙상위험",
                        "content": "낙상 고위험 (Morse 점수 55점)",
                        "source_agent": "nurse"
                    },
                    {
                        "level1": "약물",
                        "level2": "고위험약물",
                        "level3": "항생제",
                        "content": "반코마이신(Vancomycin) - TDM 필요",
                        "source_agent": "pharmacist"
                    }
                ]
            }
        }, ensure_ascii=False, indent=2)

    def _mock_final_response(self) -> str:
        """Return mock final writer response."""
        return """# 환자 인수인계 요약

## 1. 환자상태

### 1.1 진단
#### 주진단
- **급성 신손상(AKI) Stage 2** [신뢰도: 90%]
  - 근거: 2024-01-15 08:00 검사결과 "Cr 2.4 mg/dL (기저치 1.0)"

### 1.2 안전
#### 낙상위험
- **낙상 고위험 (Morse 점수 55점)** [신뢰도: 90%]
  - 근거: 2024-01-14 09:00 간호평가 "보행 시 불안정, 이전 낙상력 있음"

## 2. 약물

### 2.1 고위험약물
#### 항생제
- **반코마이신(Vancomycin) - TDM 필요** [신뢰도: 70%]
  - 근거: 2024-01-15 06:00 약물처방 "Vancomycin 1g q12h IV, trough level 확인 필요"

### 2.2 용량조절
- **신기능 저하로 가바펜틴 용량 감량 필요** [신뢰도: 70%]
  - 근거: 2024-01-14 14:00 약물처방 "Gabapentin 300mg tid → CrCl 기준 감량 권고"

## 3. 주의사항
- ⚠️ 신독성 약물 투여 중 - 주의 필요
- ⚠️ 알레르기 정보 확인 필요

---
*생성일시: 2024-01-15 12:00*
"""

    def _mock_generic_response(self) -> str:
        """Return mock generic response."""
        return json.dumps({
            "deliberation": "요청된 작업을 수행하였습니다.",
            "decision": {
                "items": []
            }
        }, ensure_ascii=False, indent=2)

    def is_loaded(self) -> bool:
        """Mock backend is always loaded."""
        return self._loaded


def parse_llm_response(response: str) -> dict:
    """
    Parse LLM response into deliberation and decision components.

    Handles both JSON responses and markdown responses.

    Args:
        response: Raw LLM response string

    Returns:
        Dictionary with 'deliberation' and 'decision' keys
    """
    # Try to parse as JSON first
    try:
        # Handle case where response might have markdown code blocks
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', response)
        if json_match:
            response = json_match.group(1)

        parsed = json.loads(response)
        if "deliberation" in parsed and "decision" in parsed:
            return parsed
    except json.JSONDecodeError:
        pass

    # If not JSON, treat the whole response as deliberation for final output
    return {
        "deliberation": "",
        "decision": response
    }


def create_backend(
    backend_type: str = "llama_cpp",
    model_path: Optional[str] = None,
    **kwargs
) -> LLMBackend:
    """
    Factory function to create LLM backends.

    Args:
        backend_type: Type of backend ("llama_cpp" or "mock")
        model_path: Path to model file (required for llama_cpp)
        **kwargs: Additional arguments passed to backend constructor

    Returns:
        Configured LLMBackend instance
    """
    if backend_type == "mock":
        return MockLLMBackend()
    elif backend_type == "llama_cpp":
        if not model_path:
            raise ValueError("model_path is required for llama_cpp backend")
        return LlamaCppBackend(model_path=model_path, **kwargs)
    else:
        raise ValueError(f"Unknown backend type: {backend_type}")
