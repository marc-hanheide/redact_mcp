"""PDF Redaction MCP Server.

This MCP server provides tools for reading and redacting PDF files using PyMuPDF (fitz).
"""

import fitz  # PyMuPDF
from pathlib import Path
from typing import Annotated
from fastmcp import FastMCP, Context
from fastmcp.exceptions import ToolError
from pydantic import Field

# Create the MCP server
mcp = FastMCP(name="PDF Redaction Server")

# Store for loaded PDFs (in-memory, keyed by file path)
_loaded_pdfs: dict[str, fitz.Document] = {}


@mcp.tool
async def load_pdf(
    pdf_path: Annotated[str, Field(description="Path to the PDF file to load")],
    ctx: Context
) -> str:
    """Load a PDF file and make it available for redaction.
    
    This tool loads a PDF file into memory and extracts its text content
    for review. The PDF remains loaded for subsequent redaction operations.
    
    Args:
        pdf_path: Path to the PDF file to load
        ctx: MCP context for logging
        
    Returns:
        The full text content of the PDF
        
    Raises:
        ToolError: If the file doesn't exist or cannot be opened
    """
    try:
        path = Path(pdf_path).resolve()
        
        await ctx.info(f"Loading PDF from: {path}")
        
        if not path.exists():
            raise ToolError(f"PDF file not found: {path}")
        
        if not path.is_file():
            raise ToolError(f"Path is not a file: {path}")
            
        # Open the PDF
        doc = fitz.open(str(path))
        
        # Store the document for later use
        _loaded_pdfs[str(path)] = doc
        
        # Extract text from all pages
        text_content = []
        for page_num, page in enumerate(doc, start=1):
            page_text = page.get_text()
            text_content.append(f"--- Page {page_num} ---\n{page_text}")
        
        full_text = "\n\n".join(text_content)
        
        await ctx.info(f"Successfully loaded PDF with {len(doc)} pages")
        
        return full_text
        
    except ToolError:
        raise
    except Exception as e:
        await ctx.error(f"Failed to load PDF: {str(e)}")
        raise ToolError(f"Failed to load PDF: {str(e)}")


@mcp.tool
async def redact_text(
    pdf_path: Annotated[str, Field(description="Path to the loaded PDF file")],
    text_to_redact: Annotated[str, Field(description="Text string to search for and redact")],
    fill_color: Annotated[tuple[float, float, float], Field(
        description="RGB color for redaction (values 0-1). Default is black (0,0,0)"
    )] = (0, 0, 0),
    ctx: Context = None
) -> str:
    """Redact specific text in a loaded PDF.
    
    This tool searches for all instances of the specified text in the PDF
    and adds redaction annotations over them. The redactions are not yet
    applied to the document - use save_redacted_pdf to apply and save.
    
    Args:
        pdf_path: Path to the PDF file (must be already loaded)
        text_to_redact: The text string to search for and redact
        fill_color: RGB color tuple (0-1 range) for the redaction box. Default is black.
        ctx: MCP context for logging
        
    Returns:
        Summary of redaction operations
        
    Raises:
        ToolError: If the PDF is not loaded or redaction fails
    """
    try:
        path = Path(pdf_path).resolve()
        path_str = str(path)
        
        await ctx.info(f"Redacting text in: {path}")
        
        # Check if PDF is loaded
        if path_str not in _loaded_pdfs:
            raise ToolError(
                f"PDF not loaded. Please load it first using load_pdf: {path}"
            )
        
        doc = _loaded_pdfs[path_str]
        
        # Validate color values
        if not all(0 <= c <= 1 for c in fill_color):
            raise ToolError("RGB color values must be between 0 and 1")
        
        total_redactions = 0
        page_redactions = []
        
        # Search and redact on each page
        for page_num, page in enumerate(doc, start=1):
            # Search for the text
            text_instances = page.search_for(text_to_redact)
            
            if text_instances:
                # Add redaction annotations for each instance
                for inst in text_instances:
                    page.add_redact_annot(inst, fill=fill_color)
                    total_redactions += 1
                
                page_redactions.append(f"Page {page_num}: {len(text_instances)} instance(s)")
        
        if total_redactions == 0:
            await ctx.warning(f"No instances of '{text_to_redact}' found in the PDF")
            return f"No instances of '{text_to_redact}' found in the PDF"
        
        summary = (
            f"Added {total_redactions} redaction(s) for '{text_to_redact}':\n"
            + "\n".join(page_redactions)
            + "\n\nNote: Redactions are marked but not yet applied. "
            + "Use save_redacted_pdf to apply and save the changes."
        )
        
        await ctx.info(f"Added {total_redactions} redaction annotations")
        
        return summary
        
    except ToolError:
        raise
    except Exception as e:
        await ctx.error(f"Failed to redact text: {str(e)}")
        raise ToolError(f"Failed to redact text: {str(e)}")


@mcp.tool
async def redact_area(
    pdf_path: Annotated[str, Field(description="Path to the loaded PDF file")],
    page_number: Annotated[int, Field(description="Page number (1-indexed)", ge=1)],
    x0: Annotated[float, Field(description="Left x coordinate")],
    y0: Annotated[float, Field(description="Top y coordinate")],
    x1: Annotated[float, Field(description="Right x coordinate")],
    y1: Annotated[float, Field(description="Bottom y coordinate")],
    fill_color: Annotated[tuple[float, float, float], Field(
        description="RGB color for redaction (values 0-1). Default is black (0,0,0)"
    )] = (0, 0, 0),
    ctx: Context = None
) -> str:
    """Redact a specific rectangular area on a PDF page.
    
    This tool adds a redaction annotation for a specific rectangular area
    defined by coordinates. The redactions are not yet applied to the document -
    use save_redacted_pdf to apply and save.
    
    Args:
        pdf_path: Path to the PDF file (must be already loaded)
        page_number: Page number to redact (1-indexed)
        x0: Left x coordinate of the rectangle
        y0: Top y coordinate of the rectangle
        x1: Right x coordinate of the rectangle
        y1: Bottom y coordinate of the rectangle
        fill_color: RGB color tuple (0-1 range) for the redaction box. Default is black.
        ctx: MCP context for logging
        
    Returns:
        Confirmation message
        
    Raises:
        ToolError: If the PDF is not loaded, page doesn't exist, or redaction fails
    """
    try:
        path = Path(pdf_path).resolve()
        path_str = str(path)
        
        await ctx.info(f"Redacting area on page {page_number} in: {path}")
        
        # Check if PDF is loaded
        if path_str not in _loaded_pdfs:
            raise ToolError(
                f"PDF not loaded. Please load it first using load_pdf: {path}"
            )
        
        doc = _loaded_pdfs[path_str]
        
        # Validate page number
        if page_number < 1 or page_number > len(doc):
            raise ToolError(
                f"Invalid page number {page_number}. PDF has {len(doc)} pages."
            )
        
        # Validate color values
        if not all(0 <= c <= 1 for c in fill_color):
            raise ToolError("RGB color values must be between 0 and 1")
        
        # Get the page (0-indexed internally)
        page = doc[page_number - 1]
        
        # Create rectangle and add redaction
        rect = fitz.Rect(x0, y0, x1, y1)
        page.add_redact_annot(rect, fill=fill_color)
        
        await ctx.info(f"Added area redaction on page {page_number}")
        
        return (
            f"Added redaction for area ({x0}, {y0}, {x1}, {y1}) on page {page_number}.\n"
            + "Note: Redaction is marked but not yet applied. "
            + "Use save_redacted_pdf to apply and save the changes."
        )
        
    except ToolError:
        raise
    except Exception as e:
        await ctx.error(f"Failed to redact area: {str(e)}")
        raise ToolError(f"Failed to redact area: {str(e)}")


@mcp.tool
async def save_redacted_pdf(
    pdf_path: Annotated[str, Field(description="Path to the loaded PDF file")],
    output_path: Annotated[str | None, Field(
        description="Optional output path. If not provided, appends '_redacted' to the original filename"
    )] = None,
    ctx: Context = None
) -> str:
    """Apply all redactions and save the redacted PDF.
    
    This tool applies all pending redaction annotations to the PDF and saves it.
    By default, it saves to a new file with '_redacted' appended to the original
    filename.
    
    Args:
        pdf_path: Path to the PDF file (must be already loaded)
        output_path: Optional custom output path. If not provided, saves as
                    '<original_name>_redacted.pdf'
        ctx: MCP context for logging
        
    Returns:
        Path to the saved redacted PDF
        
    Raises:
        ToolError: If the PDF is not loaded or save fails
    """
    try:
        path = Path(pdf_path).resolve()
        path_str = str(path)
        
        await ctx.info(f"Saving redacted PDF: {path}")
        
        # Check if PDF is loaded
        if path_str not in _loaded_pdfs:
            raise ToolError(
                f"PDF not loaded. Please load it first using load_pdf: {path}"
            )
        
        doc = _loaded_pdfs[path_str]
        
        # Determine output path
        if output_path:
            out_path = Path(output_path).resolve()
        else:
            # Append '_redacted' to the original filename
            out_path = path.parent / f"{path.stem}_redacted{path.suffix}"
        
        # Count total redactions before applying
        total_redactions = 0
        for page in doc:
            # Apply redactions on this page
            redact_count = page.apply_redactions()
            if redact_count:
                total_redactions += 1  # Note: apply_redactions returns True if any were applied
        
        # Save the document
        doc.save(str(out_path))
        
        await ctx.info(f"Saved redacted PDF to: {out_path}")
        
        return (
            f"Successfully applied redactions and saved to: {out_path}\n"
            f"Redactions applied on {total_redactions} page(s)."
        )
        
    except ToolError:
        raise
    except Exception as e:
        await ctx.error(f"Failed to save redacted PDF: {str(e)}")
        raise ToolError(f"Failed to save redacted PDF: {str(e)}")


@mcp.tool
async def list_loaded_pdfs(ctx: Context = None) -> str:
    """List all currently loaded PDF files.
    
    Returns:
        List of loaded PDF file paths
    """
    if not _loaded_pdfs:
        return "No PDFs currently loaded."
    
    loaded_list = "\n".join(
        f"- {path} ({len(doc)} pages)" 
        for path, doc in _loaded_pdfs.items()
    )
    
    await ctx.info(f"Currently {len(_loaded_pdfs)} PDF(s) loaded")
    
    return f"Currently loaded PDFs:\n{loaded_list}"


@mcp.tool
async def close_pdf(
    pdf_path: Annotated[str, Field(description="Path to the PDF file to close")],
    ctx: Context = None
) -> str:
    """Close a loaded PDF and free its resources.
    
    Args:
        pdf_path: Path to the PDF file to close
        ctx: MCP context for logging
        
    Returns:
        Confirmation message
        
    Raises:
        ToolError: If the PDF is not loaded
    """
    try:
        path = Path(pdf_path).resolve()
        path_str = str(path)
        
        if path_str not in _loaded_pdfs:
            raise ToolError(f"PDF not loaded: {path}")
        
        # Close the document
        _loaded_pdfs[path_str].close()
        del _loaded_pdfs[path_str]
        
        await ctx.info(f"Closed PDF: {path}")
        
        return f"Successfully closed PDF: {path}"
        
    except ToolError:
        raise
    except Exception as e:
        await ctx.error(f"Failed to close PDF: {str(e)}")
        raise ToolError(f"Failed to close PDF: {str(e)}")


# Entry point for running the server
if __name__ == "__main__":
    mcp.run()
