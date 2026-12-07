Security Policy

Project: MiseOS · GoodShyt Group Inc.
Policy version: 1.0
Last updated: December 6, 2026

Supported Versions

Security maintenance targets the current MiseOS release line. Users should upgrade to the latest maintainer-approved patch release within that line.

Version	Supported
0.2.x	:white_check_mark: Targeted for security maintenance
0.1.x and earlier	:x: Not supported
main	:warning: Development branch; best-effort fixes
1.0.0-security-rc1	:warning: Security tooling preview; not a production release

Independent MiseOS packages and integrations follow their own published support policies, where available. An unlisted version is not automatically supported. Support does not guarantee that a release is free from vulnerabilities.

Reporting a Vulnerability

Report suspected security vulnerabilities privately through the affected repository’s Security → Report a vulnerability option, if enabled.

Alternatively, contact:

* Security contact: Deonté O’dell Watts
* Email: deonte@goodshyt.fun
* Subject: MiseOS Security Disclosure
* Organization: GoodShyt Group Inc.

Do not open public issues, pull requests, or discussions containing undisclosed vulnerabilities, exploit details, credentials, or sensitive user information.

Required Information

Include the following when submitting a vulnerability report:

* Affected component and version or commit.
* Description of the vulnerability.
* Minimal reproducible steps.
* Expected and observed behavior.
* Potential security impact.
* Sanitized supporting evidence.
* Suggested remediation, if available.

Never send private keys, seed phrases, access tokens, or personal data.

Response Targets

Stage	Target
Initial acknowledgment	Within 3 business days
Preliminary triage	Within 7 business days
Progress updates	Every 14 calendar days while open
Critical and high-severity remediation	As soon as practical
Coordinated disclosure	Normally within 90 calendar days

These are best-effort targets, not contractual guarantees. Active exploitation and risks to funds, credentials, or sensitive data receive priority.

Accepted reports will receive a severity assessment, remediation plan, and progress updates.

Declined, duplicate, or out-of-scope reports will receive an explanation where practical. Reporters may provide additional evidence for reconsideration.

Public disclosure and optional researcher credit will be coordinated with the reporter. A CVE may be requested when appropriate; assignment is not guaranteed.

Scope

The security policy covers maintainer-controlled MiseOS components, including:

* Agent orchestration and tool permissions.
* APIs and communication protocols.
* Authentication and authorization.
* Secrets management and data isolation.
* Smart contracts and payment integrations.
* Software dependencies and packages.
* GitHub Actions and CI/CD workflows.
* Build artifacts and release integrity.
* Software supply-chain security.

Third-party services, accounts, and infrastructure outside maintainer control should be reported to their respective owners. Testing must be limited to systems you own or have explicit authorization to test.

Security Updates and Patch Management

MiseOS uses a review-gated security maintenance model.

Where configured and enabled, Dependabot monitors dependencies, scheduled and pull-request scans evaluate known advisories, and CodeQL performs supported code analysis.

The proposed security patch workflow produces candidate changes for review rather than automatically merging them.

High and critical findings are intended to block the dependency scan. Missing lockfiles and invalid audit results must fail closed.

Security changes require applicable tests and maintainer approval before release. Exceptions must be documented and approved; automated scanning does not replace manual review.

Responsible Disclosure

Good-faith security research is welcome.

Researchers must minimize impact, use test accounts and environments, avoid accessing or retaining other people’s data, and stop testing if sensitive data or funds are exposed.

Do not perform denial-of-service testing, social engineering, destructive actions, or unauthorized access.

For blockchain research, use local networks or authorized test environments rather than exploiting live contracts.

Coordinate public disclosure through the private reporting channel.

No monetary bounty is promised by this policy. It does not grant permission to test third-party systems or create a legal safe-harbor agreement.

⸻

Security contact: Deonté O’dell Watts
Organization: GoodShyt Group Inc.
ORCID: 0009-0005-8586-3650
Email: deonte@goodshyt.fun
