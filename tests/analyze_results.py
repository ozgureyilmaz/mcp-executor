"""
Analyze and visualize token usage experiment results.

This script loads the experimental data and creates visualizations
showing the impact of the MCP sandbox on token efficiency.
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def load_metrics(filepath: str = "experiments/token_metrics.jsonl") -> pd.DataFrame:
    """Load metrics from JSONL file into a DataFrame."""
    metrics = []
    with open(filepath, 'r') as f:
        for line in f:
            metrics.append(json.loads(line))
    return pd.DataFrame(metrics)


def create_visualizations(df: pd.DataFrame, output_dir: str = "experiments/plots"):
    """Create comprehensive visualizations of the experiment results."""
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 6)
    
    # 1. Token Usage Comparison
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Total tokens by approach
    ax1 = axes[0]
    comparison = df.groupby('approach')['total_tokens'].mean()
    colors = ['#2ecc71', '#e74c3c']
    comparison.plot(kind='bar', ax=ax1, color=colors, edgecolor='black', alpha=0.8)
    ax1.set_title('Average Total Tokens Used', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Tokens', fontsize=12)
    ax1.set_xlabel('Approach', fontsize=12)
    ax1.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    
    # Add value labels on bars
    for container in ax1.containers:
        ax1.bar_label(container, fmt='%.0f')
    
    # Token breakdown (input vs output)
    ax2 = axes[1]
    token_breakdown = df.groupby('approach')[['input_tokens', 'output_tokens']].mean()
    token_breakdown.plot(kind='bar', stacked=True, ax=ax2, color=['#3498db', '#9b59b6'], 
                         edgecolor='black', alpha=0.8)
    ax2.set_title('Token Breakdown: Input vs Output', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Tokens', fontsize=12)
    ax2.set_xlabel('Approach', fontsize=12)
    ax2.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    ax2.legend(['Input Tokens', 'Output Tokens'], loc='upper right')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/1_token_comparison.png", dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_dir}/1_token_comparison.png")
    plt.close()
    
    # 2. Efficiency Metrics
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Number of turns
    ax1 = axes[0, 0]
    turns_comp = df.groupby('approach')['num_turns'].mean()
    turns_comp.plot(kind='bar', ax=ax1, color=['#2ecc71', '#e74c3c'], 
                    edgecolor='black', alpha=0.8)
    ax1.set_title('Average Conversation Turns', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Number of Turns', fontsize=10)
    ax1.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    for container in ax1.containers:
        ax1.bar_label(container, fmt='%.1f')
    
    # Success rate
    ax2 = axes[0, 1]
    success_comp = df.groupby('approach')['success'].mean() * 100
    success_comp.plot(kind='bar', ax=ax2, color=['#2ecc71', '#e74c3c'], 
                      edgecolor='black', alpha=0.8)
    ax2.set_title('Success Rate', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Success Rate (%)', fontsize=10)
    ax2.set_ylim([0, 105])
    ax2.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    for container in ax2.containers:
        ax2.bar_label(container, fmt='%.0f%%')
    
    # Time elapsed
    ax3 = axes[1, 0]
    time_comp = df.groupby('approach')['time_elapsed'].mean()
    time_comp.plot(kind='bar', ax=ax3, color=['#2ecc71', '#e74c3c'], 
                   edgecolor='black', alpha=0.8)
    ax3.set_title('Average Time Elapsed', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Time (seconds)', fontsize=10)
    ax3.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    for container in ax3.containers:
        ax3.bar_label(container, fmt='%.1fs')
    
    # Errors
    ax4 = axes[1, 1]
    error_comp = df.groupby('approach')['error_count'].sum()
    error_comp.plot(kind='bar', ax=ax4, color=['#2ecc71', '#e74c3c'], 
                    edgecolor='black', alpha=0.8)
    ax4.set_title('Total Errors Encountered', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Error Count', fontsize=10)
    ax4.set_xticklabels(['With Sandbox', 'Without Sandbox'], rotation=0)
    for container in ax4.containers:
        ax4.bar_label(container, fmt='%.0f')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/2_efficiency_metrics.png", dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_dir}/2_efficiency_metrics.png")
    plt.close()
    
    # 3. Per-Task Comparison
    fig, ax = plt.subplots(figsize=(14, 6))
    
    task_comparison = df.pivot_table(
        values='total_tokens',
        index='task_id',
        columns='approach',
        aggfunc='mean'
    )
    
    x = range(len(task_comparison))
    width = 0.35
    
    with_sandbox = task_comparison['with_sandbox'].values
    without_sandbox = task_comparison['without_sandbox'].values
    
    ax.bar([i - width/2 for i in x], with_sandbox, width, 
           label='With Sandbox', color='#2ecc71', edgecolor='black', alpha=0.8)
    ax.bar([i + width/2 for i in x], without_sandbox, width, 
           label='Without Sandbox', color='#e74c3c', edgecolor='black', alpha=0.8)
    
    ax.set_title('Token Usage by Task', fontsize=14, fontweight='bold')
    ax.set_ylabel('Total Tokens', fontsize=12)
    ax.set_xlabel('Task', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(task_comparison.index, rotation=45, ha='right')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/3_per_task_comparison.png", dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_dir}/3_per_task_comparison.png")
    plt.close()
    
    # 4. Savings Analysis
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Calculate savings per task
    savings_data = []
    for task in task_comparison.index:
        with_val = task_comparison.loc[task, 'with_sandbox']
        without_val = task_comparison.loc[task, 'without_sandbox']
        savings = without_val - with_val
        savings_pct = (savings / without_val) * 100
        savings_data.append({
            'task': task,
            'savings_tokens': savings,
            'savings_pct': savings_pct
        })
    
    savings_df = pd.DataFrame(savings_data)
    
    colors = ['#2ecc71' if x > 0 else '#e74c3c' for x in savings_df['savings_pct']]
    ax.barh(savings_df['task'], savings_df['savings_pct'], color=colors, 
            edgecolor='black', alpha=0.8)
    
    ax.set_title('Token Savings by Task (%)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Savings (%)', fontsize=12)
    ax.set_ylabel('Task', fontsize=12)
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (idx, row) in enumerate(savings_df.iterrows()):
        ax.text(row['savings_pct'] + 1, i, f"{row['savings_pct']:.1f}%", 
                va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/4_token_savings.png", dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_dir}/4_token_savings.png")
    plt.close()


def generate_report(df: pd.DataFrame, summary_file: str = "experiments/summary.json"):
    """Generate a markdown report of the findings."""
    
    with open(summary_file, 'r') as f:
        summary = json.load(f)
    
    report = f"""# Token Usage Impact Analysis: MCP Sandbox

**Generated:** {pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")}

## Executive Summary

This report analyzes the impact of the MCP Sandbox on token usage and efficiency
across {len(df)} experimental trials covering {len(df['task_id'].unique())} different tasks.

## Key Findings

### With Sandbox
- **Average Tokens:** {summary['with_sandbox']['avg_total_tokens']:.0f}
- **Average Turns:** {summary['with_sandbox']['avg_turns']:.1f}
- **Success Rate:** {summary['with_sandbox']['success_rate']*100:.0f}%
- **Average Time:** {summary['with_sandbox']['avg_time']:.1f}s
- **Total Errors:** {summary['with_sandbox']['total_errors']}

### Without Sandbox
- **Average Tokens:** {summary['without_sandbox']['avg_total_tokens']:.0f}
- **Average Turns:** {summary['without_sandbox']['avg_turns']:.1f}
- **Success Rate:** {summary['without_sandbox']['success_rate']*100:.0f}%
- **Average Time:** {summary['without_sandbox']['avg_time']:.1f}s
- **Total Errors:** {summary['without_sandbox']['total_errors']}

## Impact Metrics

### Token Efficiency
**{summary['comparison']['token_reduction_pct']:.1f}%** reduction in token usage with the sandbox.

This represents a significant efficiency gain, as the sandbox enables:
- Direct code execution without explanation overhead
- Stateful execution reducing redundant setup code
- Automatic output capture reducing back-and-forth

### Conversation Efficiency
**{summary['comparison']['turn_reduction_pct']:.1f}%** reduction in conversation turns.

The sandbox reduces the need for:
- Manual code execution by the user
- Copy-pasting outputs back to the assistant
- Iterative debugging across multiple messages

### Time Savings
**{summary['comparison']['time_savings_pct']:.1f}%** reduction in task completion time.

### Success Rate
**{summary['comparison']['success_improvement_pct']:.1f}%** improvement in first-attempt success rate.

## Detailed Results

### Token Distribution

| Approach | Input Tokens | Output Tokens | Total Tokens |
|----------|--------------|---------------|--------------|
| With Sandbox | {summary['with_sandbox']['avg_input_tokens']:.0f} | {summary['with_sandbox']['avg_output_tokens']:.0f} | {summary['with_sandbox']['avg_total_tokens']:.0f} |
| Without Sandbox | {summary['without_sandbox']['avg_input_tokens']:.0f} | {summary['without_sandbox']['avg_output_tokens']:.0f} | {summary['without_sandbox']['avg_total_tokens']:.0f} |

### Per-Task Analysis

"""
    
    # Add per-task breakdown
    task_stats = df.groupby(['task_id', 'approach']).agg({
        'total_tokens': 'mean',
        'num_turns': 'mean',
        'success': 'mean'
    }).round(1)
    
    report += "\n" + task_stats.to_markdown() + "\n"
    
    report += """
## Conclusions

1. **Token Efficiency:** The MCP Sandbox significantly reduces token consumption by enabling
   direct execution and automatic output capture, eliminating verbose explanations and
   manual interaction steps.

2. **User Experience:** Fewer conversation turns mean faster task completion and less
   cognitive load on the user.

3. **Reliability:** Higher success rates indicate that stateful execution and automatic
   error handling improve task completion reliability.

4. **Cost Savings:** For API-based LLM usage, token reduction directly translates to
   cost savings proportional to the reduction percentage.

## Recommendations

1. Use the MCP Sandbox for:
   - Data analysis tasks
   - Iterative development workflows
   - File processing operations
   - Debugging scenarios

2. The sandbox provides the greatest benefit for:
   - Tasks requiring multiple execution steps
   - Stateful operations (variable persistence)
   - Visual outputs (plots, charts)

## Visualizations

See the `experiments/plots/` directory for detailed visualizations:
- `1_token_comparison.png` - Token usage comparison
- `2_efficiency_metrics.png` - Efficiency metrics dashboard
- `3_per_task_comparison.png` - Per-task token usage
- `4_token_savings.png` - Token savings by task
"""
    
    # Save report
    report_file = "experiments/TOKEN_ANALYSIS_REPORT.md"
    with open(report_file, 'w') as f:
        f.write(report)
    
    print(f"\n✓ Saved: {report_file}")
    return report


def main():
    """Run the analysis pipeline."""
    print("=" * 60)
    print("TOKEN USAGE ANALYSIS")
    print("=" * 60)
    
    # Load data
    print("\n📂 Loading experimental data...")
    df = load_metrics()
    print(f"   Loaded {len(df)} experimental trials")
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    create_visualizations(df)
    
    # Generate report
    print("\n📝 Generating analysis report...")
    report = generate_report(df)
    
    print("\n" + "=" * 60)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 60)
    print("\nOutput files:")
    print("  - experiments/token_metrics.jsonl (raw data)")
    print("  - experiments/summary.json (aggregated statistics)")
    print("  - experiments/TOKEN_ANALYSIS_REPORT.md (full report)")
    print("  - experiments/plots/*.png (visualizations)")


if __name__ == "__main__":
    main()
