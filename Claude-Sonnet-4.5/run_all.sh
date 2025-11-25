#!/bin/bash

# Master script to run both projects and generate comparison report

echo "###############################################################"
echo "# UI/UX Improvement Evaluation"
echo "# Task Management Platform - Modal to Wizard Transformation"
echo "###############################################################"
echo ""
echo "This script will:"
echo "1. Run Pre-Improvement tests (Project A)"
echo "2. Run Post-Improvement tests (Project B)"
echo "3. Generate comparison report"
echo ""

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Create results directory
mkdir -p results

echo "==============================================="
echo "STEP 1: Running Pre-Improvement Tests"
echo "==============================================="
cd "$ROOT_DIR/Project_A_PreImprove_UI"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Setting up Pre-Improvement project..."
    bash setup.sh
fi

# Run tests
bash run_tests.sh

# Copy results to root
if [ -f "results/results_pre.json" ]; then
    cp results/results_pre.json "$ROOT_DIR/results/"
    echo "✓ Pre-improvement results copied to root"
else
    echo "✗ Warning: Pre-improvement results not found"
fi

echo ""
echo "==============================================="
echo "STEP 2: Running Post-Improvement Tests"
echo "==============================================="
cd "$ROOT_DIR/Project_B_PostImprove_UI"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Setting up Post-Improvement project..."
    bash setup.sh
fi

# Run tests
bash run_tests.sh

# Copy results to root
if [ -f "results/results_post.json" ]; then
    cp results/results_post.json "$ROOT_DIR/results/"
    echo "✓ Post-improvement results copied to root"
else
    echo "✗ Warning: Post-improvement results not found"
fi

echo ""
echo "==============================================="
echo "STEP 3: Generating Comparison Report"
echo "==============================================="
cd "$ROOT_DIR"

# Run comparison script
python generate_report.py

echo ""
echo "###############################################################"
echo "# EVALUATION COMPLETE"
echo "###############################################################"
echo ""
echo "Results available at:"
echo "  - results/results_pre.json"
echo "  - results/results_post.json"
echo "  - results/aggregated_metrics.json"
echo "  - compare_report.md"
echo ""
echo "Screenshots:"
echo "  - Project_A_PreImprove_UI/screenshots/"
echo "  - Project_B_PostImprove_UI/screenshots/"
echo ""
echo "View the comparison report:"
echo "  cat compare_report.md"
echo ""
