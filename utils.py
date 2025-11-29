import hashlib
import base64
import re

def md5_base64_password(password):
    digest = hashlib.md5(password.encode()).digest()
    return "{MD5}" + base64.b64encode(digest).decode()

def prepare_ldap_filter(ldap_str):
    if not ldap_str.startswith('('):
        return ldap_str
    balance = 0
    end_index = -1
    for i, char in enumerate(ldap_str):
        if char == '(':
            balance += 1
        elif char == ')':
            balance -= 1
        if balance == 0 and i > 0:
            end_index = i
            break
    if end_index != -1:
        first_filter = ldap_str[:end_index + 1]
        return first_filter
    else:
        return ldap_str