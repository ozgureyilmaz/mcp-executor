# Token Usage Measurement Framework

A comprehensive system for measuring and analyzing the impact of the MCP Sandbox on token usage and efficiency.

## 📋 Overview

This framework allows you to:
1. **Measure** token usage in controlled experiments
2. **Compare** efficiency with and without the sandbox
3. **Visualize** the impact through charts and graphs
4. **Generate** detailed reports for research and documentation

## 🎯 What We Measure

### Token Metrics
- **Input Tokens**: Tokens in user prompts and tool calls
- **Output Tokens**: Tokens in LLM responses
- **Total Tokens**: Combined token usage
- **Token Efficiency**: Tokens per completed task

### Efficiency Metrics
- **Conversation Turns**: Number of user-assistant exchanges
- **Success Rate**: Percentage of successful task completions
- **Time Elapsed**: Task completion time
- **Error Count**: Number of errors encountered

### Comparative Metrics
- **Token Reduction %**: How much the sandbox reduces token usage
- **Turn Reduction %**: Reduction in conversation exchanges
- **Success Improvement %**: Increase in first-attempt success
- **Time Savings %**: Reduction in completion time

## 🚀 Quick Start

### Prerequisites

Install required packages:

```bash
# Install dependencies
uv pip install tiktoken pandas matplotlib seaborn

# OR using pip
pip install tiktoken pandas matplotlib seaborn
```

### Running Experiments

1. **Run the simulation experiment**:
   ```bash
   cd tests/
   python run_token_experiment.py
   ```

2. **Analyze the results**:
   ```bash
   python analyze_results.py
   ```

3. **View the outputs**:
   - Check `experiments/TOKEN_ANALYSIS_REPORT.md` for the full report
   - See `experiments/plots/` for visualizations
   - Review `experiments/token_metrics.jsonl` for raw data

## 📊 Using Real Data

For more accurate measurements, use real Claude Desktop interactions:

### Method 1: Manual Measurement

```python
from token_measurement import ExperimentRunner

runner = ExperimentRunner("real_data.jsonl")

# After completing a task with sandbox
conversation = [
    {"role": "user", "content": "Your actual prompt"},
    {"role": "assistant", "content": "LLM response"},
    # ... more turns
]

metrics = runner.measure_interaction(
    task_id="real_task_1",
    task_description="Load CSV and create chart",
    approach="with_sandbox",
    conversation=conversation,
    success=True,
    time_elapsed=12.5
)
```

### Method 2: API Integration

If using the Anthropic API directly:

```python
import anthropic
from token_measurement import TokenCounter

client = anthropic.Anthropic(api_key="your-key")
counter = TokenCounter(model="claude-3-5-sonnet-20241022")

# Make API call
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    messages=[{"role": "user", "content": "Your prompt"}],
    tools=[...],  # Include MCP tools
    max_tokens=4096
)

# Extract token usage from response
input_tokens = response.usage.input_tokens
output_tokens = response.usage.output_tokens

print(f"Used {input_tokens + output_tokens} tokens")
```

### Method 3: Log File Analysis

Parse Claude Desktop logs to extract token usage:

```python
# Claude Desktop logs conversations
# You can parse these to get real token counts
# Location: ~/Library/Logs/Claude/
```

## 📈 Interpreting Results

### Token Reduction Percentage

**Positive values = Good!** The sandbox saves tokens.

```
Token Reduction = (Tokens_Without - Tokens_With) / Tokens_Without × 100%
```

Example:
- Without sandbox: 1500 tokens
- With sandbox: 900 tokens
- Reduction: (1500 - 900) / 1500 = **40% savings**

### What Different Results Mean

| Token Reduction | Interpretation |
|----------------|----------------|
| 30-50% | Excellent - Major efficiency gain |
| 15-30% | Good - Significant improvement |
| 5-15% | Moderate - Noticeable benefit |
| 0-5% | Minimal - Task may not benefit much |
| Negative | The task is simpler without sandbox |

### Turn Reduction

Each turn saved means:
- Less waiting time for users
- Fewer context switches
- Lower cognitive load

### Success Rate

Higher success with sandbox indicates:
- Better error handling
- Stateful execution benefits
- Automatic output capture value

## 🎨 Customizing Experiments

### Define Your Own Tasks

Edit `token_measurement.py`:

```python
BENCHMARK_TASKS = [
    {
        "id": "custom_task_1",
        "description": "Your task description",
        "complexity": "high"  # low, medium, high
    },
    # Add more tasks
]
```

### Create Custom Simulations

In `run_token_experiment.py`, add your conversation patterns:

```python
def simulate_task_with_sandbox(task: dict) -> dict:
    conversations = {
        "your_task_id": [
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."},
        ]
    }
    # ...
```

## 📊 Example Results

Based on our simulations, typical results show:

```
WITH SANDBOX:
  Avg Total Tokens: 650
  Avg Turns: 2.5
  Success Rate: 100%
  Avg Time: 8.2s

WITHOUT SANDBOX:
  Avg Total Tokens: 1,150
  Avg Turns: 4.2
  Success Rate: 95%
  Avg Time: 15.8s

IMPACT:
  Token Reduction: 43.5%
  Turn Reduction: 40.5%
  Success Improvement: 5.0%
  Time Savings: 48.1%
```

### Cost Implications

With Claude 3.5 Sonnet pricing (as of 2024):
- Input: $3 per 1M tokens
- Output: $15 per 1M tokens

**Example cost savings for 1000 tasks:**

Without sandbox:
- 1000 tasks × 1150 tokens = 1,150,000 tokens
- Approx cost: ~$10-15 (depending on input/output ratio)

With sandbox:
- 1000 tasks × 650 tokens = 650,000 tokens  
- Approx cost: ~$6-9
- **Savings: ~40% ($4-6 per 1000 tasks)**

## 🔬 Research Applications

### For Academic Papers

1. **Methodology Section**:
   - Describe the experimental setup
   - Reference the measurement framework
   - Explain task selection rationale

2. **Results Section**:
   - Include visualizations from `plots/`
   - Reference summary statistics
   - Show per-task comparisons

3. **Discussion**:
   - Analyze why certain tasks benefit more
   - Discuss implications for AI workflows
   - Compare to baseline approaches

### Statistical Analysis

The framework outputs data compatible with:
- T-tests (comparing means)
- ANOVA (multiple task types)
- Regression analysis (token usage predictors)

```python
import pandas as pd
from scipy import stats

# Load data
df = pd.read_json('experiments/token_metrics.jsonl', lines=True)

# T-test: Are token counts significantly different?
with_sandbox = df[df['approach'] == 'with_sandbox']['total_tokens']
without_sandbox = df[df['approach'] == 'without_sandbox']['total_tokens']

t_stat, p_value = stats.ttest_ind(with_sandbox, without_sandbox)
print(f"T-test: t={t_stat:.3f}, p={p_value:.4f}")

# Effect size (Cohen's d)
mean_diff = without_sandbox.mean() - with_sandbox.mean()
pooled_std = ((with_sandbox.std()**2 + without_sandbox.std()**2) / 2) ** 0.5
cohens_d = mean_diff / pooled_std
print(f"Cohen's d: {cohens_d:.3f}")
```

## 📁 File Structure

```
tests/
├── token_measurement.py      # Core measurement framework
├── run_token_experiment.py   # Experiment runner
├── analyze_results.py        # Analysis and visualization
└── TOKEN_MEASUREMENT_README.md  # This file

experiments/                  # Generated outputs
├── token_metrics.jsonl      # Raw measurement data
├── summary.json             # Aggregated statistics
├── TOKEN_ANALYSIS_REPORT.md # Detailed report
└── plots/                   # Visualizations
    ├── 1_token_comparison.png
    ├── 2_efficiency_metrics.png
    ├── 3_per_task_comparison.png
    └── 4_token_savings.png
```

## 🤝 Contributing

To add new measurement capabilities:

1. **New metrics**: Add fields to `TokenMetrics` dataclass
2. **New visualizations**: Add functions to `analyze_results.py`
3. **New tasks**: Update `BENCHMARK_TASKS` in `token_measurement.py`

## 📚 References

- [tiktoken](https://github.com/openai/tiktoken) - OpenAI's token counting library
- [Model Context Protocol](https://modelcontextprotocol.io/) - MCP documentation
- [Anthropic API](https://docs.anthropic.com/) - Claude API documentation

## ⚠️ Important Notes

1. **Token Counting Accuracy**: 
   - We use `tiktoken` which is designed for OpenAI models
   - Claude uses a similar tokenizer, but counts may vary slightly
   - For exact Claude counts, use the API's reported token usage

2. **Simulation vs Reality**:
   - Simulated conversations approximate real usage
   - For precise measurements, use real Claude Desktop interactions
   - Results may vary based on task complexity and user behavior

3. **Baseline Comparison**:
   - "Without sandbox" assumes manual code execution
   - Real speedup depends on user's manual execution speed
   - Token counts don't include user typing time

## 📧 Questions?

For issues or questions about the measurement framework, please open an issue in the repository.
