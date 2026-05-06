# Security Policy

## Overview

This KR Integrity Agent is designed with security-first principles to ensure that even with read-write API tokens, **only read operations are permitted** at the code level.

## Security Measures

### 1. Read-Only API Client (`secure_api_client.py`)

The codebase uses a custom `SecureWorkboardClient` that enforces multiple security layers:

#### HTTP Method Restriction
- **Only GET requests allowed** - All POST, PUT, PATCH, DELETE methods are blocked
- Any attempt to use write methods raises a `SecurityException`
- Violations are logged to `api_audit.log`

#### Endpoint Whitelist
- Only pre-approved read-only endpoints can be accessed:
  - `/metric/list` - List metrics/KRs
  - `/metric/mymetrics` - List user's metrics
  - `/metric/get` - Get specific metric
  - `/scorecard/list` - List scorecards
  - `/scorecard/get` - Get specific scorecard
  - `/objective/list` - List objectives
  - `/objective/get` - Get specific objective

- Attempts to access non-whitelisted endpoints are blocked and logged

#### Token Protection
- API token stored as private variable (`_api_token`)
- Token **never** appears in logs, error messages, or console output
- String representation of client object hides token
- Token only used internally for Authorization header

#### Audit Logging
All API requests are logged to `api_audit.log` with:
- Timestamp
- Endpoint accessed
- HTTP method
- Response status
- Any security violations

### 2. Environment Variable Protection

#### `.gitignore`
- `.env` files are excluded from version control
- Prevents accidental token commits
- Also excludes audit logs and credentials

#### `.env.example`
- Provides template without real credentials
- Safe to commit to repository

### 3. Principle of Least Privilege

Even if the Workboard API token has write permissions:
- Code enforces read-only operations
- No way to bypass restrictions without modifying security code
- Changes to `secure_api_client.py` are easily auditable

## For Developers

### Adding New Endpoints

To add a new read-only endpoint to the whitelist:

1. Open `secure_api_client.py`
2. Add endpoint to `ALLOWED_ENDPOINTS` list:
```python
ALLOWED_ENDPOINTS = [
    '/metric/list',
    '/new/endpoint',  # Add here
]
```
3. Test that endpoint works
4. Document in this file

### Write Operations

**Write operations are intentionally blocked.** If you need write capabilities:

1. Create a separate script with explicit write permissions
2. Use a different API token with limited write scope
3. Document the write operation necessity
4. Get approval from team lead
5. Never use the main agent's token for writes

## Security Best Practices

### ✅ Do:
- Keep `.env` file secure and private
- Rotate API tokens regularly
- Review `api_audit.log` periodically
- Use `.env.example` for documentation
- Report security issues immediately

### ❌ Don't:
- Commit `.env` to version control
- Share API tokens via chat/email
- Modify security restrictions without review
- Disable audit logging
- Expose tokens in error messages or logs

## Incident Response

If you suspect token compromise:

1. **Immediately revoke** the token in Workboard settings
2. Generate a new token
3. Update `.env` file
4. Review `api_audit.log` for suspicious activity
5. Notify team lead

## Audit Log Review

Check `api_audit.log` regularly for:
- `BLOCKED` entries (attempted security violations)
- Unusual endpoint access patterns
- Failed authentication attempts
- Unexpected error rates

## Questions?

Security concerns should be raised immediately with the development team.

---

**Last Updated:** 2026-05-05  
**Security Level:** Read-Only Enforced  
**Token Type:** Workboard Scope Token (Read/Write permissions, write blocked by code)
