# Subdomain Finder
# Reads a wordlist of prefixes (one per line) and attempts to resolve <prefix>.<domain>
# Prints discovered subdomains and their resolved IPs.

import socket
import sys

def find_subdomains(domain: str, wordlist_path: str, verbose: bool = False):
    """
    For each line in the wordlist, build prefix.domain and try to resolve it.
    Prints only subdomains that resolve successfully (unless verbose=True).
    """
    try:
        with open(wordlist_path, "r", encoding="utf-8") as fh:
            prefixes = [line.strip() for line in fh if line.strip()]
    except FileNotFoundError:
        print(f"Wordlist not found: {wordlist_path}")
        return
    except Exception as e:
        print(f"Error reading wordlist: {e}")
        return

    found_any = False

    for prefix in prefixes:
        fqdn = f"{prefix}.{domain}"  # full subdomain to check, e.g., www.example.com
        try:
            # gethostbyname_ex returns (hostname, aliaslist, ipaddrlist)
            host, aliases, ip_addresses = socket.gethostbyname_ex(fqdn)
            # if resolution succeeded, ip_addresses will be non-empty
            if ip_addresses:
                found_any = True
                ips = ", ".join(ip_addresses)
                alias_str = f" (aliases: {', '.join(aliases)})" if aliases else ""
                print(f"Found: {fqdn} -> {ips}{alias_str}")
            elif verbose:
                print(f"No IPs returned for: {fqdn}")
        except socket.gaierror:
            # failed to resolve
            if verbose:
                print(f"Could not resolve: {fqdn}")
        except Exception as e:
            # any other unexpected error
            if verbose:
                print(f"Error checking {fqdn}: {e}")

    if not found_any:
        print("No subdomains found (try a different wordlist or enable verbose mode).")


if __name__ == "__main__":
    # Interactive input with sensible defaults
    base_domain = input("Enter base domain (e.g., example.com): ").strip()
    if not base_domain:
        print("No domain entered. Exiting.")
        sys.exit(1)

    wordlist_file = input("Enter wordlist path [default: sub_scanner_subdomains.txt]: ").strip() or "sub_scanner_subdomains.txt"
    verbose_input = input("Show unresolved entries? (y/N): ").strip().lower()
    verbose_flag = verbose_input == "y"

    find_subdomains(base_domain, wordlist_file, verbose=verbose_flag)
