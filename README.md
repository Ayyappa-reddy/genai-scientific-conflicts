# Assignment 1: Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI (Winter Semester 2026/27)  
**Author:** Ayyappa Reddy Yannam  
**Deadline:** Monday, 7 December 2026, 23:59  

## Overview

This repository contains the code, gold-label reference answers, generated model outputs, and report for **Assignment 1**, which evaluates two prompting strategies (`strategy1_zeroshot` and `strategy2_contrastive`) using `gemini-3.8-flash` across three pairs of scientific papers:

1. **`yannam-pair1`**: *Neural Collaborative Filtering* (He et al., 2017) vs. *Neural Collaborative Filtering vs. Matrix Factorization Revisited* (Rendle et al., 2020)
2. **`yannam-pair2`**: *Are Sixteen Heads Really Better than One?* (Michel et al., 2019) vs. *Attention Is All You Need* (Vaswani et al., 2017)
3. **`yannam-pair3`**: *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models* (Wei et al., 2023) vs. *Larger Language Models Don't Care How You Think: Why Chain-of-Thought Prompting Fails in Subjective Tasks* (Chochlakis et al., 2024)

## Repository Structure

```text
genai-scientific-conflicts/
├── data/
│   └── paper_inputs.json          # Input abstracts and key findings for all three pairs
├── gold_labels/
│   ├── yannam-pair1.json          # Reference conflict label and evidence for pair 1
│   ├── yannam-pair2.json          # Reference conflict label and evidence for pair 2
│   └── yannam-pair3.json          # Reference conflict label and evidence for pair 3
├── outputs/
│   ├── yannam-pair1_strategy1_zeroshot.json
│   ├── yannam-pair1_strategy2_contrastive.json
│   ├── yannam-pair2_strategy1_zeroshot.json
│   ├── yannam-pair2_strategy2_contrastive.json
│   ├── yannam-pair3_strategy1_zeroshot.json
│   └── yannam-pair3_strategy2_contrastive.json
├── report/
│   └── assignment1_report.pdf     # 2-page evaluation and failure analysis report
├── src/
│   └── run_prompts.py             # Script running both strategies via google-genai SDK
└── README.md