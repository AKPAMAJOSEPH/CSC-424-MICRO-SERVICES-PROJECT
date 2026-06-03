"""
Custom Exception Handler.
Provides secure, consistent error responses without leaking internals.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Wraps DRF's default exception handler with a uniform error envelope.
    Ensures no internal stack traces or sensitive data leak to clients.
    """
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            'success': False,
            'status_code': response.status_code,
            'errors': response.data,
        }
        response.data = custom_data
        return response

    # Unhandled exceptions -> generic 500
    return Response(
        {
            'success': False,
            'status_code': 500,
            'errors': {'detail': 'An unexpected error occurred.'},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
