"""Fetch and print a dad joke from https://icanhazdadjoke.com/ using httpx.

Usage:
    python main.py         # run synchronous version
    python main.py --async # run async version (uses httpx.AsyncClient)
"""

from __future__ import annotations

import argparse
import sys
from typing import Optional

# lazy import httpx inside functions so we can show a helpful error if it's missing


API_URL = "https://icanhazdadjoke.com/"
HEADERS = {"Accept": "application/json", "User-Agent": "uv_demo/1.0 (https://example.local)"}


def fetch_joke(timeout: float = 5.0) -> str:
	"""Synchronously fetch a dad joke and return the joke string.

	Raises an exception on network or HTTP errors.
	"""
	try:
		import httpx
	except ImportError as e:
		raise RuntimeError(
			"httpx is not installed. Install it with: pip install httpx"
		) from e

	try:
		resp = httpx.get(API_URL, headers=HEADERS, timeout=timeout)
		resp.raise_for_status()
		data = resp.json()
		return data.get("joke") or "(no joke in response)"
	except httpx.HTTPStatusError as e:
		raise RuntimeError(f"Bad response {e.response.status_code}: {e.response.text}") from e
	except httpx.RequestError as e:
		raise RuntimeError(f"Request failed: {e}") from e


async def fetch_joke_async(timeout: float = 5.0) -> str:
	"""Asynchronously fetch a dad joke and return the joke string."""
	try:
		import httpx
	except ImportError as e:
		raise RuntimeError(
			"httpx is not installed. Install it with: pip install httpx"
		) from e

	try:
		async with httpx.AsyncClient(timeout=timeout) as client:
			resp = await client.get(API_URL, headers=HEADERS)
			resp.raise_for_status()
			data = resp.json()
			return data.get("joke") or "(no joke in response)"
	except httpx.HTTPStatusError as e:
		raise RuntimeError(f"Bad response {e.response.status_code}: {e.response.text}") from e
	except httpx.RequestError as e:
		raise RuntimeError(f"Request failed: {e}") from e


def _parse_args() -> argparse.Namespace:
	p = argparse.ArgumentParser(description="Fetch a dad joke from icanhazdadjoke.com")
	p.add_argument("--async", dest="use_async", action="store_true", help="use async httpx client")
	return p.parse_args()


def main() -> int:
	args = _parse_args()
	try:
		if args.use_async:
			import asyncio

			joke = asyncio.run(fetch_joke_async())
		else:
			joke = fetch_joke()
	except Exception as e:  # broad catch to print friendly error
		print(f"Error: {e}", file=sys.stderr)
		return 2

	print(joke)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())

