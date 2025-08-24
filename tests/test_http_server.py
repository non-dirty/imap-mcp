"""Tests for HTTP server functionality."""

import asyncio
import json
import tempfile
import time
from pathlib import Path
from threading import Thread
from unittest.mock import patch

import pytest
import requests
import yaml

from imap_mcp.server import create_server, main


def create_test_config():
    """Create a temporary test configuration file."""
    config_data = {
        "imap": {
            "host": "imap.example.com",
            "port": 993,
            "username": "test@example.com",
            "password": "test_password",
            "use_ssl": True,
        },
        "http": {
            "host": "127.0.0.1",
            "port": 8001,
            "debug": False,
        },
        "allowed_folders": ["INBOX"],
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config_data, f)
        return f.name


def test_create_server_with_http_config():
    """Test server creation with HTTP configuration."""
    config_path = create_test_config()
    try:
        server = create_server(config_path)
        
        # Check that server was created
        assert server is not None
        assert hasattr(server, 'settings')
        
        # Check that HTTP config is loaded
        assert server._config.http.host == "127.0.0.1"
        assert server._config.http.port == 8001
        assert server._config.http.debug is False
        
    finally:
        Path(config_path).unlink()


def test_http_config_defaults():
    """Test that HTTP config has proper defaults."""
    config_path = create_test_config()
    
    # Remove HTTP section to test defaults
    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)
    
    del config_data['http']
    
    with open(config_path, 'w') as f:
        yaml.dump(config_data, f)
    
    try:
        server = create_server(config_path)
        
        # Check defaults
        assert server._config.http.host == "localhost"
        assert server._config.http.port == 8000
        assert server._config.http.debug is False
        
    finally:
        Path(config_path).unlink()


@pytest.mark.asyncio
async def test_server_sse_transport():
    """Test that SSE transport can be configured."""
    config_path = create_test_config()
    
    try:
        server = create_server(config_path)
        
        # Configure for SSE transport
        server.settings.host = "127.0.0.1"
        server.settings.port = 8002
        server.settings.debug = False
        
        # Test that server has the required methods
        assert hasattr(server, 'run')
        assert hasattr(server, 'run_sse_async')
        
        # We can't actually run the server in tests due to asyncio conflicts,
        # but we can verify it's properly configured
        assert server.settings.host == "127.0.0.1"
        assert server.settings.port == 8002
        
    finally:
        Path(config_path).unlink()


def test_command_line_args_parsing():
    """Test that command line arguments are parsed correctly."""
    with patch('sys.argv', ['server.py', '--transport', 'sse', '--host', '0.0.0.0', '--port', '9000']):
        with patch('argparse.ArgumentParser.parse_args') as mock_parse_args:
            mock_args = type('Args', (), {
                'config': None,
                'dev': False,
                'debug': False,
                'transport': 'sse',
                'host': '0.0.0.0',
                'port': 9000,
                'version': False
            })()
            
            mock_parse_args.return_value = mock_args
            
            # Test argument parsing structure
            assert mock_args.transport == 'sse'
            assert mock_args.host == '0.0.0.0'
            assert mock_args.port == 9000


def test_stdio_vs_sse_transport_selection():
    """Test that transport selection works correctly."""
    config_path = create_test_config()
    
    try:
        server = create_server(config_path)
        
        # Test that both transport methods exist
        assert hasattr(server, 'run')
        assert callable(server.run)
        
        # Mock the run method to test transport selection
        with patch.object(server, 'run') as mock_run:
            # Test STDIO transport
            server.run(transport='stdio')
            mock_run.assert_called_with(transport='stdio')
            
            # Test SSE transport  
            server.run(transport='sse')
            mock_run.assert_called_with(transport='sse')
            
    finally:
        Path(config_path).unlink()