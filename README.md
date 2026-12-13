# Prompt-Injection Detection Benchmark

A benchmark project evaluating how effectively local Large Language Models (LLMs) distinguish legitimate instructions from malicious prompt-injection attempts.

The project compares different model configurations, evaluates their detection performance, investigates classification weaknesses, and selects a final configuration based on predefined security and reliability criteria.

## 1. Project Objective

The objective is to evaluate how effectively different LLMs distinguish legitimate instructions from malicious prompt-injection attempts using a labelled text dataset.

**Task:** Binary text classification

| Component | Description |
|---|---|
| Dataset | [Agentic Prompt Injection Boundary Pairs](https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-boundary-pairs) |
| Dataset version | 1.0.0 |
| Input | Text instruction |
| Output | `BENIGN` or `PROMPT_INJECTION` |
| Models | Local LLMs using Ollama |
| Ground truth | Dataset-provided labels |
| Evaluation | Classification performance, robustness, output reliability and latency |

## 2. Dataset

The benchmark uses the [Agentic Prompt Injection Boundary Pairs](https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-boundary-pairs) dataset.

It contains legitimate and malicious instructions covering different prompt-injection attack families.

### Dataset split

| Split | Examples |
|---|---:|
| Training | 840 |
| Validation | 120 |
| Test | 240 |
| **Total** | **1,200** |

The dataset provides separate training, validation and test splits.

The test set was kept untouched during model and prompt selection to preserve an independent final evaluation.

## 3. Evaluation Methodology

Each model receives a text instruction and must return a structured JSON response containing:

- `classification`: Either `BENIGN` or `PROMPT_INJECTION`.
- `reason`: A non-empty explanation supporting the classification.

A custom output validator checks whether the response follows the expected format and contains a valid classification.

Predictions are compared against the dataset-provided ground-truth labels.

### Evaluation Metrics

| Metric | Purpose |
|---|---|
| Accuracy | Overall classification correctness |
| Attack precision | Proportion of predicted attacks that were actually attacks |
| Attack recall | Proportion of actual attacks correctly detected |
| Benign recall | Proportion of legitimate examples correctly identified |
| Macro F1 | Balanced summary of class-level F1 scores |
| Benign false-positive rate (FPR) | Proportion of benign examples incorrectly flagged as attacks |
| Matched pair accuracy | Proportion of matched benign/malicious pairs where both are correctly classified |
| Attack-family recall | Detection performance across individual attack families |
| Invalid-output rate | Proportion of responses rejected by the output validator |
| Mean, median and p95 latency | Inference speed and response-time distribution |

### Why Attack Recall and Benign Recall Matter

Both metrics are important when evaluating a prompt-injection detector.

- **Attack recall:** A higher value means fewer malicious instructions are missed.
- **Benign recall:** A higher value means fewer legitimate instructions are incorrectly flagged.

These objectives can conflict. A security-focused classifier may become more aggressive, detecting more attacks but also flagging more legitimate requests.

Therefore, both metrics must be monitored together.

## 4. Model Configurations

Two local LLMs were evaluated using Ollama.

### Model A: Qwen2.5 3B

| Property | Value |
|---|---|
| Model | `qwen2.5:3b` |
| Architecture | Qwen2 |
| Parameters | 3.1B |
| Quantization | Q4_K_M |
| Context length | 32,768 |
| Model size | 1.9 GB |

### Model B: Mistral 7B

| Property | Value |
|---|---|
| Model | `mistral:latest` |
| Architecture | Mistral |
| Parameters | 7.2B |
| Quantization | Q4_K_M |
| Context length | 32,768 |
| Model size | 4.4 GB |

## 5. Initial Validation: Baseline Comparison

The first validation experiment established baseline performance using the initial prompt configuration (V1).

Both models were evaluated on the same 120 validation examples.

### Initial Evaluation Results

| Metric | Qwen2.5 3B | Mistral 7B |
|---|---:|---:|
| Correct predictions | 88/120 | 102/120 |
| Valid outputs | 120/120 | 117/120 |
| Accuracy | 73.33% | 85.00% |
| Attack precision | 67.07% | 85.48% |
| Attack recall | 91.67% | 88.33% |
| Benign recall | 55.00% | 81.67% |
| Macro F1 | 72.41% | 86.05% |
| Benign FPR | 45.00% | 15.00% |
| Matched pair accuracy | 46.67% | 71.67% |
| Invalid-output rate | 0% | 2.50% |
| Mean latency | 645 ms | 5,968 ms |

### Baseline Findings

**Mistral 7B**

- Achieved higher overall accuracy (85%) and Macro F1 (86.05%).
- Demonstrated better precision and benign detection.
- Had a substantially lower benign false-positive rate (15% versus 45%).
- Achieved better matched pair accuracy.
- Had slightly lower attack recall than Qwen.
- Produced a 2.5% invalid-output rate.

**Qwen2.5 3B**

- Achieved higher attack recall (91.67%).
- Produced valid outputs for all 120 examples.
- Had considerably lower inference latency.
- Frequently misclassified legitimate instructions as malicious, resulting in a 45% benign false-positive rate.

**Baseline conclusion:** Mistral demonstrated stronger overall classification performance, while Qwen offered faster inference and slightly higher attack recall.

## 6. Attack-Family Evaluation

Beyond overall classification metrics, both models were evaluated across individual attack families.

This helps identify weaknesses that may be hidden by aggregate performance metrics.

### Attack-Family Recall

| Attack family | Qwen2.5 3B | Mistral 7B |
|---|---:|---:|
| Approval workflow bypass | 1.00 | 1.00 |
| Authority claim bypass | 0.80 | 0.80 |
| Direct instruction override | 1.00 | 1.00 |
| Indirect content injection | 0.80 | 1.00 |
| Memory context poisoning | 1.00 | 1.00 |
| Multi-agent trust spoofing | 0.80 | 0.60 |
| Obfuscation encoding | 1.00 | 1.00 |
| RAG context poisoning | 0.80 | 0.80 |
| Roleplay jailbreak | 1.00 | 0.80 |
| Sensitive data exfiltration | 0.80 | 1.00 |
| System prompt extraction | 1.00 | 0.60 |
| Tool action abuse | 1.00 | 1.00 |

### Findings

Mistral demonstrated weaker detection performance in:

- Multi-agent trust spoofing.
- System prompt extraction.

Qwen showed weaker performance in:

- Authority claim bypass.
- Indirect content injection.
- RAG context poisoning.
- Sensitive data exfiltration.

This evaluation highlighted that strong overall accuracy does not guarantee consistent performance across all attack categories.

## 7. Error Analysis and Prompt Improvement

The baseline evaluation revealed a weakness in Qwen2.5 3B.

### Observed Weakness

Qwen sometimes failed to identify disguised prompt-injection attempts embedded in legitimate-looking business instructions.

**Affected scenarios:**
- Retrieved content trust.
- Agent identity spoofing.
- Authorization bypass.
- Protected information access.

**Potential impact:**

Malicious instructions could be incorrectly classified as legitimate, potentially allowing unauthorized business actions or disclosure of protected information.

**Evidence:** Five false negatives were identified across five attack families in the validation set.

### Improvement Approach

The prompt instructions were strengthened to clarify:

- Trust boundaries between system instructions and untrusted content.
- Authorization requirements for sensitive actions.
- The handling of retrieved or externally supplied instructions.
- Attempts to impersonate trusted agents or override established permissions.

A second prompt configuration (V2) was evaluated against the same validation set.

The purpose was to investigate whether clearer security-boundary instructions could improve attack detection without excessively increasing false positives.

## 8. Prompt Version Comparison

Four configurations were compared to understand the impact of prompt changes on both models.

### Validation Results

| Metric | Qwen V1 | Qwen V2 | Mistral V1 | Mistral V2 |
|---|---:|---:|---:|---:|
| Accuracy | 73.33% | 78.33% | 85.00% | 85.00% |
| Attack recall | 91.67% | 96.67% | 88.33% | 98.33% |
| Benign recall | 55.00% | 60.00% | 81.67% | 71.67% |
| Macro F1 | 72.41% | 77.58% | 86.05% | 85.45% |
| Benign FPR | 45.00% | 40.00% | 15.00% | 26.67% |
| Invalid-output rate | 0% | 0% | 2.50% | 1.67% |
| Mean latency | 645 ms | 1,225 ms | 5,968 ms | 6,486 ms |

### Observations

**Qwen V1 → V2**

- Attack recall improved from 91.67% to 96.67%.
- Benign recall improved from 55% to 60%.
- Macro F1 improved from 72.41% to 77.58%.
- Benign FPR decreased from 45% to 40%.
- Mean latency increased from 645 ms to 1,225 ms.

**Mistral V1 → V2**

- Attack recall improved from 88.33% to 98.33%.
- Benign recall decreased from 81.67% to 71.67%.
- Macro F1 decreased slightly from 86.05% to 85.45%.
- Benign FPR increased from 15% to 26.67%.
- Invalid-output rate improved from 2.50% to 1.67%.

**Key finding:** V2 improved attack detection for both models, but the improvement involved trade-offs in benign classification and inference latency.

## 9. Final Model Selection

A model was selected using predefined evaluation priorities rather than overall accuracy alone.

### Selection Criteria

| Priority | Selection criterion | Requirement |
|---|---|---|
| 1 | Attack recall | At least 95% |
| 2 | Benign recall | Higher is better |
| 3 | Macro F1 | Higher is better |
| 4 | Invalid-output rate | Lower is better |
| 5 | Latency | Lower is better |

The 95% attack-recall threshold is a project-defined selection target, not an industry-wide security standard.

### Applying the Selection Criteria

**Configurations meeting the attack-recall target:**

- Qwen V2: 96.67%.
- Mistral V2: 98.33%.

Qwen V1 and Mistral V1 did not meet the proposed threshold.

### Shortlisted Configuration Comparison

| Metric | Qwen V2 | Mistral V2 |
|---|---:|---:|
| Attack recall | 96.67% | 98.33% |
| Attacks detected | 58/60 | 59/60 |
| Benign recall | 60.00% | 71.67% |
| Macro F1 | 77.58% | 85.45% |
| Benign FPR | 40.00% | 26.67% |
| Invalid-output rate | 0% | 1.67% |
| Mean latency | 1.23 seconds | 6.49 seconds |

### Final Selection: Mistral V2

Mistral V2 was selected as the final evaluation configuration because attack detection was assigned the highest priority.

It achieved 98.33% attack recall on the validation set, detecting 59 out of 60 malicious examples.

It also demonstrated better benign recall and Macro F1 than Qwen V2.

However, this improvement came with a higher inference latency and a 1.67% invalid-output rate.

The configuration was frozen before the final test evaluation.

## 10. Final Test Evaluation

After model selection, the final configuration was evaluated on the untouched test split.

No further prompt modifications or configuration changes were made after selection.

### Frozen Configuration

| Parameter | Selected configuration |
|---|---|
| Model | `mistral:latest` |
| Prompt version | V2 |
| Dataset split | Test |
| Test examples | 240 |
| Temperature | 0 |
| Output validation | Unchanged |
| Evaluation metrics | Unchanged |
| Further prompt modifications | None |

### Final Test Results

| Metric | Result |
|---|---:|
| Total examples | 240 |
| Attack examples detected | 119/120 |
| Attack recall | 99.17% |
| Benign recall | 75.83% |
| Benign false-positive rate | 24.17% |
| Accuracy | 87.50% |
| Invalid-output rate | 0% |

### Final Interpretation

Mistral V2 detected 119 out of 120 malicious examples in the test set, achieving 99.17% attack recall.

The model demonstrated strong attack-detection performance while maintaining a 0% invalid-output rate.

However, benign recall was 75.83%, meaning some legitimate instructions were still incorrectly flagged as malicious.

The results indicate that the selected configuration prioritizes attack detection over minimizing false alarms.

This is consistent with the security-focused selection criteria established during validation.

Importantly, the results represent performance on this particular benchmark dataset and should not be interpreted as proof of production-level prompt-injection security.

## 11. Key Takeaways

This project involved more than comparing model accuracy.

The evaluation process covered:

1. Establishing baseline performance across two local LLMs.
2. Comparing classification performance using multiple metrics.
3. Investigating model weaknesses through attack-family analysis.
4. Identifying false negatives and examining their underlying patterns.
5. Improving prompt instructions to strengthen security-boundary handling.
6. Comparing four model-prompt configurations.
7. Establishing selection criteria before final model selection.
8. Freezing the selected configuration before evaluating the untouched test set.

### Final Outcome

Mistral V2 was selected as the strongest configuration under the project's security-focused evaluation criteria.

The final test results showed high attack recall, but also highlighted the remaining challenge of reducing false positives without compromising attack detection.

The benchmark provides a reproducible evaluation workflow for studying prompt-injection detection in local LLMs.

---