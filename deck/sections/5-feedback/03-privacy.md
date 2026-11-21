---
layout: bullets
title: "Feeding back safely: privacy in eval data"
nodes: [privacy-and-pii-in-eval-data, traffic-sampling-and-logging]
---
- Traces and eval sets built from production are full of user data
- Keep only what you need, for no longer than you need it (GDPR Article 5)
- Automated PII scrubbing helps, but its makers say it won't find everything
- Keep test data and model responses out of CI logs and build artifacts

## Notes
The flywheel only works if you can legally and safely keep the data. GDPR's data-minimisation and storage-limitation principles apply to logs and eval sets just as they do to your product database. Presidio, a widely used PII scrubber, states plainly that there is no guarantee it finds all sensitive information, so combine scrubbing with access control and retention limits. CI tools like promptfoo offer settings to strip responses and test variables from their output.

## Sources
- [GDPR Article 5](https://gdpr-info.eu/art-5-gdpr/)
- [Microsoft Presidio](https://presidio.dataprivacystack.org/)
- practitioner: [promptfoo, CI/CD docs](https://www.promptfoo.dev/docs/integrations/ci-cd/)
