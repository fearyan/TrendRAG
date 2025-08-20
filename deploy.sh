#!/bin/bash

# Social Media RAG - Deployment Script
# This script automates the deployment process for the Social Media RAG system

set -e  # Exit on any error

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
        PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        REQUIRED_VERSION="3.8"
        
        if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
            print_success "Python $PYTHON_VERSION found (>= $REQUIRED_VERSION required)"
            PYTHON_CMD="python3"
        else
            print_error "Python $PYTHON_VERSION found, but $REQUIRED_VERSION or higher is required"
            exit 1
        fi
    elif command_exists python; then
        PYTHON_VERSION=$(python -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        REQUIRED_VERSION="3.8"
        
        if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
            print_success "Python $PYTHON_VERSION found (>= $REQUIRED_VERSION required)"
            PYTHON_CMD="python"
        else
            print_error "Python $PYTHON_VERSION found, but $REQUIRED_VERSION or higher is required"
            exit 1
        fi
    else
        print_error "Python not found. Please install Python 3.8 or higher"
        exit 1
    fi
}

# Function to check and install pip
check_pip() {
    if ! command_exists pip3 && ! command_exists pip; then
        print_warning "pip not found. Installing pip..."
        if command_exists curl; then
            curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
            $PYTHON_CMD get-pip.py --user
            rm get-pip.py
        else
            print_error "curl not found. Please install pip manually"
            exit 1
        fi
    fi
    
    if command_exists pip3; then
        PIP_CMD="pip3"
    else
        PIP_CMD="pip"
    fi
    
    print_success "pip found: $PIP_CMD"
}

# Function to create virtual environment
create_virtual_env() {
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        $PYTHON_CMD -m venv venv
        print_success "Virtual environment created"
    else
        print_status "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    print_success "Virtual environment activated"
}

# Function to install dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    $PIP_CMD install --upgrade pip
    $PIP_CMD install -r requirements.txt
    print_success "Dependencies installed successfully"
}

# Function to setup environment
setup_environment() {
    if [ ! -f ".env" ]; then
        if [ -f "env_example.txt" ]; then
            print_status "Creating .env file from template..."
            cp env_example.txt .env
            print_warning "Please edit .env file with your API keys before running the application"
        else
            print_warning "No .env template found. Please create .env file manually"
        fi
    else
        print_status ".env file already exists"
    fi
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    mkdir -p chroma_db
    mkdir -p logs
    mkdir -p data
    print_success "Directories created"
}

# Function to run tests
run_tests() {
    if [ -d "tests" ]; then
        print_status "Running tests..."
        $PYTHON_CMD -m pytest tests/ -v
        print_success "Tests completed"
    else
        print_warning "No tests directory found. Skipping tests."
    fi
}

# Function to start the application
start_application() {
    print_status "Starting Social Media RAG application..."
    print_status "The application will be available at: http://localhost:8501"
    print_status "Press Ctrl+C to stop the application"
    
    streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
}

# Function to deploy with Docker
deploy_docker() {
    if ! command_exists docker; then
        print_error "Docker not found. Please install Docker first"
        exit 1
    fi
    
    if ! command_exists docker-compose; then
        print_error "Docker Compose not found. Please install Docker Compose first"
        exit 1
    fi
    
    print_status "Deploying with Docker..."
    docker-compose up --build -d
    print_success "Application deployed with Docker"
    print_status "Access the application at: http://localhost:8501"
}

# Function to show help
show_help() {
    echo "Social Media RAG - Deployment Script"
    echo ""
    echo "Usage: $0 [OPTION]"
    echo ""
    echo "Options:"
    echo "  -h, --help          Show this help message"
    echo "  -d, --docker        Deploy using Docker"
    echo "  -t, --test          Run tests only"
    echo "  -s, --setup         Setup environment only (no start)"
    echo "  -f, --full          Full setup and start (default)"
    echo ""
    echo "Examples:"
    echo "  $0                  # Full setup and start"
    echo "  $0 --docker         # Deploy with Docker"
    echo "  $0 --setup          # Setup only"
    echo "  $0 --test           # Run tests only"
}

# Main deployment function
main() {
    echo "=========================================="
    echo "  Social Media RAG - Deployment Script"
    echo "=========================================="
    echo ""
    
    # Parse command line arguments
    DEPLOY_MODE="full"
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -d|--docker)
                DEPLOY_MODE="docker"
                shift
                ;;
            -t|--test)
                DEPLOY_MODE="test"
                shift
                ;;
            -s|--setup)
                DEPLOY_MODE="setup"
                shift
                ;;
            -f|--full)
                DEPLOY_MODE="full"
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    case $DEPLOY_MODE in
        "docker")
            deploy_docker
            ;;
        "test")
            check_python_version
            check_pip
            create_virtual_env
            install_dependencies
            run_tests
            ;;
        "setup")
            check_python_version
            check_pip
            create_virtual_env
            install_dependencies
            setup_environment
            create_directories
            print_success "Setup completed successfully!"
            print_status "Run '$0' to start the application"
            ;;
        "full")
            check_python_version
            check_pip
            create_virtual_env
            install_dependencies
            setup_environment
            create_directories
            run_tests
            start_application
            ;;
    esac
}

# Run main function with all arguments
main "$@"
