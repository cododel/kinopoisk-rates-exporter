def parse_cookie_string(cookie_str: str) -> dict:
    """
    Parses a cookie string (e.g. 'key1=value1; key2=value2') into a dictionary.
    """
    cookies = {}
    for item in cookie_str.split(';'):
        if '=' in item:
            key, value = item.strip().split('=', 1)
            cookies[key] = value
    return cookies
