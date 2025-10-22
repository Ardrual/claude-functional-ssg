#!/usr/bin/env python3
"""
Functional Static Site Generator - CLI Entry Point

This script demonstrates how to use the functional SSG to build a static site.
"""

import sys
from pathlib import Path
from ssg import build_site, create_default_config


def print_success(message: str) -> None:
    """Print success message in green."""
    print(f"\033[92m✓ {message}\033[0m")


def print_error(message: str) -> None:
    """Print error message in red."""
    print(f"\033[91m✗ {message}\033[0m", file=sys.stderr)


def print_info(message: str) -> None:
    """Print info message in blue."""
    print(f"\033[94mℹ {message}\033[0m")


def main() -> int:
    """
    Main entry point for the SSG.

    This demonstrates the complete build process using functional composition.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print_info("Functional Static Site Generator")
    print_info("=" * 50)

    # Create configuration (pure function)
    config = create_default_config(Path.cwd())

    print_info(f"Content directory: {config.content_dir}")
    print_info(f"Template directory: {config.template_dir}")
    print_info(f"Output directory: {config.output_dir}")
    print_info("")

    # Verify directories exist
    if not config.content_dir.exists():
        print_error(f"Content directory not found: {config.content_dir}")
        return 1

    if not config.template_dir.exists():
        print_error(f"Template directory not found: {config.template_dir}")
        return 1

    # Build the site (functional pipeline)
    print_info("Building site...")
    result = build_site(config)

    # Handle result using Either monad pattern
    if result.is_left():
        error_msg = result.get_or("Unknown error")
        print_error(f"Build failed: {error_msg}")
        return 1

    # Get successful results
    output_files = result.get_or(())

    print_success(f"Successfully generated {len(output_files)} pages")
    print_info("")
    print_info("Generated files:")

    # Display generated files
    for output_file in output_files:
        if output_file:
            relative = output_file.relative_to(config.output_dir)
            print(f"  • {relative}")

    print_info("")
    print_success(f"Site built successfully in {config.output_dir}")
    print_info("")
    print_info("To view the site:")
    print_info(f"  cd {config.output_dir}")
    print_info("  python -m http.server 8000")
    print_info("  then open http://localhost:8000")

    return 0


if __name__ == "__main__":
    sys.exit(main())
