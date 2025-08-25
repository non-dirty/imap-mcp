# Community Fork Status

## Background

This repository is a community-maintained fork of [non-dirty/imap-mcp](https://github.com/non-dirty/imap-mcp).

### Why This Fork Exists

- **Upstream Inactivity**: Original project has been inactive since April 2025 (5+ months)
- **Unmerged PRs**: Multiple pull requests with critical fixes remain unaddressed
- **Community Needs**: Active users require continued development and bug fixes
- **Feature Development**: New features like HTTP server support and multi-account configuration are being developed

### Fork Development Status

#### ✅ Completed Enhancements Over Original

- Email body reading MCP tool implementation
- HTTP server support with SSE transport  
- Comprehensive test coverage improvements
- Bug fixes for import errors
- Enhanced OAuth2 token management
- Improved documentation and development workflow

#### 🚀 Active Development

- Multi-account configuration support (Issue #31)
- Enhanced search capabilities
- Integration test improvements
- Advanced error handling

### Migration Guidance

#### For New Users

- **Use this fork**: Active development, bug fixes, new features
- **Avoid original**: No maintenance, known issues unresolved

#### For Existing Users

```bash
# Update your git remote to this fork
git remote set-url origin https://github.com/Plenvorik/imap-mcp.git

# Pull latest community improvements
git pull origin main
```

### Upstream Relationship

- **Monitoring**: We watch the original repository for any signs of revival
- **Ready to Contribute**: Prepared to submit upstream PRs if original becomes active
- **Merge Strategy**: Will integrate any future upstream developments
- **Credit**: Original authors fully credited in commit history and documentation

### Community Contribution

This fork welcomes contributions! See [CONTRIBUTING.md](./docs/CONTRIBUTING.md) for guidelines.

**Repository Status**: 🟢 **Actively Maintained**