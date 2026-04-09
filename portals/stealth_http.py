"""
portals/stealth_http.py — Stealth HTTP wrapper using curl_cffi.

This module provides a drop-in replacement for `requests` that mimics the exactly TLS/JA3
fingerprint of a real Chrome browser to bypass job board anti-bot protections.

If `curl_cffi` is installed, it automatically injects `impersonate="chrome"` into every call.
If `curl_cffi` is missing, it gracefully degrades to standard `requests` with a warning.
"""

import warnings

try:
    from curl_cffi import requests as curl_requests
    from curl_cffi.requests.errors import RequestsError as RequestException
    _HAS_CURL_CFFI = True
except ImportError:
    import requests as curl_requests
    from requests.exceptions import RequestException
    _HAS_CURL_CFFI = False
    warnings.warn(
        "curl_cffi is not installed. Falling back to standard requests. "
        "Job boards may block these requests due to Python TLS fingerprints. "
        "Run `pip install curl_cffi>=0.7.0` to fix this.",
        RuntimeWarning
    )


class StealthRequests:
    """A minimal wrapper around requests that forcefully adds impersonate='chrome'."""

    # Re-export RequestException so callers can catch it normally:
    # `except requests.RequestException:`
    RequestException = RequestException

    def _execute_with_fallback(self, method, url, **kwargs):
        if not _HAS_CURL_CFFI or "impersonate" in kwargs:
            # If user explicitly disabled impersonation or cffi absent, run normally
            return getattr(curl_requests, method)(url, **kwargs)

        # Sequence of browsers to attempt
        targets = ["chrome", "safari", "firefox", None]
        last_exception = None

        for target in targets:
            try:
                kw = dict(kwargs)
                if target is not None:
                    kw["impersonate"] = target
                
                resp = getattr(curl_requests, method)(url, **kw)
                return resp
                
            except RequestException as exc:
                err_msg = str(exc)
                if "TLS" in err_msg or "certificate" in err_msg or "(35)" in err_msg or "http/2" in err_msg.lower():
                    # Protocol/TLS rejection, let's try the next impersonation target
                    last_exception = exc
                    continue
                else:
                    # Generic error (timeout, proxy, 404, etc), no point retrying TLS
                    raise

        if last_exception:
            raise last_exception

    def get(self, url, **kwargs):
        return self._execute_with_fallback("get", url, **kwargs)

    def post(self, url, **kwargs):
        return self._execute_with_fallback("post", url, **kwargs)

    def Session(self):
        """Return a Session object (impersonating Chrome if available)."""
        if _HAS_CURL_CFFI:
            return curl_requests.Session(impersonate="chrome")
        return curl_requests.Session()


# Expose singleton instance as `requests` drop-in replacement
stealth_requests = StealthRequests()
