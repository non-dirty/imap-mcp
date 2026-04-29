"""Cross-account email transfer implementation."""

import logging
from email import message_from_bytes
from email.message import EmailMessage
from typing import Dict, Any, Optional

from imap_mcp.config import ImapConfig
from imap_mcp.imap_client import ImapClient

logger = logging.getLogger(__name__)


class CrossAccountTransfer:
    """Handle email transfers between different IMAP accounts."""
    
    def __init__(self, source_config: ImapConfig, target_config: ImapConfig):
        """Initialize cross-account transfer.
        
        Args:
            source_config: IMAP configuration for source account
            target_config: IMAP configuration for target account
        """
        self.source_config = source_config
        self.target_config = target_config
        self.source_client: Optional[ImapClient] = None
        self.target_client: Optional[ImapClient] = None
    
    def connect(self) -> None:
        """Connect to both source and target IMAP servers."""
        # Create clients with no folder restrictions for cross-account ops
        self.source_client = ImapClient(self.source_config, allowed_folders=None)
        self.target_client = ImapClient(self.target_config, allowed_folders=None)
        
        self.source_client.connect()
        self.target_client.connect()
        logger.info("Connected to both source and target IMAP servers")
    
    def disconnect(self) -> None:
        """Disconnect from both IMAP servers."""
        if self.source_client:
            self.source_client.disconnect()
        if self.target_client:
            self.target_client.disconnect()
        logger.info("Disconnected from IMAP servers")
    
    def transfer_email(
        self,
        source_folder: str,
        source_uid: int,
        target_folder: str,
        move: bool = False,
        preserve_flags: bool = True,
    ) -> Dict[str, Any]:
        """Transfer an email from source account to target account.
        
        Args:
            source_folder: Source folder name
            source_uid: UID of email in source account
            target_folder: Target folder name in destination account
            move: If True, delete from source after copying (default: False)
            preserve_flags: If True, preserve email flags like Seen, Flagged (default: True)
            
        Returns:
            Dictionary with transfer status and details
        """
        if not self.source_client or not self.target_client:
            raise RuntimeError("Must call connect() before transfer_email()")
        
        try:
            # Fetch the raw email message from source
            logger.info(f"Fetching email UID {source_uid} from {source_folder}")
            raw_email = self.source_client.fetch_raw_email(source_uid, source_folder)
            
            if not raw_email:
                return {
                    "status": "error",
                    "message": f"Failed to fetch email UID {source_uid} from source"
                }
            
            # Get email flags if we need to preserve them
            flags = []
            if preserve_flags:
                email_data = self.source_client.fetch_email(source_uid, source_folder)
                if email_data and hasattr(email_data, 'flags'):
                    flags = email_data.flags
            
            # Append to target account
            logger.info(f"Appending email to {target_folder} in target account")
            success = self.target_client.append_email(
                target_folder,
                raw_email,
                flags=flags if preserve_flags else []
            )
            
            if not success:
                return {
                    "status": "error",
                    "message": "Failed to append email to target account"
                }
            
            # If move operation, delete from source
            if move:
                logger.info(f"Deleting email UID {source_uid} from source")
                delete_success = self.source_client.delete_email(source_uid, source_folder)
                if not delete_success:
                    logger.warning("Email copied to target but failed to delete from source")
                    return {
                        "status": "partial",
                        "message": "Email copied to target but deletion from source failed",
                        "source_folder": source_folder,
                        "source_uid": source_uid,
                        "target_folder": target_folder,
                    }
            
            operation = "moved" if move else "copied"
            return {
                "status": "success",
                "message": f"Email {operation} from {self.source_config.username}/{source_folder} "
                          f"to {self.target_config.username}/{target_folder}",
                "source_folder": source_folder,
                "source_uid": source_uid,
                "target_folder": target_folder,
                "operation": "move" if move else "copy",
            }
            
        except Exception as e:
            logger.error(f"Error during cross-account transfer: {e}")
            return {
                "status": "error",
                "message": f"Transfer failed: {str(e)}"
            }
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
        return False
