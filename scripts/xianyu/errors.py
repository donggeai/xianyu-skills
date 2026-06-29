class XianyuError(Exception):
    """Base error for xianyu-skills."""


class BridgeError(XianyuError):
    """Bridge communication failed."""


class NotLoggedInError(XianyuError):
    """Xianyu account is not logged in."""


class ElementNotFoundError(XianyuError):
    """Expected page element was not found."""
