# Project Summary

## redact_mcp - PDF Redaction MCP Server

### Overview
A production-ready Model Context Protocol (MCP) server built with FastMCP 2 and PyMuPDF that provides comprehensive PDF redaction capabilities for use with AI assistants like Claude.

### Key Features
- ✅ Load and read PDF files with full text extraction
- ✅ Text-based redaction (search and redact specific strings)
- ✅ Area-based redaction (redact rectangular regions by coordinates)
- ✅ Customizable redaction appearance (RGB color selection)
- ✅ Automatic filename generation for redacted PDFs
- ✅ Memory management (close PDFs to free resources)
- ✅ Comprehensive error handling with MCP ToolError
- ✅ Context logging for transparency
- ✅ Multiple transport options (stdio, HTTP)

### Architecture

#### Technology Stack
- **FastMCP 2.12+**: MCP server framework
- **PyMuPDF 1.24+**: PDF manipulation library
- **Python 3.13+**: Programming language
- **uv**: Package management

#### Project Structure
```
redact_mcp/
├── src/
│   └── redact_mcp/
│       ├── __init__.py          # Package exports
│       └── server.py            # Main MCP server with 6 tools
├── examples/
│   ├── create_test_pdf.py       # Generate test PDFs
│   ├── test_integration.py      # Integration test suite
│   ├── usage_example.py         # HTTP client example
│   ├── test_document.pdf        # Sample PDF
│   └── test_document_redacted.pdf  # Sample output
├── pyproject.toml               # Package configuration
├── README.md                    # Full documentation
├── QUICKSTART.md               # Quick start guide
└── test_server.py              # Simple server test
```

#### Available Tools

1. **load_pdf** - Load a PDF and extract text
2. **redact_text** - Redact specific text strings
3. **redact_area** - Redact rectangular areas by coordinates
4. **save_redacted_pdf** - Apply redactions and save
5. **list_loaded_pdfs** - List currently loaded PDFs
6. **close_pdf** - Close a PDF and free memory

### Implementation Details

#### Design Decisions

1. **In-Memory Storage**: PDFs are kept in memory during the session for fast access. Trade-off: memory usage vs. speed.

2. **Lazy Redaction**: Redaction annotations are added but not applied until save_redacted_pdf is called. This allows multiple redactions before committing.

3. **Automatic Naming**: By default, redacted PDFs are saved with "_redacted" suffix to prevent accidental overwrites.

4. **Path Resolution**: All paths are resolved to absolute paths to avoid ambiguity.

5. **Error Handling**: Uses FastMCP's ToolError for proper MCP error propagation, with descriptive messages.

6. **Context Logging**: All operations log to MCP context for transparency to the user.

#### Security Considerations

- PDFs are only accessible from the local filesystem
- No network access or remote PDF loading
- Redactions are permanently applied when saved
- No temporary files created during operation

#### Testing

- ✅ Unit-level testing via integration test
- ✅ End-to-end workflow testing
- ✅ Error handling verification
- ✅ Sample PDFs with sensitive data patterns

### Usage Patterns

#### Basic Workflow
```
1. load_pdf(path) → View content
2. redact_text(path, sensitive_string) → Mark for redaction
3. redact_text(path, another_string) → Add more redactions
4. save_redacted_pdf(path) → Apply and save
5. close_pdf(path) → Clean up
```

#### Integration Points

**Claude Desktop**:
```json
{
  "mcpServers": {
    "pdf-redaction": {
      "command": "uv",
      "args": ["--directory", "/path/to/redact_mcp", "run", "fastmcp", "run", "redact_mcp.server:mcp"]
    }
  }
}
```

**HTTP Client**:
```python
from fastmcp import Client
client = Client("http://localhost:8000/mcp")
```

### Performance Characteristics

- **Load time**: O(n) where n = number of pages
- **Text redaction**: O(n*m) where n = pages, m = text instances
- **Area redaction**: O(1) per area
- **Memory usage**: Proportional to PDF size (kept in memory)
- **Save time**: O(n) where n = pages with redactions

### Limitations (Current Version)

1. **No image redaction**: Only text redaction is implemented
2. **Non-persistent storage**: PDFs must be reloaded after server restart
3. **Single session**: No multi-user support
4. **No OCR**: Can't redact text in images/scanned documents
5. **No regex patterns**: Only exact string matching

### Future Enhancements (Potential)

- [ ] Image redaction support
- [ ] Regular expression pattern matching
- [ ] OCR integration for scanned documents
- [ ] Persistent storage layer
- [ ] Batch processing of multiple PDFs
- [ ] Redaction templates/profiles
- [ ] Audit logging
- [ ] Preview before applying redactions

### Development Status

**Version**: 0.1.0
**Status**: Production-ready for text redaction
**Last Updated**: October 2025
**Python Version**: 3.13+

### Dependencies

**Runtime**:
- fastmcp >= 2.12.0
- PyMuPDF >= 1.24.0

**Development**:
- uv (package manager)

### Testing

Run the integration test:
```bash
uv run python examples/test_integration.py
```

Expected output:
- ✓ All 8 test steps pass
- ✓ Redacted PDF created with redactions applied
- ✓ File size verification

### Documentation

- **README.md**: Complete usage guide and API reference
- **QUICKSTART.md**: Quick start for new users
- **examples/**: Working code examples
- **Inline docstrings**: Comprehensive function documentation

### Standards Compliance

- ✅ MCP Protocol 2025-06-18 specification
- ✅ FastMCP 2 best practices
- ✅ Python type hints throughout
- ✅ PEP 8 style guide
- ✅ Comprehensive error handling

### Deployment Options

1. **Local (stdio)**: Direct integration with MCP clients
2. **HTTP**: Remote access via network
3. **FastMCP Cloud**: Hosted deployment (recommended)
4. **Self-hosted**: Docker/container deployment

### License

[Specify your license]

### Contributing

Contributions welcome! Focus areas:
- Image redaction support
- Regex pattern matching
- OCR integration
- Performance optimizations

### Support

- Issues: GitHub Issues
- Documentation: README.md, QUICKSTART.md
- Examples: examples/ directory

### Acknowledgments

Built with:
- [FastMCP](https://gofastmcp.com/) - MCP server framework
- [PyMuPDF](https://pymupdf.readthedocs.io/) - PDF manipulation
- [Model Context Protocol](https://modelcontextprotocol.io/) - Protocol specification
