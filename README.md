# IMAP MCP Server (Community Fork)

> **Community Maintained**: This is an actively maintained community fork. The [original project](https://github.com/non-dirty/imap-mcp) has been inactive since April 2025. See [COMMUNITY_FORK_STATUS.md](./docs/COMMUNITY_FORK_STATUS.md) for details.

A Model Context Protocol (MCP) server that enables AI assistants to interact with email accounts through IMAP/SMTP protocols.

## What This Does

This MCP server allows AI assistants (like Claude) to:

- **Read emails** from your IMAP account (Gmail, Outlook, etc.)
- **Send and reply** to emails via SMTP
- **Organize emails** (move between folders, mark as read/unread, delete)
- **Search and filter** messages across folders
- **Draft management** with proper email threading

The server acts as a secure bridge between AI assistants and your email account using the Model Context Protocol standard.

## Current Features

### ✅ Implemented
- **OAuth2 Authentication**: Secure Gmail access with app password fallback for other providers
- **Email Operations**: Read, search, move, delete, mark as read/unread
- **Email Composition**: Send replies and drafts with proper threading
- **Multiple Transports**: STDIO (default) and HTTP/SSE server modes
- **Full Email Content**: Access to text, HTML, and attachment metadata
- **Multi-Provider Support**: Gmail, Outlook, and other IMAP servers

### 🔄 Planned Features
- Multi-account configuration support
- Enhanced search and filtering capabilities
- Email categorization and summarization
- Learning user preferences over time

## Quick Start

### Prerequisites
- Python 3.10+ 
- An IMAP-enabled email account
- [uv](https://docs.astral.sh/uv/) for package management

### Installation

1. **Clone and install:**
   ```bash
   git clone https://github.com/Plenvorik/imap-mcp.git
   cd imap-mcp
   uv venv && source .venv/bin/activate
   uv pip install -e ".[dev]"
   ```

2. **Configure email account:**
   ```bash
   cp config.sample.yaml config.yaml
   # Edit config.yaml with your email settings
   ```

3. **Run the server:**
   ```bash
   # STDIO mode (for MCP clients)
   uv run python -m imap_mcp.server --config config.yaml
   
   # HTTP mode (for web interfaces)
   uv run python -m imap_mcp.server --config config.yaml --transport sse
   ```

See [INSTALLATION.md](./docs/INSTALLATION.md) for detailed setup instructions and [GMAIL_SETUP.md](./docs/GMAIL_SETUP.md) for Gmail-specific configuration.

## Usage Examples

### Basic Email Operations
```python
# List emails in inbox
mcp_client.list_messages(folder="INBOX", limit=10)

# Get email content
mcp_client.get_email_content(folder="INBOX", uid=123)

# Reply to an email
mcp_client.draft_reply(folder="INBOX", uid=123, content="Reply text")

# Move email to folder
mcp_client.move_message(uid=123, from_folder="INBOX", to_folder="Archive")
```

### Server Modes

**STDIO Mode** (default - for MCP clients):
```bash
uv run python -m imap_mcp.server --config config.yaml
```

**HTTP Mode** (for web interfaces):
```bash
uv run python -m imap_mcp.server --config config.yaml --transport sse --port 8000
```

## Development

### Running Tests
```bash
uv run pytest                    # All tests
uv run pytest --skip-integration # Skip integration tests
uv run pytest --cov             # With coverage
```

### Code Quality
```bash
uv run black .     # Format code
uv run isort .     # Sort imports
uv run mypy imap_mcp/  # Type checking
uv run ruff check .    # Linting
```

## Security

- **OAuth2 recommended**: Use OAuth2 for Gmail (more secure than passwords)
- **App passwords**: For non-OAuth2 providers, use app-specific passwords
- **Local storage**: Credentials stored locally, never transmitted to third parties
- **Folder restrictions**: Configure access only to needed email folders

## Contributing

This is a community-maintained fork. Contributions welcome!

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass: `uv run pytest`
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- Original project by [non-dirty](https://github.com/non-dirty/imap-mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/) framework
- [Anthropic](https://www.anthropic.com/) for Claude and MCP development
