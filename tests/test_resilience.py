
from resilience import classify_error

def test_retryable_errors():
 assert classify_error(RuntimeError('503 temporarily unavailable'))=='retryable'
 assert classify_error(TimeoutError('timed out'))=='retryable'

def test_non_retryable_errors():
 assert classify_error(RuntimeError('401 unauthorized'))=='non_retryable'
