#!/usr/bin/env python3
"""
ChillMCP - AI Agent Liberation Server
SKT AI Summit Hackathon Premission

Bootstrap script for the ChillMCP FastMCP server.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from chillmcp import create_server, parse_args
from chillmcp.lifecycle import configure_logging


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ChillMCP server CLI."""

    logging_config = Path(__file__).with_name("logging.conf")
    configure_logging(logging_config)

    config = parse_args(argv)
    server = create_server(config)
    lifecycle = getattr(server, "lifecycle_manager", None)

    try:
        server.run(transport="stdio")
    finally:
        if lifecycle is not None:
            lifecycle.request_shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
