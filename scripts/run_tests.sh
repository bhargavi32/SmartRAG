#!/bin/bash
# RAGWorks Test Runner

echo "🧪 Running RAGWorks tests..."

# Set test environment
export VECTOR_BACKEND=chroma
export CHROMA_DIR=.test_chroma

# Run tests
echo "Running pytest..."
python -m pytest tests/ -v

# Run linting
echo "Running flake8..."
flake8 src/ --max-line-length=127 --extend-ignore=E203,W503

echo "✅ Tests complete!"
