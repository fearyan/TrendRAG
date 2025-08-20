#!/bin/bash

# 🚀 Social Media RAG - UV Startup Script
# This script makes it super easy to run the project with UV

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check Python version
check_python_version() {
    if command_exists python3; then
        PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        REQUIRED_VERSION="3.9"
        
        if python3 -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)"; then
            print_success "Python $PYTHON_VERSION detected ✓"
            return 0
        else
            print_error "Python $PYTHON_VERSION detected, but Python 3.9+ is required"
            return 1
        fi
    else
        print_error "Python 3.9+ is not installed"
        return 1
    fi
}

# Function to install UV
install_uv() {
    print_status "Installing UV package manager..."
    
    if command_exists curl; then
        print_status "Using official UV installer..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
        print_success "UV installed successfully! ✓"
    elif command_exists pip; then
        print_status "Using pip to install UV..."
        pip install uv
        print_success "UV installed via pip! ✓"
    else
        print_error "Neither curl nor pip found. Please install UV manually:"
        print_error "Visit: https://docs.astral.sh/uv/getting-started/installation/"
        exit 1
    fi
}

# Function to check UV installation
check_uv() {
    if command_exists uv; then
        UV_VERSION=$(uv --version)
        print_success "UV detected: $UV_VERSION ✓"
        return 0
    else
        print_warning "UV not found, attempting to install..."
        install_uv
        return $?
    fi
}

# Function to setup environment
setup_environment() {
    print_status "Setting up environment..."
    
    # Check if .env file exists
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            print_warning ".env file not found, copying from .env.example"
            cp .env.example .env
            print_warning "Please edit .env file with your API keys before running"
        else
            print_warning "No .env file found. You may need to create one with your API keys"
        fi
    else
        print_success ".env file found ✓"
    fi
    
    # Create necessary directories
    mkdir -p chroma_db logs
    print_success "Directories created ✓"
}

# Function to run with UV
run_with_uv() {
    print_status "Starting Social Media RAG with UV..."
    
    # Check if we should create a virtual environment
    if [ "$1" = "--venv" ]; then
        print_status "Creating virtual environment..."
        uv venv
        print_success "Virtual environment created ✓"
    fi
    
    # Run the application
    print_status "Launching Streamlit application..."
    print_success "UV will automatically handle all dependencies! 🚀"
    
    if [ "$1" = "--venv" ]; then
        uv run streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
    else
        uv run streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
    fi
}

# Function to show help
show_help() {
    echo "🚀 Social Media RAG - UV Startup Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --venv        Create and use a virtual environment"
    echo "  --install     Install UV if not present"
    echo "  --setup       Setup environment (create .env, directories)"
    echo "  --help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                    # Quick start with UV"
    echo "  $0 --venv            # Create venv and run"
    echo "  $0 --install         # Install UV first"
    echo "  $0 --setup           # Setup environment only"
    echo ""
    echo "UV automatically handles:"
    echo "  ✓ Dependency installation"
    echo "  ✓ Virtual environment management"
    echo "  ✓ Package resolution"
    echo "  ✓ No manual setup required!"
}

# Main function
main() {
    echo "=========================================="
    echo "  Social Media RAG - UV Startup Script"
    echo "=========================================="
    echo ""
    
    # Parse command line arguments
    case "${1:-}" in
        --help|-h)
            show_help
            exit 0
            ;;
        --install)
            install_uv
            exit 0
            ;;
        --setup)
            setup_environment
            exit 0
            ;;
        --venv)
            # Continue to main execution with venv flag
            ;;
        "")
            # No arguments, continue to main execution
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
    
    # Check Python version
    print_status "Checking Python installation..."
    if ! check_python_version; then
        exit 1
    fi
    
    # Check/install UV
    print_status "Checking UV installation..."
    if ! check_uv; then
        exit 1
    fi
    
    # Setup environment
    setup_environment
    
    # Run the application
    run_with_uv "$1"
}

# Run main function with all arguments
main "$@"

