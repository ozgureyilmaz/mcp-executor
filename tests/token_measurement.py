"""
Token Usage Measurement Framework for MCP Sandbox

This module provides utilities to measure and compare token usage
with and without the MCP sandbox.
"""

import json
import time
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import tiktoken


@dataclass
class TokenMetrics:
    """Metrics for a single interaction."""
    timestamp: str
    task_id: str
    approach: str  # "with_sandbox" or "without_sandbox"
    
    # Token counts
    input_tokens: int
    output_tokens: int
    total_tokens: int
    
    # Interaction metrics
    num_turns: int  # Number of back-and-forth exchanges
    success: bool  # Whether task completed successfully
    time_elapsed: float  # Seconds
    
    # Task-specific
    task_description: str
    error_count: int = 0
    retry_count: int = 0
    
    def to_dict(self) -> Dict:
        return asdict(self)


class TokenCounter:
    """Count tokens using tiktoken (OpenAI's tokenizer)."""
    
    def __init__(self, model: str = "gpt-4"):
        """
        Initialize the token counter.
        
        Args:
            model: Model name (e.g., "gpt-4", "gpt-3.5-turbo")
        """
        # Map model names to tiktoken encodings
        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback to cl100k_base (used by gpt-4 and gpt-3.5-turbo)
            self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.encoding.encode(text))
    
    def count_messages(self, messages: List[Dict[str, str]]) -> int:
        """
        Count tokens in a conversation.
        
        Args:
            messages: List of message dicts with "role" and "content"
        """
        num_tokens = 0
        for message in messages:
            # Every message follows <|start|>{role/name}\n{content}<|end|>\n
            num_tokens += 4
            for key, value in message.items():
                num_tokens += self.count(value)
        num_tokens += 2  # Every reply is primed with <|start|>assistant
        return num_tokens


class ExperimentRunner:
    """Run token usage experiments comparing sandbox vs non-sandbox approaches."""
    
    def __init__(self, output_file: str = "token_metrics.jsonl"):
        self.counter = TokenCounter()
        self.output_file = output_file
        self.metrics: List[TokenMetrics] = []
    
    def measure_interaction(
        self,
        task_id: str,
        task_description: str,
        approach: str,
        conversation: List[Dict[str, str]],
        success: bool,
        time_elapsed: float,
        error_count: int = 0
    ) -> TokenMetrics:
        """
        Measure token usage for a single interaction.
        
        Args:
            task_id: Unique identifier for the task
            task_description: Description of what the task does
            approach: "with_sandbox" or "without_sandbox"
            conversation: List of messages (user/assistant exchanges)
            success: Whether the task completed successfully
            time_elapsed: Time taken in seconds
            error_count: Number of errors encountered
            
        Returns:
            TokenMetrics object with all measurements
        """
        # Count tokens in conversation
        total_tokens = self.counter.count_messages(conversation)
        
        # Separate input and output tokens
        input_tokens = sum(
            self.counter.count_messages([msg])
            for msg in conversation
            if msg.get("role") == "user"
        )
        output_tokens = total_tokens - input_tokens
        
        # Count turns (user messages)
        num_turns = sum(1 for msg in conversation if msg.get("role") == "user")
        
        metrics = TokenMetrics(
            timestamp=datetime.now().isoformat(),
            task_id=task_id,
            approach=approach,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            num_turns=num_turns,
            success=success,
            time_elapsed=time_elapsed,
            task_description=task_description,
            error_count=error_count
        )
        
        self.metrics.append(metrics)
        self._save_metric(metrics)
        
        return metrics
    
    def _save_metric(self, metric: TokenMetrics):
        """Append metric to JSONL file."""
        with open(self.output_file, "a") as f:
            f.write(json.dumps(metric.to_dict()) + "\n")
    
    def get_summary(self) -> Dict[str, Any]:
        """Generate summary statistics."""
        if not self.metrics:
            return {}
        
        with_sandbox = [m for m in self.metrics if m.approach == "with_sandbox"]
        without_sandbox = [m for m in self.metrics if m.approach == "without_sandbox"]
        
        def calc_stats(metrics: List[TokenMetrics]) -> Dict:
            if not metrics:
                return {}
            
            return {
                "count": len(metrics),
                "avg_total_tokens": sum(m.total_tokens for m in metrics) / len(metrics),
                "avg_input_tokens": sum(m.input_tokens for m in metrics) / len(metrics),
                "avg_output_tokens": sum(m.output_tokens for m in metrics) / len(metrics),
                "avg_turns": sum(m.num_turns for m in metrics) / len(metrics),
                "success_rate": sum(m.success for m in metrics) / len(metrics),
                "avg_time": sum(m.time_elapsed for m in metrics) / len(metrics),
                "total_errors": sum(m.error_count for m in metrics)
            }
        
        summary = {
            "with_sandbox": calc_stats(with_sandbox),
            "without_sandbox": calc_stats(without_sandbox),
        }
        
        # Calculate efficiency gains
        if with_sandbox and without_sandbox:
            ws = summary["with_sandbox"]
            wos = summary["without_sandbox"]
            
            summary["comparison"] = {
                "token_reduction_pct": ((wos["avg_total_tokens"] - ws["avg_total_tokens"]) 
                                       / wos["avg_total_tokens"] * 100),
                "turn_reduction_pct": ((wos["avg_turns"] - ws["avg_turns"]) 
                                       / wos["avg_turns"] * 100),
                "success_improvement_pct": ((ws["success_rate"] - wos["success_rate"]) * 100),
                "time_savings_pct": ((wos["avg_time"] - ws["avg_time"]) 
                                    / wos["avg_time"] * 100)
            }
        
        return summary


# Example usage and test scenarios
BENCHMARK_TASKS = [
    {
        "id": "data_analysis_1",
        "description": "Load CSV, calculate statistics, create visualization",
        "complexity": "medium"
    },
    {
        "id": "file_processing_1",
        "description": "Read multiple files, process, and save results",
        "complexity": "low"
    },
    {
        "id": "debugging_1",
        "description": "Debug code with multiple iterations",
        "complexity": "high"
    },
    {
        "id": "package_install_1",
        "description": "Install package and use it for data processing",
        "complexity": "medium"
    },
    {
        "id": "iterative_dev_1",
        "description": "Develop function incrementally with testing",
        "complexity": "high"
    }
]


if __name__ == "__main__":
    # Example: Measure a simple interaction
    runner = ExperimentRunner("token_metrics.jsonl")
    
    # Simulate a conversation
    conversation = [
        {"role": "user", "content": "Load data from data.csv and show me the first 5 rows"},
        {"role": "assistant", "content": "I'll help you load and display the data..."},
        # Add more turns as needed
    ]
    
    metrics = runner.measure_interaction(
        task_id="example_1",
        task_description="Load and display CSV data",
        approach="with_sandbox",
        conversation=conversation,
        success=True,
        time_elapsed=2.5
    )
    
    print(f"Measured: {metrics.total_tokens} tokens")
    print(f"Summary: {json.dumps(runner.get_summary(), indent=2)}")
