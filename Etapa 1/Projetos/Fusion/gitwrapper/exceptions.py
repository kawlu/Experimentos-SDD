class GitWrapperError(Exception):
    """Base for public GitWrapper failures."""


class ValidationError(GitWrapperError):
    pass


class InvalidSearchSyntaxError(GitWrapperError):
    pass


class AuthenticationRequiredError(GitWrapperError):
    pass


class InvalidCredentialsError(GitWrapperError):
    pass


class PermissionDeniedError(GitWrapperError):
    pass


class RateLimitError(GitWrapperError):
    pass


class CommunicationError(GitWrapperError):
    pass


class TimeoutError(CommunicationError):
    pass


class ServiceUnavailableError(GitWrapperError):
    pass


class InvalidResponseError(GitWrapperError):
    pass
