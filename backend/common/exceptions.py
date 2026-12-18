from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    # Call REST framework's default exception handler first to get standard response
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            'success': False,
            'status_code': response.status_code,
            'message': 'An error occurred during request processing.',
            'errors': response.data
        }
        
        # Extract a clean top-level message if available
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                custom_data['message'] = str(response.data['detail'])
            elif 'message' in response.data:
                custom_data['message'] = str(response.data['message'])
            elif 'non_field_errors' in response.data and response.data['non_field_errors']:
                custom_data['message'] = str(response.data['non_field_errors'][0])
            elif response.data:
                first_key = next(iter(response.data))
                val = response.data[first_key]
                if isinstance(val, list) and val:
                    custom_data['message'] = f"{first_key}: {val[0]}"
                else:
                    custom_data['message'] = f"{first_key}: {val}"
        elif isinstance(response.data, list) and len(response.data) > 0:
            custom_data['message'] = str(response.data[0])

        response.data = custom_data
        return response

    # If unhandled server exception (500)
    logger.exception(f"Unhandled Exception: {exc}", exc_info=context.get('request'))
    return Response({
        'success': False,
        'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
        'message': 'An unexpected server error occurred. Please try again later.',
        'errors': None
    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

