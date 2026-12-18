
class OrcaError(Exception):
    """Base class for all ORCA errors."""

    error_type = "ORCA Error"

    def __init__(self, message, line=None, column=None):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(message)

    def __str__(self):
        if self.line is not None and self.column is not None:
            return (
                f"{self.error_type} [Line {self.line}, "
                f"Column {self.column}]: {self.message}"
            )

        return f"{self.error_type}: {self.message}"


class OrcaNameError(OrcaError):
    """Undefined variable or function."""
    error_type = "ORCA Name Error"


class OrcaTypeError(OrcaError):
    """Invalid type used in an operation."""
    error_type = "ORCA Type Error"


class OrcaRuntimeError(OrcaError):
    """Other runtime errors."""
    error_type = "ORCA Runtime Error"


class OrcaSyntaxError(OrcaError):
    """Invalid ORCA syntax with source location."""
    error_type = "ORCA Syntax Error"

