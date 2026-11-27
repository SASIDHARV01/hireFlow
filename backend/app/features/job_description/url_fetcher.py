import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup


MAX_RESPONSE_SIZE = 2 * 1024 * 1024
MAX_REDIRECTS = 3

ALLOWED_SCHEMES = {
    "http",
    "https",
}


class JobDescriptionURLFetchError(Exception):
    pass


def validate_public_url(url: str) -> None:
    parsed = urlparse(url)

    if parsed.scheme not in ALLOWED_SCHEMES:
        raise JobDescriptionURLFetchError(
            "Only HTTP and HTTPS URLs are supported."
        )

    if not parsed.hostname:
        raise JobDescriptionURLFetchError(
            "URL hostname is missing."
        )

    hostname = parsed.hostname.lower()

    if hostname in {
        "localhost",
        "localhost.localdomain",
    }:
        raise JobDescriptionURLFetchError(
            "Local network URLs are not allowed."
        )

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (
                443 if parsed.scheme == "https" else 80
            ),
        )
    except socket.gaierror as exc:
        raise JobDescriptionURLFetchError(
            "Unable to resolve the URL hostname."
        ) from exc

    for address in addresses:
        ip_string = address[4][0]

        try:
            ip = ipaddress.ip_address(ip_string)
        except ValueError:
            continue

        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            raise JobDescriptionURLFetchError(
                "Private or local network URLs are not allowed."
            )


async def fetch_html(
    url: str,
) -> str:
    current_url = url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(compatible; HireFlow/1.0)"
        ),
    }

    timeout = httpx.Timeout(
        10.0,
        connect=5.0,
    )

    async with httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=False,
        headers=headers,
    ) as client:

        for _ in range(MAX_REDIRECTS + 1):
            validate_public_url(
                current_url
            )

            try:
                async with client.stream(
                    "GET",
                    current_url,
                ) as response:

                    if response.status_code in {
                        301,
                        302,
                        303,
                        307,
                        308,
                    }:
                        location = response.headers.get(
                            "location"
                        )

                        if not location:
                            raise JobDescriptionURLFetchError(
                                "Invalid redirect response."
                            )

                        current_url = urljoin(
                            current_url,
                            location,
                        )

                        continue

                    response.raise_for_status()

                    content_type = (
                        response.headers
                        .get("content-type", "")
                        .lower()
                    )

                    if (
                        "text/html"
                        not in content_type
                    ):
                        raise JobDescriptionURLFetchError(
                            "The URL does not point to an HTML page."
                        )

                    chunks: list[bytes] = []
                    total_size = 0

                    async for chunk in response.aiter_bytes():
                        total_size += len(chunk)

                        if total_size > MAX_RESPONSE_SIZE:
                            raise JobDescriptionURLFetchError(
                                "The webpage is too large to process."
                            )

                        chunks.append(chunk)

                    return b"".join(chunks).decode(
                        response.encoding or "utf-8",
                        errors="replace",
                    )

            except httpx.HTTPStatusError as exc:
                raise JobDescriptionURLFetchError(
                    f"Job page returned HTTP {exc.response.status_code}."
                ) from exc

            except httpx.RequestError as exc:
                raise JobDescriptionURLFetchError(
                    "Unable to fetch the Job Description URL."
                ) from exc

        raise JobDescriptionURLFetchError(
            "Too many redirects."
        )
def extract_job_page_text(
    html: str,
) -> str:
    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    for element in soup(
        [
            "script",
            "style",
            "noscript",
            "svg",
            "nav",
            "footer",
        ]
    ):
        element.decompose()

    text = soup.get_text(
        separator="\n",
    )

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    extracted_text = "\n".join(
        lines
    ).strip()

    if len(extracted_text) < 50:
        raise JobDescriptionURLFetchError(
            "Not enough readable Job Description text was found on the page."
        )

    return extracted_text