# IT Security Incident Response SOP

## Severity Classification
Incidents are classified into three severity levels:
- Severity 1 (Critical): Active data breach, ransomware, or complete service outage affecting production systems. Response required within 15 minutes.
- Severity 2 (High): Suspected unauthorized access or a vulnerability actively being exploited. Response required within 1 hour.
- Severity 3 (Medium): Policy violations, phishing attempts, or isolated malware detections. Response required within 4 business hours.

## Escalation Process
All incidents must first be reported to the Security Operations Center (SOC) via the internal ticketing system or the 24/7 hotline. Severity 1 incidents automatically page the on-call Incident Commander and notify the CISO. Severity 2 incidents are assigned to a security analyst within one hour. Severity 3 incidents are logged and reviewed during the next business day triage meeting.

## Containment
Upon confirmation of a Severity 1 or 2 incident, the affected system must be isolated from the network within 30 minutes to prevent lateral movement. Credentials associated with the affected system must be rotated immediately.

## Post-Incident Review
Every Severity 1 incident requires a formal post-incident review within 5 business days, documenting root cause, timeline, and remediation steps. The review is shared with engineering leadership and archived in the compliance repository.
