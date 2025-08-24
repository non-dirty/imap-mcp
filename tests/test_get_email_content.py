"""Tests for the get_email_content tool functionality."""

import pytest
import json
from unittest.mock import MagicMock, patch
from datetime import datetime

from mcp.server.fastmcp import Context

from imap_mcp.models import Email, EmailAddress, EmailContent, EmailAttachment
from imap_mcp.imap_client import ImapClient


class TestGetEmailContent:
    """Test the get_email_content tool."""
    
    @pytest.fixture
    def sample_email(self):
        """Create a sample email for testing."""
        return Email(
            message_id="<test123@example.com>",
            subject="Test Email Subject",
            from_=EmailAddress(name="Sender Name", address="sender@example.com"),
            to=[EmailAddress(name="Recipient", address="recipient@example.com")],
            date=datetime(2025, 4, 1, 10, 0, 0),
            content=EmailContent(
                text="This is the plain text content.",
                html="<p>This is the <strong>HTML</strong> content.</p>"
            ),
            attachments=[
                EmailAttachment(
                    filename="document.pdf",
                    content_type="application/pdf",
                    size=1024,
                    content_id="att1",
                    content=b"fake pdf content"
                )
            ],
            flags=["\\Seen"]
        )
    
    @patch('imap_mcp.tools.get_client_from_context')
    @pytest.mark.asyncio
    async def test_get_email_content_success(self, mock_get_client, sample_email):
        """Test successful email content retrieval."""
        # Import the function directly
        from imap_mcp.tools import get_email_content
        
        # Create mock client
        mock_client = MagicMock(spec=ImapClient)
        mock_client.fetch_email.return_value = sample_email
        mock_get_client.return_value = mock_client
        
        # Create mock context
        mock_context = MagicMock(spec=Context)
        
        # Call the function
        result = await get_email_content(
            folder="INBOX",
            uid=123,
            ctx=mock_context,
            include_attachments=True
        )
        
        # Parse result
        result_dict = json.loads(result)
        
        # Verify structure and content
        assert result_dict["uid"] == 123
        assert result_dict["folder"] == "INBOX"
        assert result_dict["subject"] == "Test Email Subject"
        assert result_dict["from"] == "Sender Name <sender@example.com>"
        assert result_dict["to"] == ["Recipient <recipient@example.com>"]
        assert result_dict["content"]["text"] == "This is the plain text content."
        assert result_dict["content"]["html"] == "<p>This is the <strong>HTML</strong> content.</p>"
        assert result_dict["content"]["best_content"] == "This is the plain text content."
        
        # Verify attachment info
        assert len(result_dict["attachments"]) == 1
        assert result_dict["attachments"][0]["filename"] == "document.pdf"
        
        # Verify mock was called correctly
        mock_get_client.assert_called_once_with(mock_context)
        mock_client.fetch_email.assert_called_once_with(123, "INBOX")
    
    @patch('imap_mcp.tools.get_client_from_context')
    @pytest.mark.asyncio
    async def test_get_email_content_not_found(self, mock_get_client):
        """Test handling when email is not found."""
        from imap_mcp.tools import get_email_content
        
        # Mock client returns None for not found
        mock_client = MagicMock(spec=ImapClient)
        mock_client.fetch_email.return_value = None
        mock_get_client.return_value = mock_client
        
        # Create mock context
        mock_context = MagicMock(spec=Context)
        
        # Call the function
        result = await get_email_content(
            folder="INBOX",
            uid=999,
            ctx=mock_context
        )
        
        # Parse result
        result_dict = json.loads(result)
        
        # Verify error handling
        assert "error" in result_dict
        assert "not found" in result_dict["error"]
        assert "999" in result_dict["error"]
        
        # Verify mock was called correctly
        mock_client.fetch_email.assert_called_once_with(999, "INBOX")
    
    @patch('imap_mcp.tools.get_client_from_context')
    @pytest.mark.asyncio
    async def test_get_email_content_without_attachments(self, mock_get_client, sample_email):
        """Test email content retrieval without attachment details."""
        from imap_mcp.tools import get_email_content
        
        # Setup mock
        mock_client = MagicMock(spec=ImapClient)
        mock_client.fetch_email.return_value = sample_email
        mock_get_client.return_value = mock_client
        
        mock_context = MagicMock(spec=Context)
        
        # Call function without attachments
        result = await get_email_content(
            folder="INBOX",
            uid=123,
            ctx=mock_context,
            include_attachments=False
        )
        
        result_dict = json.loads(result)
        
        # Should not include attachment details
        assert "attachments" not in result_dict
        assert result_dict["has_attachments"] == 1