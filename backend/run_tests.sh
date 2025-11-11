#!/bin/bash

# Genga Studio Backend - Test Runner Script
# This script provides convenient commands to run tests

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if pytest is installed
check_pytest() {
    if ! command -v pytest &> /dev/null; then
        print_error "pytest is not installed!"
        print_info "Install it with: pip install -r tests/requirements-test.txt"
        exit 1
    fi
}

# Show usage
show_usage() {
    echo "Genga Studio Backend - Test Runner"
    echo ""
    echo "Usage: ./run_tests.sh [command]"
    echo ""
    echo "Commands:"
    echo "  all              Run all tests (default)"
    echo "  unit             Run unit tests only"
    echo "  api              Run API tests only"
    echo "  integration      Run integration tests only"
    echo "  coverage         Run tests with coverage report"
    echo "  watch            Run tests in watch mode (requires pytest-watch)"
    echo "  parallel         Run tests in parallel (requires pytest-xdist)"
    echo "  models           Run model tests only"
    echo "  database         Run database tests only"
    echo "  utils            Run utility tests only"
    echo "  fast             Run tests with minimal output"
    echo "  verbose          Run tests with verbose output"
    echo "  help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./run_tests.sh all"
    echo "  ./run_tests.sh coverage"
    echo "  ./run_tests.sh models"
}

# Main script
main() {
    check_pytest
    
    COMMAND=${1:-all}
    
    case $COMMAND in
        all)
            print_info "Running all tests..."
            pytest tests/ -v
            print_success "All tests completed!"
            ;;
        
        unit)
            print_info "Running unit tests..."
            pytest tests/ -v -m unit
            print_success "Unit tests completed!"
            ;;
        
        api)
            print_info "Running API tests..."
            pytest tests/test_api.py -v
            print_success "API tests completed!"
            ;;
        
        integration)
            print_info "Running integration tests..."
            pytest tests/ -v -m integration
            print_success "Integration tests completed!"
            ;;
        
        coverage)
            print_info "Running tests with coverage..."
            pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
            print_success "Coverage report generated!"
            print_info "Open htmlcov/index.html to view detailed coverage"
            ;;
        
        watch)
            if ! command -v ptw &> /dev/null; then
                print_error "pytest-watch is not installed!"
                print_info "Install it with: pip install pytest-watch"
                exit 1
            fi
            print_info "Running tests in watch mode..."
            ptw tests/ -- -v
            ;;
        
        parallel)
            if ! python -c "import xdist" &> /dev/null; then
                print_error "pytest-xdist is not installed!"
                print_info "Install it with: pip install pytest-xdist"
                exit 1
            fi
            print_info "Running tests in parallel..."
            pytest tests/ -n auto -v
            print_success "Parallel tests completed!"
            ;;
        
        models)
            print_info "Running model tests..."
            pytest tests/test_models.py -v
            print_success "Model tests completed!"
            ;;
        
        database)
            print_info "Running database tests..."
            pytest tests/test_database.py -v
            print_success "Database tests completed!"
            ;;
        
        utils)
            print_info "Running utility tests..."
            pytest tests/test_image_utils.py tests/test_job_manager.py tests/test_subtask_manager.py -v
            print_success "Utility tests completed!"
            ;;
        
        fast)
            print_info "Running tests (minimal output)..."
            pytest tests/ -q
            print_success "Tests completed!"
            ;;
        
        verbose)
            print_info "Running tests (verbose output)..."
            pytest tests/ -vv
            print_success "Tests completed!"
            ;;
        
        help|--help|-h)
            show_usage
            ;;
        
        *)
            print_error "Unknown command: $COMMAND"
            echo ""
            show_usage
            exit 1
            ;;
    esac
}

# Run main function
main "$@"

