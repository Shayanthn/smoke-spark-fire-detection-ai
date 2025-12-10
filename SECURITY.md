# Security Policy

## 🔒 Supported Versions

We release patches for security vulnerabilities in the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 2.0.x   | ✅ Yes             |
| 1.0.x   | ⚠️ Security fixes only |
| < 1.0   | ❌ No              |

## 🐛 Reporting a Vulnerability

We take the security of FLARE seriously. If you discover a security vulnerability, please follow these steps:

### How to Report

**DO NOT** open a public GitHub issue for security vulnerabilities.

Instead:
1. **Email**: Send details to shayanthn78@gmail.com with subject "SECURITY: [Brief Description]"
2. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

### What to Expect

- **Acknowledgment**: Within 48 hours
- **Assessment**: Within 7 days
- **Fix Timeline**: Depends on severity
  - Critical: 1-7 days
  - High: 7-14 days
  - Medium: 14-30 days
  - Low: 30-90 days
- **Credit**: You'll be credited in the security advisory (unless you prefer to remain anonymous)

## 🛡️ Security Measures

### Current Security Features

- ✅ Input validation for all parameters
- ✅ Resource cleanup on exit
- ✅ Error handling for camera failures
- ✅ No remote code execution vulnerabilities
- ✅ No sensitive data storage

### Known Limitations

- ⚠️ Audio alerts use Windows system calls (Windows only)
- ⚠️ Camera access requires system permissions
- ⚠️ No encryption for log files (local storage only)

## 🔐 Best Practices

### For Users

1. **Keep Updated**: Always use the latest version
2. **Verify Source**: Download only from official GitHub repository
3. **Check Hash**: Verify file integrity before running
4. **Review Code**: FLARE is open source - review before deploying
5. **Network Security**: Don't expose camera streams without encryption

### For Developers

1. **Validate Input**: All user inputs must be validated
2. **Handle Errors**: Use try-except blocks appropriately
3. **Sanitize Output**: Clean data before logging or displaying
4. **Review Dependencies**: Keep dependencies updated
5. **Test Security**: Include security tests in CI/CD

## 🚨 Vulnerability Disclosure Policy

### Our Commitment

- We will investigate all legitimate reports
- We will keep you informed of progress
- We will credit researchers (if desired)
- We will not take legal action against security researchers

### Responsible Disclosure

We ask that you:
- Give us reasonable time to fix issues before public disclosure
- Do not exploit vulnerabilities beyond proof-of-concept
- Do not access or modify other users' data
- Do not perform attacks that could harm availability

## 📝 Security Updates

Security patches will be released via:
- GitHub Security Advisories
- Git tags with version updates
- Changelog entries marked with 🔒

## 🏆 Security Hall of Fame

We recognize security researchers who help make FLARE safer:

| Researcher | Vulnerability | Date | Severity |
|------------|---------------|------|----------|
| -          | -             | -    | -        |

*Be the first to contribute!*

## ⚖️ Legal

### Safe Harbor

We support safe harbor for security researchers who:
- Report vulnerabilities responsibly
- Follow this security policy
- Act in good faith
- Do not cause harm

### Scope

**In Scope:**
- FLARE application code
- Dependencies with known vulnerabilities
- Configuration security issues
- Authentication/authorization bypasses (if applicable)

**Out of Scope:**
- Social engineering attacks
- Physical security attacks
- Third-party services (OpenCV, Python, etc.)
- Issues in example/demo code

## 📞 Contact

For security issues only:
- 📧 **Email**: shayanthn78@gmail.com
- 🔒 **PGP Key**: Available on request

For general issues:
- 💬 **GitHub Issues**: [Report here](https://github.com/shayanthn/flare-fire-detection/issues)

## 📚 Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CVE Database](https://cve.mitre.org/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)

---

**Last Updated**: December 10, 2025

**Made with ❤️ and 🔒 by Shayan Taherkhani**
