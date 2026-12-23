import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """
    Custom exception handler for REST framework that handles various types of exceptions
    and provides consistent error responses.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    # Log the error
    logger.error(f"Exception occurred: {exc}", exc_info=True,
                extra={
                    'view': context['view'].__class__.__name__,
                    'request_path': context['request'].path,
                    'request_method': context['request'].method,
                })

    if response is None:
        # Handle Django ValidationError
        if isinstance(exc, DjangoValidationError):
            return Response(
                {'detail': exc.messages},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Handle unexpected errors
        return Response(
            {'detail': 'An unexpected error occurred.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Customize the error response format
    if isinstance(exc, DRFValidationError):
        response.data = {
            'detail': 'Validation error',
            'errors': response.data
        }
    
    return response 