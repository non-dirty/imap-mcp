# Cross-Account Email Transfer

This fork adds support for transferring emails between different IMAP accounts.

## Overview

The cross-account transfer feature enables you to copy or move emails from one IMAP account to another without requiring manual download/upload or SMTP relay. This is particularly useful for:

- Migrating emails between different email providers
- Consolidating emails from multiple accounts
- Archiving emails to a separate account
- Moving invoices/receipts from personal to business accounts

## Features

- **Copy or Move**: Choose whether to copy (keep original) or move (delete original after transfer)
- **Flag Preservation**: Optionally preserve email flags (Seen, Flagged, etc.)
- **Raw Message Transfer**: Transfers the complete raw email message maintaining all headers, attachments, and formatting
- **Folder Support**: Transfer to any folder in the target account
- **Error Handling**: Comprehensive error handling with detailed status reporting

## Architecture

The implementation consists of three main components:

### 1. `CrossAccountTransfer` Class (`imap_mcp/cross_account.py`)

Manages connections to both source and target IMAP accounts and orchestrates the transfer process.

```python
from imap_mcp.cross_account import CrossAccountTransfer
from imap_mcp.config import ImapConfig

source_config = ImapConfig(...)
target_config = ImapConfig(...)

with CrossAccountTransfer(source_config, target_config) as transfer:
    result = transfer.transfer_email(
        source_folder="INBOX",
        source_uid=123,
        target_folder="Archive",
        move=False,  # Copy instead of move
        preserve_flags=True
    )
```

### 2. `ImapClient` Enhancements (`imap_mcp/imap_client.py`)

Two new methods added to support raw email operations:

- **`fetch_raw_email(uid, folder)`**: Fetches the complete raw email message as bytes
- **`append_email(folder, message_bytes, flags)`**: Appends a raw email to a specified folder

### 3. MCP Tool (`imap_mcp/tools.py`)

New tool `transfer_email_cross_account` that exposes cross-account transfer functionality via the MCP protocol.

## Usage

### Via MCP Tool

```python
# Example: Transfer an invoice email from jwallace@greaterwestern.com.au
# to accounts@greaterwestern.com.au

await transfer_email_cross_account(
    source_folder="INBOX",
    source_uid=456,
    target_account_host="mail.greaterwestern.com.au",
    target_account_username="accounts@greaterwestern.com.au",
    target_account_password="<password>",
    target_folder="Invoices",
    target_account_port=993,
    target_account_use_ssl=True,
    move=True,  # Move (delete from source)
    preserve_flags=True
)
```

### Parameters

- **`source_folder`**: Folder name in the current (source) account
- **`source_uid`**: UID of the email to transfer
- **`target_account_host`**: IMAP hostname of target account (e.g., `mail.example.com`)
- **`target_account_username`**: Username/email for target account
- **`target_account_password`**: Password for target account
- **`target_folder`**: Destination folder in target account
- **`target_account_port`** *(optional)*: IMAP port (default: 993)
- **`target_account_use_ssl`** *(optional)*: Use SSL (default: True)
- **`move`** *(optional)*: Delete from source after copying (default: False)
- **`preserve_flags`** *(optional)*: Preserve flags like \Seen, \Flagged (default: True)

### Return Value

```python
{
    "status": "success" | "error" | "partial",
    "message": "Description of the result",
    "source_folder": "INBOX",
    "source_uid": 456,
    "target_folder": "Invoices",
    "operation": "copy" | "move"
}
```

## Use Cases

### 1. Invoice Management

Transfer invoices from personal inbox to accounts department:

```python
# Search for invoice emails in jwallace@
invoices = await search_emails(
    query="invoice OR receipt",
    folder="INBOX"
)

# Transfer each to accounts@ inbox
for email in invoices:
    await transfer_email_cross_account(
        source_folder=email["folder"],
        source_uid=email["uid"],
        target_account_host="mail.greaterwestern.com.au",
        target_account_username="accounts@greaterwestern.com.au",
        target_account_password="<password>",
        target_folder="INBOX",
        move=True  # Remove from jwallace@ after transfer
    )
```

### 2. Email Consolidation

Consolidate emails from multiple accounts into a single archive:

```python
# From multiple source accounts to single archive
for source_account in [account1, account2, account3]:
    with CrossAccountTransfer(source_account, archive_account) as transfer:
        # Transfer all emails from INBOX
        uids = source_account.search("ALL")
        for uid in uids:
            transfer.transfer_email(
                source_folder="INBOX",
                source_uid=uid,
                target_folder="Archive/2025",
                move=False,  # Keep originals
                preserve_flags=True
            )
```

## Implementation Details

### Email Transfer Process

1. **Fetch Raw Message**: Retrieve the complete raw email bytes from source account using `BODY.PEEK[]` (doesn't mark as read)
2. **Extract Flags** *(optional)*: If `preserve_flags=True`, fetch the current flags (\Seen, \Flagged, etc.)
3. **Append to Target**: Use IMAP `APPEND` command to add the raw message to the target folder with preserved flags
4. **Delete from Source** *(optional)*: If `move=True`, mark the source email for deletion

### Error Handling

- **Connection Failures**: Both source and target connections are validated before transfer
- **Missing Emails**: Returns error if source UID doesn't exist
- **Folder Not Found**: Returns error if target folder doesn't exist (future: auto-create option)
- **Partial Transfers**: If copy succeeds but delete fails, returns `partial` status with details

### Security Considerations

**⚠️ WARNING**: The MCP tool accepts target account credentials as parameters. This means:

1. Credentials are transmitted through the MCP protocol
2. They may appear in logs depending on logging configuration
3. Consider environment variables or secure credential storage for production use

**Best Practice**: For automated workflows, consider:
- Using dedicated config files with restrictive permissions (600)
- Implementing OAuth2 support for Gmail/M365 accounts
- Using app-specific passwords rather than main account passwords

## Testing

```bash
# Install development dependencies
cd ~/imap-mcp
uv pip install -e ".[dev]"

# Run unit tests
pytest tests/test_cross_account.py

# Manual testing via Python
python -c "
from imap_mcp.config import ImapConfig
from imap_mcp.cross_account import CrossAccountTransfer

source = ImapConfig(
    host='mail.example.com',
    username='user1@example.com',
    password='password1',
    port=993,
    use_ssl=True
)

target = ImapConfig(
    host='mail.example.com',
    username='user2@example.com',
    password='password2',
    port=993,
    use_ssl=True
)

with CrossAccountTransfer(source, target) as xfer:
    result = xfer.transfer_email('INBOX', 123, 'Archive', move=False)
    print(result)
"
```

## Future Enhancements

1. **Batch Transfers**: Transfer multiple UIDs in a single operation
2. **Progress Callbacks**: Report progress for long-running bulk transfers
3. **Auto-Folder Creation**: Automatically create target folders if they don't exist
4. **Retry Logic**: Implement exponential backoff for transient failures
5. **OAuth2 Support**: Support OAuth2 authentication for cross-account transfers
6. **Transfer History**: Track successful transfers to prevent duplicates
7. **Filter Support**: Transfer only emails matching specific criteria
8. **Dry Run Mode**: Preview what would be transferred without executing

## Contributing

This feature was developed for the Greater Western Mechanical email automation workflow. Pull requests and issues are welcome!

## License

Same as parent imap-mcp project.

## Credits

- Original imap-mcp by [@non-dirty](https://github.com/non-dirty/imap-mcp)
- Cross-account transfer feature by [@exp0logy](https://github.com/exp0logy)
