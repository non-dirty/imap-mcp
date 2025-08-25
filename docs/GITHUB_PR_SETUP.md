# GitHub PR Protection Setup

## Overview

This document explains how to configure GitHub branch protection rules to enforce code quality and test coverage requirements for pull requests.

## Current Workflows

We have two GitHub Actions workflows that run on every PR:

### 1. `Code Quality` (`.github/workflows/code_quality.yml`)
**Status Check Name**: `code-quality`
- ✅ Code formatting (Black)
- ✅ Import sorting (isort) 
- ✅ Type checking (mypy)
- ✅ Linting (ruff)

### 2. `Tests & Coverage` (`.github/workflows/tests.yml`)  
**Status Check Names**: 
- `tests (3.10)` - Python 3.10 tests
- `tests (3.11)` - Python 3.11 tests

**Features**:
- ✅ Unit tests with 90% coverage requirement
- ✅ Multi-Python version testing (3.10, 3.11)
- ✅ Coverage reporting with Codecov
- ✅ Automatic PR comments with coverage status
- ✅ Integration test syntax validation

## Setting Up Branch Protection

### Step 1: Navigate to Branch Protection Settings

1. Go to your GitHub repository
2. Click **Settings** → **Branches**
3. Click **Add rule** for the `main` branch

### Step 2: Configure Protection Rules

#### Basic Settings:
- ✅ **Require a pull request before merging**
- ✅ **Require approvals**: 1 (or more for team repositories)
- ✅ **Dismiss stale PR approvals when new commits are pushed**

#### Status Checks:
- ✅ **Require status checks to pass before merging**
- ✅ **Require branches to be up to date before merging**

**Add these required status checks**:
- `code-quality`
- `tests (3.10)`  
- `tests (3.11)`

#### Additional Settings:
- ✅ **Include administrators** (even you must follow the rules!)
- ✅ **Restrict pushes that create files** (optional)

### Step 3: Repeat for `development` Branch (if used)

If you use a `development` branch, repeat the same settings.

## How It Works

### ✅ Successful PR Flow:
1. Developer creates PR
2. Both workflows run automatically
3. Code quality checks pass
4. Tests pass with ≥90% coverage
5. PR can be merged ✅

### ❌ Failed PR Flow:
1. Developer creates PR
2. Workflows run automatically
3. Code quality fails OR tests fail OR coverage <90%
4. PR **BLOCKED** from merging ❌
5. Red status badges visible in PR
6. Automatic coverage comment shows exact issue
7. Developer must fix issues and push new commit
8. Workflows run again until all checks pass

## Benefits

### 🛡️ Quality Assurance:
- **Consistent code style** - No formatting debates
- **Type safety** - Catch type errors early
- **High test coverage** - 90% minimum ensures robust testing
- **Multi-version compatibility** - Tested on Python 3.10 and 3.11

### 📊 Visibility:
- **Coverage reports** - Automatic PR comments with coverage stats
- **Clear feedback** - Developers know exactly what needs fixing
- **Historical tracking** - Coverage trends over time

### 🤖 Automation:
- **Automatic enforcement** - No manual checking needed
- **Fast feedback** - Results within 3-5 minutes
- **Cost efficient** - Only runs on PRs, not every push

## Cost Implications

### GitHub Actions Usage:
- **Per PR**: ~6-10 minutes (both workflows combined)
- **Multiple Python versions**: Parallel execution, no extra time
- **Estimated monthly cost**: 
  - Light activity: 30-100 minutes/month
  - Active development: 100-300 minutes/month

### Free Tier:
- **GitHub Free**: 2,000 minutes/month
- **Should be sufficient** for most development activity

## Troubleshooting

### Common Issues:

1. **Coverage fails at exactly 90%**
   - Solution: Add more tests or increase requirement to 91%

2. **Type checking fails on dependencies**
   - Solution: Add `# type: ignore` comments or type stubs

3. **Import sorting conflicts with formatters**
   - Solution: Configure isort with Black profile (already done)

4. **Integration tests cause issues**
   - Solution: Tests run syntax-only check, not actual execution

### Bypassing Protection (Emergency):
1. Go to Settings → Branches
2. Temporarily disable protection
3. Merge emergency fix
4. **Re-enable protection immediately**

## Status Badge Integration

Add to your README.md:

```markdown
[![Code Quality](https://github.com/Plenvorik/imap-mcp/workflows/Code%20Quality/badge.svg)](https://github.com/Plenvorik/imap-mcp/actions)
[![Tests & Coverage](https://github.com/Plenvorik/imap-mcp/workflows/Tests%20%26%20Coverage/badge.svg)](https://github.com/Plenvorik/imap-mcp/actions)
```

## Next Steps

1. **Configure branch protection** using the steps above
2. **Test the setup** by creating a test PR
3. **Monitor usage** in GitHub Actions tab
4. **Adjust coverage threshold** if needed (90% might be too strict/lenient)

This setup ensures professional code quality while keeping costs manageable!