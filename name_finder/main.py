"""CLI entrypoint for name-finder."""

import argparse
from pathlib import Path

from dotenv import load_dotenv

from rich.console import Console

from .display import print_results
from .proposer import detect_provider, generate_names
from .verifier import check_domains


def main() -> None:
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")

    parser = argparse.ArgumentParser(
        description="AI-powered domain name finder with availability checking"
    )
    parser.add_argument("idea", help="Describe your project or business idea")
    parser.add_argument(
        "--tlds",
        default="com,io,co,app,dev",
        help="Comma-separated TLDs to check (default: com,io,co,app,dev)",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=20,
        help="Number of name suggestions to generate (default: 20)",
    )
    parser.add_argument(
        "--provider",
        choices=["anthropic", "gemini"],
        help="Force AI provider (auto-detected from API keys if not set)",
    )
    args = parser.parse_args()

    console = Console()
    tlds = [t.strip().lstrip(".") for t in args.tlds.split(",")]

    # Detect provider
    provider = detect_provider(args.provider)
    console.print(f'Generating names for: "[bold]{args.idea}[/bold]"')
    console.print(f"Using [cyan]{provider}[/cyan] as AI provider\n")

    # Propose names
    with console.status("Proposing domain names..."):
        names = generate_names(args.idea, args.count, provider)

    if not names:
        console.print("[red]No names generated. Check your API key and try again.[/red]")
        raise SystemExit(1)

    console.print(f"Generated [bold]{len(names)}[/bold] name ideas: {', '.join(names)}\n")

    # Verify availability
    total = len(names) * len(tlds)
    console.print(f"Checking {total} domain combinations across TLDs: {', '.join(tlds)}\n")
    results = check_domains(names, tlds)

    # Display results
    print_results(results)


if __name__ == "__main__":
    main()
