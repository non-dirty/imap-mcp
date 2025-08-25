# IMAP MCP Project Structure

## Overview

This document describes the organized project structure after cleanup and restructuring for better maintainability.

## Directory Structure

```
imap-mcp/
├── README.md                   # Main project documentation
├── config.sample.yaml         # Configuration template for users
├── pyproject.toml             # Python project configuration
├── .gitignore                 # Git ignore patterns
├── LICENSE                     # MIT license
├── 
├── docs/                       # Project documentation
│   ├── INSTALLATION.md         # Setup instructions
│   ├── GMAIL_SETUP.md          # Gmail-specific configuration
│   ├── COMMUNITY_FORK_STATUS.md # Fork information
│   ├── GITHUB_PR_SETUP.md      # PR workflow setup
│   ├── PROJECT_CLEANUP_SUMMARY.md # Cleanup documentation
│   └── PROJECT_STRUCTURE.md    # This file
├── 
├── imap_mcp/                  # Main source code
│   ├── __init__.py
│   ├── server.py              # MCP server implementation
│   ├── config.py              # Configuration handling
│   ├── imap_client.py         # IMAP operations
│   ├── smtp_client.py         # SMTP operations
│   ├── models.py              # Data models
│   ├── tools.py               # MCP tools
│   ├── resources.py           # MCP resources
│   ├── oauth2*.py             # OAuth2 authentication modules
│   ├── auth_setup.py          # Authentication setup utilities
│   ├── app_password.py        # App password authentication
│   ├── browser_auth.py        # Browser-based OAuth2 flow
│   ├── gmail_auth.py          # Gmail-specific authentication
│   └── workflows/             # Email processing workflows
│       ├── __init__.py
│       ├── calendar_mock.py
│       ├── invite_parser.py
│       └── meeting_reply.py
│
├── tests/                     # Test suite
│   ├── conftest.py            # Pytest configuration and fixtures
│   ├── fixtures/              # Test configuration and data
│   │   ├── test_config.yaml   # Configuration for unit tests
│   │   ├── test_http_config.yaml  # HTTP server test config
│   │   └── .env.test          # Environment variables for integration tests
│   ├── integration/           # Integration tests
│   │   ├── test_gmail_integration.py
│   │   ├── test_oauth2_gmail.py
│   │   └── ...
│   ├── workflows/             # Workflow tests
│   │   ├── test_calendar_mock.py
│   │   └── ...
│   └── test_*.py              # Unit tests
│
├── scripts/                   # Utility scripts
│   ├── imap_mcp_cli.py        # MCP CLI interface
│   ├── refresh_oauth2_token.py    # Token refresh utility
│   ├── run_integration_tests.sh   # Integration test runner
│   └── run_checks.sh          # Code quality checks
│
├── examples/                  # Example configurations
│   └── config.yaml.example    # Alternative configuration example
│
└── .review-for-deletion/      # Cleanup staging (temporary)
    ├── README.md              # Cleanup documentation
    ├── root/                  # Moved root-level files
    ├── docs/                  # Moved documentation files
    └── scripts/               # Moved obsolete scripts
```

## Configuration Architecture

### Production Configuration
- **`config.sample.yaml`** → Template for users to create `config.yaml`
- **Environment variables** → Override any YAML settings
- **`.env`** → Automatically loaded for local development

### Test Configuration
- **`tests/fixtures/test_config.yaml`** → Unit test configuration
- **`tests/fixtures/test_http_config.yaml`** → HTTP server test configuration
- **`tests/fixtures/.env.test`** → Integration test credentials (OAuth2)

## Key Design Principles

### 1. **Separation of Concerns**
- **Source code** in `imap_mcp/`
- **Tests** in `tests/` with own fixtures
- **Documentation** at root level for users
- **Development tools** in `scripts/`

### 2. **Test Organization**
- **Unit tests** alongside source modules
- **Integration tests** in separate folder
- **Test fixtures** in dedicated `tests/fixtures/`
- **Test configuration** separate from production

### 3. **Configuration Hierarchy**
```
1. YAML files (main configuration)
2. Environment variables (overrides)
3. .env files (development convenience)
```

### 4. **Clean Root Directory**
Only essential user-facing files in root:
- Core documentation (`README.md`)
- Configuration template (`config.sample.yaml`) 
- Project metadata (`pyproject.toml`, `LICENSE`)
- Detailed documentation organized in `docs/` folder

## Development Workflow

### Running Tests
```bash
# Unit tests only
uv run pytest tests/ --ignore=tests/integration/

# Integration tests
uv run pytest tests/integration/

# All tests
uv run pytest

# With test configuration
uv run pytest --config tests/fixtures/test_config.yaml
```

### Configuration Management
```bash
# Production setup
cp config.sample.yaml config.yaml
# Edit config.yaml with your settings

# Integration testing setup  
cp tests/fixtures/.env.test.sample tests/fixtures/.env.test
# Edit with your OAuth2 credentials
```

### Code Quality
```bash
uv run black .                # Format code
uv run isort .                # Sort imports  
uv run mypy imap_mcp/         # Type checking
uv run ruff check .           # Linting
```

## Benefits of This Structure

1. **Clear Separation** - Production vs. test vs. development concerns
2. **Logical Organization** - Related files grouped together
3. **Maintainable** - Easy to find and modify specific components
4. **Professional** - Follows Python project best practices
5. **Clean Root** - No clutter for end users

## Migration Notes

If upgrading from previous versions:
- Move any `test_*.yaml` files to `tests/fixtures/`
- Update test scripts to use new paths
- Move `.env.test` to `tests/fixtures/.env.test`
- Update integration test runner scripts