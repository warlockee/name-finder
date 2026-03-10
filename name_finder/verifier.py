"""WHOIS-based domain availability checker."""

import io
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

import whois
from whois.exceptions import PywhoisError, WhoisDomainNotFoundError
from rich.progress import Progress


@dataclass
class DomainResult:
    name: str           # base name, e.g. "vintagenest"
    tld: str            # e.g. "com"
    fqdn: str           # e.g. "vintagenest.com"
    available: bool | None  # True=available, False=taken, None=unknown


def check_domain(fqdn: str) -> bool | None:
    """Check if a single domain is available via WHOIS."""
    try:
        # Suppress noisy socket error messages from whois library
        stderr_backup = sys.stderr
        sys.stderr = io.StringIO()
        try:
            w = whois.whois(fqdn)
        finally:
            sys.stderr = stderr_backup
        # If domain_name is None/empty, domain is likely available
        if w.domain_name is None:
            return True
        return False
    except (PywhoisError, WhoisDomainNotFoundError):
        return True  # WHOIS error / not found = likely available
    except Exception:
        return None  # Unknown / network error


def check_domains(
    names: list[str], tlds: list[str], max_workers: int = 3
) -> list[DomainResult]:
    """Check all name+TLD combinations for availability."""
    pairs = [(name, tld, f"{name}.{tld}") for name in names for tld in tlds]
    results: list[DomainResult] = []

    with Progress() as progress:
        task = progress.add_task("Checking availability...", total=len(pairs))

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for name, tld, fqdn in pairs:
                future = executor.submit(_check_with_delay, fqdn)
                futures[future] = (name, tld, fqdn)

            for future in as_completed(futures):
                name, tld, fqdn = futures[future]
                available = future.result()
                results.append(DomainResult(name=name, tld=tld, fqdn=fqdn, available=available))
                progress.advance(task)

    # Sort: available first, then unknown, then taken
    order = {True: 0, None: 1, False: 2}
    results.sort(key=lambda r: (order.get(r.available, 1), r.fqdn))
    return results


def _check_with_delay(fqdn: str) -> bool | None:
    """Check domain with a small delay to avoid WHOIS rate limiting."""
    time.sleep(0.5)
    return check_domain(fqdn)
