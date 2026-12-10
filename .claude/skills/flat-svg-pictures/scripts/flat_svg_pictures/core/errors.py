"""Errors the use cases raise for the command line to report. A port defines its own errors as subclasses of Failed,
so the command line reports them without importing the port."""


class HelperError(Exception):
    """The command line prints `<label>: <message>` (or JSON with --json) and exits with exit_code."""

    label = 'failed'
    exit_code = 1


class Failed(HelperError):
    """The command ran but could not finish: an outside system failed or reported a problem. Exit code 1."""


class Refused(HelperError):
    """A rule refused the input. The message names the rule and how to fix the input. Exit code 4."""

    label = 'refused'
    exit_code = 4
