#!/bin/bash

# Quick test runner script
# Usage: ./run_tests.sh [options]

set -e

echo "🧪 Running Test Suite for btl_vdhd"
echo "=================================="

# Parse arguments
VERBOSE="-v"
COVERAGE=""
SPECIFIC_TEST=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -q|--quiet)
            VERBOSE=""
            shift
            ;;
        -c|--coverage)
            COVERAGE="--cov=services --cov=models --cov-report=html --cov-report=term"
            shift
            ;;
        -t|--test)
            SPECIFIC_TEST="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: ./run_tests.sh [options]"
            echo ""
            echo "Options:"
            echo "  -q, --quiet       Run tests in quiet mode"
            echo "  -c, --coverage    Run with coverage report"
            echo "  -t, --test NAME   Run specific test (e.g., TestArxivFetcher)"
            echo "  -h, --help        Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Build pytest command
CMD="uv run pytest test/test.py"

if [ -n "$VERBOSE" ]; then
    CMD="$CMD $VERBOSE"
fi

if [ -n "$COVERAGE" ]; then
    CMD="$CMD $COVERAGE"
fi

if [ -n "$SPECIFIC_TEST" ]; then
    CMD="$CMD::$SPECIFIC_TEST"
fi

# Run tests
echo "Running: $CMD"
echo ""
eval $CMD

# Show summary
echo ""
echo "✅ Tests completed!"

if [ -n "$COVERAGE" ]; then
    echo "📊 Coverage report generated in htmlcov/index.html"
fi
