# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# IMAP MCP Server Development Guide

> **Important**: This project uses organized documentation in the `docs/` folder. Key documentation files include setup instructions, Gmail configuration, and PR workflow guides.

## Environment Setup and Build Commands with `uv`
- Create virtual environment: `uv venv`
- Activate virtual environment: `source .venv/bin/activate` (Unix/macOS) or `.venv\Scripts\activate` (Windows)
- Install dependencies: `uv pip install -e ".[dev]"`
- Install specific packages: `uv add package_name`
- Run commands within the environment: `uv run command [args]`

### Package Management
   - ONLY use uv, NEVER pip
   - Installation: `uv add package`
   - Running tools: `uv run tool`
   - Upgrading: `uv add --dev package --upgrade-package package`
   - FORBIDDEN: `uv pip install`, `@latest` syntax
   - FORBIDDEN: `uv run python ...`

## Build and Test Commands
- Install dependencies: `uv pip install -e ".[dev]"`
- Run all tests: `uv run pytest`
- Run single test: `uv run pytest tests/test_file.py::TestClass::test_function -v`
- Run with coverage: `uv run pytest --cov`
- Run only unit tests: `uv run pytest tests/ -m "not integration"`
- Run only integration tests: `uv run pytest tests/integration/`
- Skip integration tests: `uv run pytest --skip-integration`

### Server Execution Commands
- **STDIO mode (default)**: `uv run python -m imap_mcp.server --config /path/to/config.yaml`
- **HTTP mode (SSE)**: `uv run python -m imap_mcp.server --config /path/to/config.yaml --transport sse`
- **Custom HTTP settings**: `uv run python -m imap_mcp.server --transport sse --host 0.0.0.0 --port 9000`
- **Development mode**: `uv run python -m imap_mcp.server --dev`
- **Debug logging**: `uv run python -m imap_mcp.server --debug`
- **One-line execution**: `uvx run -m imap_mcp.server --config /path/to/config.yaml`

### Code Quality Commands
- Format code: `uv run black .`
- Sort imports: `uv run isort .`
- Type checking: `uv run mypy imap_mcp/`
- Linting: `uv run ruff check .`
- Run all checks: `./scripts/run_checks.sh` (if available)

## Architecture Overview

This is an MCP (Model Context Protocol) server that provides email processing capabilities through IMAP/SMTP protocols. Key architectural components:

### Core Components
- **server.py**: Main MCP server implementation using FastMCP framework with lifespan management
- **imap_client.py**: IMAP client handling connection, authentication (OAuth2/app passwords), and email operations
- **smtp_client.py**: SMTP client for sending emails and drafts
- **models.py**: Data models for emails, addresses, and other email-related structures
- **config.py**: Configuration handling with OAuth2 and environment variable support
- **tools.py**: MCP tool implementations for email operations (read, move, delete, draft replies)
- **resources.py**: MCP resource implementations for exposing email data
- **workflows/**: Meeting invitation processing and calendar integration workflows

### Key Design Patterns
- **Context Management**: Uses FastMCP's lifespan pattern to manage IMAP client connections
- **Tool Registration**: Decorator-based tool registration with the MCP server
- **Configuration**: YAML-based config with environment variable overrides
- **Authentication**: Supports both OAuth2 (Gmail) and app password authentication
- **Email Processing**: Message parsing with MIME header decoding and content extraction

### Authentication Architecture
- OAuth2 flow with refresh token support for Gmail
- App password support for other providers
- Token management with automatic refresh capabilities
- Browser-based OAuth2 setup utilities

## Code Style Guidelines
- Use Black with 88 character line length
- Imports: Use isort with Black profile
- Types: All functions must have type hints (mypy enforces this)
- Naming: snake_case for variables/functions, PascalCase for classes
- Error handling: Use specific exceptions and provide helpful messages
- Documentation: Write docstrings for all classes and methods
- Testing: Follow TDD pattern (write tests before implementation)
- Project structure follows the standard Python package layout

## Task Workflow
When working on tasks from GitHub Issues, follow this workflow:

1. **Task Analysis**:
   - Read and understand the issue requirements
   - Assess if the issue needs to be broken down into smaller subtasks
   - If needed, create separate issues for subtasks and link them to the parent issue
   - Analyze existing labels and make sure the issue has the correct priority and status labels

2. **Starting Work on an Issue**:
   - Create a branch that references the issue number: `git checkout -b feature/issue-[NUMBER]-[SHORT_DESCRIPTION]`
   - Make an initial commit that references the issue: `git commit -m "refs #[NUMBER]: Start implementing [FEATURE]"`
   - The automated status tracking system will detect this commit and change the issue status to "in-progress"

3. **Test-Driven Development**:
   - Write tests first that verify the desired functionality
   - Implement the feature until all tests pass
   - Refactor code while maintaining test coverage
   - Run full test suite to check for regressions: `uv run pytest --cov=imap_mcp`

4. **Completing an Issue**:
   - Create a pull request that references the issue: `gh pr create --title "[TITLE]" --body "Closes #[NUMBER]"`
   - The body should include "Closes #[NUMBER]" or "Fixes #[NUMBER]" to automatically close the issue when merged
   - The automated status tracking system will update the issue status to "completed" when the PR is merged
   - It will also automatically adjust priorities of remaining tasks

5. **GitHub Issue Management Commands**:
   - View all issues: `gh issue list`
   - View specific issue: `gh issue view [NUMBER]`
   - Filter issues by label: `gh issue list --label "priority:1"`
   - Create new issue: `gh issue create` (interactive) or:
     `gh issue create --title "Title" --body "Description" --label "priority:X" --label "status:prioritized"`
   - Edit issue: `gh issue edit [NUMBER] --add-label "priority:1" --remove-label "priority:2"`

6. **Documentation**:
   - Update docstrings in implementation
   - Update README.md or other docs if needed
   - Add new commands or processes to this CLAUDE.md file if relevant

7. **Commit Conventions**:
   - **NEVER include AI references**: Do NOT add "Co-Authored-By: Claude" or any AI attribution in commits/PRs
   - **NEVER use AI signatures**: No "🤖 Generated with Claude Code" or similar footers
   - Use these prefixes in commit messages to trigger automatic status changes:
     - `refs #X`: References the issue without changing status
     - `implements #X`: Indicates implementation progress
     - `fixes #X`: Indicates the issue is fixed (used in final commits)
     - `closes #X`: Same as fixes, will close the issue when merged
   - Always include the issue number with the # prefix
   - Add descriptive message after the issue reference

## Issue Status Definitions

GitHub Issues have the following status labels:

- **status:prioritized**: Task has been assigned a priority, not yet started
- **status:in-progress**: Work on the task has begun (automatic when commits reference issue)
- **status:completed**: Implementation is finished (automatic when PR with "fixes/closes" is merged)
- **status:reviewed**: Task has been reviewed (currently manual update)
- **status:archived**: Task has been archived (currently manual update)

Priority labels follow the format `priority:X` where X is a number starting from 1 (highest priority).

## Integration Testing

Integration tests verify that the IMAP MCP server works correctly with real email services. These tests require valid credentials and network connectivity to external services.

### Environment Setup for Integration Tests

1. **Required Environment Variables**:
   - `TEST_IMAP_HOST`: IMAP server hostname (e.g., `imap.gmail.com`)
   - `TEST_SMTP_HOST`: SMTP server hostname (e.g., `smtp.gmail.com`)
   - `TEST_EMAIL`: Email address for testing
   - `TEST_PASSWORD`: Email password or app password

2. **Set Up Environment Variables**:
   ```bash
   # For temporary use in current session
   export TEST_IMAP_HOST=imap.gmail.com
   export TEST_SMTP_HOST=smtp.gmail.com
   export TEST_EMAIL=your-test-email@gmail.com
   export TEST_PASSWORD=your-app-password
   
   # Or add to your .env file for persistence (make sure it's in .gitignore)
   echo "TEST_IMAP_HOST=imap.gmail.com" >> .env
   echo "TEST_SMTP_HOST=smtp.gmail.com" >> .env
   echo "TEST_EMAIL=your-test-email@gmail.com" >> .env
   echo "TEST_PASSWORD=your-app-password" >> .env
   ```

### Refreshing OAuth2 Credentials

OAuth2 tokens expire periodically. If integration tests fail with authentication errors, refresh your tokens before running tests:

1. **Check if token refresh is needed**:
   ```bash
   uv run python -m imap_mcp.oauth2 check-token --config config.yaml
   ```

2. **Refresh the token if expired**:
   ```bash
   uv run python -m imap_mcp.auth_setup refresh-token --config config.yaml
   ```

3. **Generate a new token if refresh fails**:
   ```bash
   uv run python -m imap_mcp.auth_setup generate-token --config config.yaml
   ```

### Running Integration Tests

1. **Run all tests including integration tests**:
   ```bash
   uv run pytest
   ```

2. **Run only integration tests**:
   ```bash
   uv run pytest tests/integration/
   ```

3. **Skip integration tests when necessary**:
   ```bash
   uv run pytest --skip-integration
   ```

4. **Run specific integration test**:
   ```bash
   uv run pytest tests/integration/test_gmail_integration.py::test_gmail_connect_oauth2
   ```

### Writing New Integration Tests

When writing new integration tests:

1. **Mark tests appropriately**: Use the `@pytest.mark.integration` decorator
2. **Handle authentication errors gracefully**: Tests should fail clearly if credentials are invalid or expired
3. **Clean up after tests**: Restore mailbox state after tests run (delete test messages, reset folders)
4. **Isolate test data**: Use unique identifiers or timestamps for test data to avoid conflicts
5. **Use test fixtures**: Leverage pytest fixtures for setup and teardown
6. **Respect rate limits**: Add delays if necessary to avoid hitting service rate limits

Example integration test structure:
```python
import pytest

@pytest.mark.integration
def test_some_integration_feature(gmail_client):
    # Test implementation
    result = gmail_client.some_operation()
    assert result == expected_value
```

## Pull Request Requirements

Before creating any pull request to `develop` or `main` branches, you MUST ensure the following:

### Automated Quality Gates
All PRs will be automatically checked by GitHub Actions. The following checks must PASS:

1. **Code Quality Workflow** (`code_quality.yml`):
   - **Black formatting**: Code must be formatted with Black
   - **Import sorting**: Imports must be sorted with isort  
   - **Type checking**: All code must pass mypy type checking
   - **Linting**: Code must pass ruff linting checks
   - Runs on: Python 3.10 and 3.11

2. **Tests Workflow** (`tests.yml`):
   - **Unit tests**: All tests must pass with `uv run pytest`
   - **Coverage requirement**: Minimum 60% test coverage (will fail PR if below)
   - **Integration test syntax**: Integration tests must have valid syntax
   - **Coverage reporting**: Automatic PR comment with coverage percentage
   - Runs on: Python 3.10 and 3.11

### Pre-PR Checklist
Before creating a PR, run these commands locally to avoid failures:

```bash
# 1. Code Quality (must all pass)
uv run black .                  # Format code
uv run isort .                  # Sort imports  
uv run mypy imap_mcp/           # Type check
uv run ruff check .             # Lint code

# 2. Tests (must pass with adequate coverage)
uv run pytest --cov=imap_mcp   # Run tests with coverage
# Ensure coverage is >= 60%

# 3. Integration Tests (syntax check)
uv run pytest tests/integration/ --collect-only  # Verify syntax
```

### Branch Protection Rules
- **Direct pushes blocked**: Cannot push directly to `develop` or `main`
- **PR required**: All changes must go through pull request review
- **Status checks required**: All GitHub Actions workflows must pass
- **Up-to-date branches**: PR branch must be current with target branch

### PR Creation Commands
```bash
# Create feature branch
git checkout -b feature/issue-[NUMBER]-[description]

# Create PR to develop branch (normal development)
gh pr create --base develop --title "Feature: [DESCRIPTION]" --body "Closes #[NUMBER]"

# Create PR to main branch (releases only)  
gh pr create --base main --title "Release: [VERSION]" --body "Release notes..."
```

### Coverage Requirements
- **Minimum threshold**: 60% overall coverage
- **New code**: Should aim for >80% coverage on new functionality
- **Test types**: Both unit tests and integration test syntax validation required
- **Failure handling**: PR will be blocked if coverage drops below 60%

### Important Notes
- **Never bypass checks**: Do not use admin privileges to merge failing PRs
- **Fix locally first**: Address all issues locally before pushing to avoid CI costs
- **Test thoroughly**: Integration tests should work even if not run in CI
- **Documentation**: Update relevant docs in `docs/` folder when needed

These requirements ensure code quality, prevent regressions, and maintain the professional standard of this community fork.

## Development Efficiency Strategies

When working with AI assistants or development tools that use credit-based systems, follow these practices to maximize efficiency:

### Minimize Tool Use
1. **Batch Commands**: Run fewer, more comprehensive commands rather than many small ones.
   - Run all tests at once: `uv run pytest` instead of testing individual files sequentially
   - Use coverage reports to identify issues in one pass: `uv run pytest --cov=imap_mcp`
   
2. **Strategic Command Execution**:
   - Ask the user to run commands that will save many tool calls over time
   - Use more verbose output flags (`-v`, `--verbose`) to get more information in a single command
   - Run commands from the project root to avoid changing directories multiple times

### Optimize Code Changes
1. **Comprehensive Edits**:
   - Make larger batches of related changes rather than incremental edits
   - Fix similar issues across multiple files in a single edit when possible
   - Update both implementation and test code together when they're closely related

2. **Testing Strategy**:
   - Write all tests before implementing features (true TDD approach)
   - Run the full test suite after significant changes rather than testing incrementally
   - Use test fixtures and parameterization to reduce test code duplication

3. **Documentation First**:
   - Document design decisions and architecture before implementation
   - Update documentation immediately after code changes to maintain consistency
   - Use clear, descriptive commit messages that reference issues

These strategies improve development efficiency while maintaining code quality and comprehensive testing.

## Independent Development Roadmap

Current development status (branch: `feature/email-body-reading-tool`):

### ✅ Completed Tasks
1. **Create development branch from main** - Created `development` branch with merged fixes
2. **Merge both PR fixes into development branch** - Merged Issue #27 and #29 fixes
3. **Set up independent development workflow** - Established autonomous development process
4. **Plan feature implementation roadmap** - Identified 3 major features to implement
5. **Create feature branch for email body reading tool** - Branch `feature/email-body-reading-tool` created
6. **Implement email body reading MCP tool** - Added `get_email_content()` MCP tool with full tests

### 🔄 Current Status
Both Phase 1 (Email Body Reading) and Phase 2 (HTTP Server Support) are completed and merged to `development` branch. 

**Ready for new feature development** - Major features are implemented, system is stable for additional enhancements.

### 📋 Available Next Steps
**Major Features (Future):**
- **Multi-Account Support** - Documented as Issue #31, deferred due to complexity

**Smaller Enhancements (Ready to implement):**
- Enhanced email search capabilities  
- OAuth2 token refresh automation
- Advanced error handling and retry logic
- Email attachment handling improvements
- Draft management enhancements
- Integration tests for HTTP server endpoints

### 🎯 Feature Implementation Phases

**Phase 1: Email Body Reading Tool** ✅ **COMPLETED**
- **Status**: Implemented and tested
- **Backend**: Email content reading fully implemented in `models.py` 
- **MCP Tool**: `get_email_content()` function exposes text, html, and attachment metadata
- **Testing**: Comprehensive tests with success, not found, and attachment scenarios
- **Impact**: Addresses missing functionality identified in original Issue #27

**Phase 2: HTTP Server Support** ✅ **COMPLETED**
- **Status**: Implemented and tested
- **Backend**: FastMCP SSE transport with Starlette/Uvicorn HTTP server
- **Features**: Command-line transport selection (`--transport sse`), HTTP configuration in YAML, host/port customization
- **Testing**: Comprehensive unit tests for HTTP config, server initialization, and transport selection
- **Impact**: Enables web-based interactions and broader client compatibility beyond STDIO
- **Usage**: `uv run python -m imap_mcp.server --transport sse --host 0.0.0.0 --port 8000`

**Phase 3: Multi-Account Support** 📋 **DEFERRED**
- **Status**: Documented as Issue #31 for future implementation
- **Scope**: Major refactoring - config restructuring, connection pooling, tool parameterization
- **Impact**: High - Enables enterprise usage with multiple email accounts  
- **Effort**: High - Requires extensive changes (~2-3 weeks)
- **GitHub Issue**: [#31 Feature: Multi-Account Configuration Support](https://github.com/non-dirty/imap-mcp/issues/31)

### 🏗️ Implementation Notes
- Each feature gets its own branch: `feature/[feature-name]`
- All features merge to `development` branch before potential upstream contribution
- Independent development approach due to 5+ months upstream inactivity
- Following TDD approach with tests written before implementation
- Comprehensive test coverage required for all new functionality