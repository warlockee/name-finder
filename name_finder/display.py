"""Rich table output for domain availability results."""

from rich.console import Console
from rich.table import Table

from .verifier import DomainResult

STATUS_MAP = {
    True: ("[green]Available[/green]", True),
    False: ("[red]Taken[/red]", False),
    None: ("[yellow]Unknown[/yellow]", False),
}


def print_results(results: list[DomainResult]) -> None:
    """Print a formatted table of domain availability results."""
    console = Console()

    table = Table(title="Domain Name Search Results", show_lines=False)
    table.add_column("Domain", style="bold")
    table.add_column("Status", justify="center")
    table.add_column("Register", style="dim")

    available_count = 0

    for r in results:
        status_text, is_available = STATUS_MAP.get(r.available, STATUS_MAP[None])
        if is_available:
            available_count += 1
            link = f"https://www.namecheap.com/domains/registration/results/?domain={r.fqdn}"
        else:
            link = ""
        table.add_row(r.fqdn, status_text, link)

    console.print()
    console.print(table)
    console.print(
        f"\nFound [bold green]{available_count}[/bold green] available domain(s) "
        f"out of {len(results)} checked."
    )
