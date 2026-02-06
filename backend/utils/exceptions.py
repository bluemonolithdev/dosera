"""Custom exception handler for consistent API error responses."""

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF exceptions in a consistent envelope."""
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            "success": False,
            "status_code": response.status_code,
        }
        if isinstance(response.data, dict):
            custom_data["errors"] = response.data
        elif isinstance(response.data, list):
            custom_data["errors"] = {"detail": response.data}
        else:
            custom_data["errors"] = {"detail": str(response.data)}

        response.data = custom_data

    return response
