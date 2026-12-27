# Everinward Reflection Room

A private, owner-only conversational AI preview. This is separate from GitHub Pages, which remains unchanged. The Netlify project must be private on a credit-based Free plan. The function rejects unauthenticated and non-production requests, checks request origin and consent, and bounds message length, response tokens and AI reply attempts. The Netlify AI Gateway supplies credentials at runtime; do not add keys to GitHub.

The chat history is in memory on the visitor's device. The server sends recent messages to Netlify AI Gateway/OpenAI only when the visitor submits a message; it stores no conversations. An immutable slot marker in Netlify Blobs limits attempted replies to 100 per UTC month, with no user messages in the store. The project is educational, not therapy or crisis care.

Local tests: cd private-chat && npm ci && npm run check. Tests use mock model and quota calls; live generation needs a production Netlify deploy and successful owner authentication.
