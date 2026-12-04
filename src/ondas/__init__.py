"""ondas: low-latency audio monitor, scope, spectrum and MIDI chord viewer."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("ondas")
except PackageNotFoundError:  # running from a source tree without installation
    __version__ = "0.0.0"
